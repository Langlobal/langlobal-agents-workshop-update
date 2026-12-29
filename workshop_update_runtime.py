#!/usr/bin/env python3
"""Update Workshop from signed company releases over HTTPS and WeDrive."""

import argparse
from base64 import b64decode
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
import errno
import hashlib
import importlib.util
import io
from http.client import HTTPException, IncompleteRead
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import sys
import subprocess
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError
import urllib.request
import zipfile


REPOSITORY = "Langlobal/langlobal-agents-workshop-update"
DRIVE_FOLDER = "Langlobal-Agent-Updates"
DRIVE_THRESHOLD = 5 * 1024 * 1024
MIRROR = "https://www.langlobal-tech.com/pa/workshop"
# Public verification key for the standalone updater. It does not enable automatic installs.
MIRROR_KEY = "n99h/MTCprSWE9QNglb9PSmyoYl9d4WlDPMcQugKykc="
MANIFEST = "workshop-update.json"
STATE = ".workshop-release.json"
# Only the interactive launch path defers retries. Manual tools and the background
# worker use the same transport and installer with their normal retry budgets.
_startup_attempt = ContextVar("workshop_startup_attempt", default=None)
RUNTIME_SOURCE = "hermes-runtime/source/"
SOURCE_RECEIPT = f"{RUNTIME_SOURCE}.workshop-source.json"
SOURCE_STAMP = f"{RUNTIME_SOURCE}install-stamp.json"
RUNTIME_PLAN = ".workshop-runtime-delta.json"
MIGRATION_PACKAGE = RUNTIME_SOURCE + "hermes_cli/left_core_migration/"
WEBAPP = f"{RUNTIME_SOURCE}apps/desktop/dist-webapp/"
USAGE_GUIDE = "使用说明.html"
WINDOWS_STARTER = "Start Agent.exe"
UPDATER_SCRIPT = "scripts/workshop_update.py"
# The release builder stores these payloads inside the existing launcher member.
GUIDE_DATA_PREFIX = b"\n# WORKSHOP_GUIDE_DATA:"
STARTER_DATA_PREFIX = b"\n# WORKSHOP_STARTER_DATA:"
RUNTIME_DATA_PREFIX = b"\n# WORKSHOP_RUNTIME_DATA:"
# WORKSHOP_GUIDE_DATA:
# WORKSHOP_STARTER_DATA:
# WORKSHOP_RUNTIME_DATA:
# WORKSHOP_ROLLBACK_DATA:
COMMON_FILES = (
    "setup_config.py", "scripts/startup_setup.html", "scripts/workshop_setup_browser.py",
    "scripts/workshop_hermes_webapp.py", UPDATER_SCRIPT,
)
LAUNCH_FILES = {
    "win32-x64": COMMON_FILES + ("start_hermes.bat", "scripts/launch_hermes.ps1", "scripts/check_bundle.py"),
    "darwin-arm64": COMMON_FILES + ("setup.command", "README.md"),
    "darwin-x64": COMMON_FILES + ("setup.command", "README.md"),
}
ID = re.compile(r"[a-z][a-z0-9-]*")
TAG = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]{0,79}")
ASSET = re.compile(r"[a-z0-9][a-z0-9.-]*\.zip")


class IncompatibleUpdate(ValueError):
    """A different upgrade path is needed for this installation."""


class PolicyPaused(Exception):
    """An authenticated administrator policy explicitly paused updates."""


class BusyUpdate(ValueError):
    """The installation must be idle before it can be changed."""


def installed_agent(root, target):
    if target == "win32-x64":
        portable = (root / "scripts/portable_env.bat").read_text(encoding="utf-8-sig")
        match = re.search(r'^set "?HERMES_PROFILE=([a-z][a-z0-9-]*)-agent"?\s*$', portable, re.I | re.M)
    else:
        readme = (root / "README.md").read_text(encoding="utf-8-sig")
        match = re.search(r"^# ([a-z][a-z0-9-]*) agent\b", readme, re.M)
    if not match or not ID.fullmatch(match[1]):
        raise ValueError("Cannot identify this Workshop installation from its bundled profile.")
    return match[1]


def platform_target():
    system, machine = platform.system().lower(), platform.machine().lower()
    if system == "windows" and machine in {"amd64", "x86_64", "arm64", "aarch64"}:
        return "win32-x64"
    if system == "darwin" and machine in {"arm64", "x86_64"}:
        return "darwin-arm64" if machine == "arm64" else "darwin-x64"
    raise ValueError(f"Unsupported Workshop platform {system}/{machine}.")


@contextmanager
def update_lock(root, *, background=False):
    with safe_target(root, ".workshop-update.lock").open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if background:
                raise BlockingIOError("Busy") from exc
            raise BusyUpdate("An update is already running for this installation.") from exc
        yield


def interactive():
    return sys.stdout is not None and not sys.stdout.closed and sys.stdout.isatty()


class Progress:
    """Refresh a single console line even while the main thread waits for I/O."""

    def __init__(self, label, total=0, *, download=False):
        self.label = label
        self.total = total
        self.download = download
        self.done = 0
        self.attempt = 1
        self.stream = sys.stdout
        self.worker = None
        self.width = 0
        self.last_count = None
        self.last_line = None

    def __enter__(self):
        if interactive():
            self.stop = threading.Event()
            self.started = time.monotonic()
            self.draw()
            self.worker = threading.Thread(target=self.refresh, daemon=True)
            try:
                self.worker.start()
            except RuntimeError:
                self.worker = None
                self.draw(final=True)
        return self

    def __exit__(self, *exc):
        if self.worker:
            self.stop.set()
            self.worker.join()
            self.draw(final=True)

    def refresh(self):
        while not self.stop.wait(0.25):
            self.draw()

    def draw(self, *, final=False):
        done, total = self.done, self.total
        now = time.monotonic()
        elapsed = int(now - self.started)
        if self.last_count != (self.attempt, done):
            self.last_count = self.attempt, done
            self.changed = now
        label = self.label
        if self.attempt > 1:
            label += f" 第{self.attempt}次尝试"
        if self.download and not final and now - self.changed >= 5:
            label += " 等待网络"
        if not total and not final:
            label += " " + "|/-\\"[int((now - self.started) * 4) % 4]
        if total:
            columns = shutil.get_terminal_size().columns
            if columns >= 80:
                filled = done * 16 // total
                label += " [" + "#" * filled + "-" * (16 - filled) + "]"
            label += f" {done * 100 // total:3d}%"
            if columns >= 60:
                label += (f" {done / 1e6:.2f}/{total / 1e6:.2f} MB" if self.download
                          else f" {done}/{total} 文件")
        line = f"{label}  {elapsed}s"
        if not final and line == self.last_line:
            return
        self.last_line = line
        # Windows PowerShell 5.1 cannot assume ANSI erase-line support.
        width = sum(1 if c.isascii() else 2 for c in line)
        try:
            print("\r" + line + " " * max(0, self.width - width), file=self.stream,
                  end="\n" if final else "", flush=True)
            self.width = width
        except (OSError, ValueError):
            # A closed console must not interrupt an installation or rollback.
            self.stop.set()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def drive_session(root):
    """Use only the WeCom identity already bound to this installation's work account."""
    if not root or not (root / ".pa/device.json").is_file():
        return None
    helper = Path(__file__).with_name("workshop_setup_browser.py")
    if not helper.is_file():
        return None
    spec = importlib.util.spec_from_file_location("workshop_drive_profile", helper)
    setup = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(setup)
    owner = setup._account(root)
    slot = setup._slot(root, owner)
    bot = setup._bot(root, slot)
    if not bot or setup._claim(owner, bot) != "default":
        return None
    return setup._wecom_cli(root), setup._cli_env(slot)


def drive_download_path(result, item, directory):
    """WeCom CLI may return small JSON documents inline instead of saving a file."""
    size = int(item["file_size"])
    if "file_path" in result:
        path = Path(result["file_path"])
    else:
        inline = result.get("file_content")
        if (not item["file_name"].endswith(".json") or not isinstance(inline, dict)
                or not isinstance(inline.get("content"), str)):
            raise OSError("Unexpected WeDrive document")
        data = inline["content"].encode("utf-8")
        if len(data) != size:
            raise OSError("Incomplete WeDrive document")
        path = directory / MANIFEST
        with path.open("xb") as f:
            f.write(data)
    if (path.is_symlink() or path.resolve().parent != directory.resolve()
            or not path.is_file() or path.stat().st_size != size):
        raise OSError("Incomplete WeDrive download")
    return path


def drive_file(root, filename, limit, directory):
    cooldown = safe_target(root, AUTO + "/drive-limit.json")
    if read_json(cooldown).get("until", 0) > time.time():
        return None
    session = drive_session(root)
    if not session:
        return None
    cli, env = session

    def run(*args, timeout=8):
        result = subprocess.run([str(cli), "disk", "files", *args], env=env, cwd=directory,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        payload = json.loads(result.stdout)
        if not isinstance(payload, dict):
            raise OSError("Unexpected WeDrive response")
        error = payload.get("error")
        if isinstance(error, dict) and str(error.get("code")) == "640459":
            # Do not consume any more drive requests today (company time, UTC+8).
            midnight = (int(time.time() + 28800) // 86400 + 1) * 86400 - 28800
            cooldown.parent.mkdir(exist_ok=True)
            save_json(cooldown, {"until": midnight})
        if result.returncode or error:
            raise OSError("WeDrive unavailable")
        return payload

    found = run("search", "--keywords", filename or "Langlobal-workshop-", "--limit", "50",
                "--sort-by", "modify_time", "--sort-order", "desc")
    items = [f for f in found.get("files", []) if f.get("folder_name") == DRIVE_FOLDER
             and f.get("type") == "file" and 0 < int(f["file_size"]) <= limit]
    if filename:
        matches = [f for f in items if f["file_name"] == filename]
        if len(matches) != 1:
            return None
        item = matches[0]
    else:
        releases = [f for f in items if re.fullmatch(r"Langlobal-workshop-[0-9]{4}(?:[.][0-9]{1,8}){2,5}[.]json",
                                                       f["file_name"])]
        if not releases:
            return None
        item = max(releases, key=lambda f: version_tuple(f["file_name"][10:-5]))
    result = run("download", "--file-id", item["id"], "--output-dir", str(directory),
                 timeout=180 if limit >= DRIVE_THRESHOLD else 25)
    return drive_download_path(result, item, directory)


def receive(url, read, *, progress=None):
    """HTTP transport for the standalone legacy migration tool and local test feeds."""
    request = urllib.request.Request(url, headers={"User-Agent": "Langlobal-Workshop-Updater"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=75) as response:
                return read(response)
        except HTTPError as exc:
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 2:
                raise
        except (URLError, TimeoutError, HTTPException, ConnectionError):
            if attempt == 2:
                raise
        if progress:
            progress.done = 0
            progress.attempt = attempt + 2
        time.sleep(attempt + 1)


def transient_network(exc):
    if isinstance(exc, HTTPError):
        return exc.code in (408, 429, 500, 502, 503, 504)
    if isinstance(exc, URLError):
        import ssl
        return not isinstance(exc.reason, ssl.SSLCertVerificationError)
    return isinstance(exc, (TimeoutError, ConnectionError, HTTPException))


def company_file(root, route, filename, label, read, size=0):
    """Small files prefer HTTPS. Large transfers prefer the employee's bound WeDrive."""
    def disk():
        if not root or not (root / ".pa/device.json").is_file() or (root / ".pa/off").exists():
            return False, None
        with tempfile.TemporaryDirectory(prefix=".workshop-drive-", dir=root) as folder:
            amount = f"（{size / 1e6:.1f} MB）" if size else ""
            with Progress("微盘 " + label + amount):
                try:
                    path = drive_file(root, filename, size or 2_000_000, Path(folder))
                except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
                    return False, None
            if path is not None:
                with path.open("rb") as stream:
                    return True, read(stream, None)
        return False, None

    large = size >= DRIVE_THRESHOLD
    if large:
        found, result = disk()
        if found:
            return result
    headers = {"User-Agent": "Langlobal-Workshop-Updater"}
    if route == f"latest/{MANIFEST}":
        headers["Cache-Control"] = "no-cache"
    request = urllib.request.Request(f"{MIRROR}/{route}", headers=headers)
    opener = urllib.request.build_opener(NoRedirect())
    timeouts = (10, 20, 30)
    if _startup_attempt.get() is not None:
        timeouts = (10,) if size else (5,)
    for attempt, timeout in enumerate(timeouts):
        prefix = "公司服务器 " if not attempt else f"公司服务器重试 {attempt}/2 "
        try:
            with Progress(prefix + label, size, download=bool(size)) as progress:
                with opener.open(request, timeout=timeout) as response:
                    return read(response, progress)
        except (URLError, TimeoutError, HTTPException, ConnectionError) as exc:
            if not transient_network(exc):
                raise
            if not large and not attempt:
                found, result = disk()
                if found:
                    return result
            if attempt + 1 == len(timeouts):
                raise
            time.sleep(1 + attempt)



def release_manifest(release, root=None):
    if release and not TAG.fullmatch(release):
        raise ValueError("Invalid Workshop release tag.")
    manifest = company_file(root, f"{release or 'latest'}/{MANIFEST}",
                            f"Langlobal-{release}.json" if release else None, "获取更新清单",
                            lambda remote, _: json.loads(remote.read(2_000_000)))
    tag = manifest["release"]
    if manifest["schema"] != 1 or not TAG.fullmatch(tag) or (release and tag != release):
        raise ValueError("Unexpected Workshop release manifest.")
    verify_program(manifest, key=PROGRAM_KEY or MIRROR_KEY)
    return manifest, f"{MIRROR}/{tag}"


def safe_target(root, name):
    relative = PurePosixPath(name)
    if (not relative.parts or relative.is_absolute() or relative.as_posix() != name
            or any(part == ".." or part.endswith((".", " ")) for part in relative.parts)
            or any(char in name for char in '\\:<>"|?*') or any(ord(char) < 32 for char in name)):
        raise ValueError(f"Invalid update path {name!r}.")
    path = root
    for part in relative.parts:
        path = path / part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"Update path traverses a link: {name!r}.")
    return path


def packaged_replacements(root, updater, *, windows):
    try:
        program = updater.read_bytes()
    except FileNotFoundError:
        return {}
    files = [(USAGE_GUIDE, GUIDE_DATA_PREFIX)]
    if windows:
        files.append((WINDOWS_STARTER, STARTER_DATA_PREFIX))
    replacements = {}
    for name, marker in files:
        encoded = program.partition(marker)[2].partition(b"\n")[0].strip()
        if not encoded:
            continue
        content = b64decode(encoded, validate=True)
        target = safe_target(root, name)
        if not target.is_file() or target.stat().st_size != len(content) or target.read_bytes() != content:
            replacements[name] = content
    return replacements


def _write_installed_files(root, *, windows):
    replacements = packaged_replacements(root, safe_target(root, UPDATER_SCRIPT), windows=windows)
    if replacements:
        with tempfile.TemporaryDirectory(prefix=".workshop-files-", dir=root) as directory:
            for name, content in replacements.items():
                staged = Path(directory) / name
                staged.write_bytes(content)
                os.replace(staged, safe_target(root, name))
        print("Packaged launcher files updated.")


def sync_installed_guide(root):
    """Complete the first update made by an updater with the original ZIP allowlist."""
    with update_lock(root):
        _write_installed_files(root, windows=os.name == "nt")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def download_asset(origin, name, receipt, destination, *, root=None, label="更新包", on_bytes=None):
    if not ASSET.fullmatch(name):
        raise ValueError("Invalid Workshop release asset name.")
    company = origin.startswith(MIRROR + "/")

    def write(remote, progress):
        with destination.open("wb") as output:
            remaining = receipt["size"]
            while data := remote.read(min(65536, remaining + 1)):
                remaining -= len(data)
                if remaining < 0:
                    raise ValueError("Download exceeds published size")
                output.write(data)
                if on_bytes:
                    on_bytes(receipt["size"] - remaining)
                if progress:
                    progress.done += len(data)
            if remaining and company:
                raise IncompleteRead(b"", remaining)

    if company:
        digest = receipt["sha256"]
        if not re.fullmatch(r"[a-f0-9]{64}", digest) or not 0 < receipt["size"] <= 128 * 1024**2:
            raise ValueError("Invalid update receipt")
        company_file(root, f"objects/{digest}.zip", f"Langlobal-{digest}.zip", "下载" + label,
                     write, receipt["size"])
    else:
        with Progress("下载" + label, receipt["size"], download=True) as progress:
            receive(f"{origin}/{name}", lambda remote: write(remote, progress), progress=progress)
    with Progress("校验" + label):
        if destination.stat().st_size != receipt["size"] or file_hash(destination) != receipt["sha256"]:
            raise ValueError(f"Checksum mismatch for {name}.")


def file_hash(path):
    if not path.is_file():
        return None
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def is_skill_file(path, target):
    prefix = "data/skills/" if target == "win32-x64" else "skills/"
    if path == prefix + "pm-agent/modules/lqa-table-validator/assets/check-av.mp4":
        return True
    return path.startswith(prefix) and Path(path).suffix.lower() in {".py", ".md", ".txt", ".yaml", ".yml", ".json", ".ps1", ".sh"}


def is_runtime_file(path):
    return path.startswith(RUNTIME_SOURCE) and not path.startswith(WEBAPP)


def stage_archive(archive, stage, allowed, seen, *, label="更新包"):
    with zipfile.ZipFile(archive) as package, Progress("解压" + label, len(package.infolist())) as progress:
        for entry in package.infolist():
            name = entry.filename
            if not allowed(name) or name.casefold() in seen or entry.is_dir():
                raise ValueError(f"Unexpected update member {name!r}.")
            mode = entry.external_attr >> 16
            if stat.S_IFMT(mode) not in (0, stat.S_IFREG):
                raise ValueError(f"Non-regular update member {name!r}.")
            path = safe_target(stage, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with package.open(entry) as source, path.open("xb") as output:
                shutil.copyfileobj(source, output)
            path.chmod(mode & 0o755 or 0o644)
            seen.add(name.casefold())
            progress.done += 1


def replace_files(root, staged, backup, *, remove=()):
    changes = []
    try:
        with Progress("正在准备安装") as progress:
            # Mark the new runtime only after it and its Web App are in place.
            markers = (SOURCE_RECEIPT, STATE)
            files = sorted(path.relative_to(staged).as_posix() for path in staged.rglob("*") if path.is_file())
            ordered = [name for name in files if name not in markers] + [name for name in markers if name in files]
            progress.label = "安装更新"
            progress.total = len(remove) + len(files)
            for name in sorted(remove):
                target = safe_target(root, name)
                if target.exists():
                    previous = backup / name
                    previous.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(target, previous)
                    changes.append((target, previous))
                progress.done += 1
            for name in ordered:
                target = safe_target(root, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                previous = backup / name
                if target.exists():
                    previous.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(target, previous)
                os.replace(staged / name, target)
                changes.append((target, previous))
                progress.done += 1
    except BaseException:
        with Progress("正在恢复原版本", len(changes)) as progress:
            for target, previous in reversed(changes):
                if previous.exists():
                    os.replace(previous, target)
                else:
                    target.unlink(missing_ok=True)
                progress.done += 1
        raise


def try_gateway_lock(handle):
    """Match Hermes gateway/status.py without importing a possibly interrupted runtime."""
    try:
        if os.name == "nt":
            import msvcrt
            # The first MiB is reserved for the gateway's JSON status record.
            handle.seek(1024 * 1024)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
            raise
        return False
    return True


@contextmanager
def gateway_guard(root):
    # The lock file outlives the process. Keep the same inode locked throughout
    # replacement and rollback, even if a second gateway attempts to start.
    lock = safe_target(root, "data/gateway.lock")
    lock.parent.mkdir(exist_ok=True)
    with lock.open("a+b") as handle:
        if not try_gateway_lock(handle):
            with Progress("正在检查并关闭旧服务"):
                stop_installed_gateway(root)
            if not try_gateway_lock(handle):
                raise BusyUpdate("This installation's old gateway is still running.")
        yield


def stop_installed_gateway(root):
    home = root / "data"
    relative_python = "python.exe" if os.name == "nt" else "bin/python3.14"
    python = root / "hermes-runtime/python" / relative_python
    env = os.environ.copy()
    for name in ("PYTHONHOME", "PYTHONPATH"):
        env.pop(name, None)
    env.update(HERMES_HOME=str(home), PYTHONNOUSERSITE="1")
    # Ask the old runtime about the gateway for this exact installation only.
    result = subprocess.run([str(python), "-B", "-X", "utf8", "-c", '''
import sys
from pathlib import Path
from gateway.status import get_running_pid, is_gateway_runtime_lock_active

home = Path(sys.argv[1])
lock = home / "gateway.lock"
if is_gateway_runtime_lock_active(lock):
    from hermes_cli.gateway_lifecycle_guards import live_work
    from hermes_cli.gateway import stop_profile_gateway
    if get_running_pid(home / "gateway.pid", cleanup_stale=False) is None:
        sys.exit("Could not identify this installation's running gateway.")
    work = live_work(home)
    if work is None or work.get("active_work") or int(work.get("active_agents") or 0):
        sys.exit("Wait for this Agent's running work to finish before restarting.")
    stop_profile_gateway()
    if is_gateway_runtime_lock_active(lock):
        sys.exit("This installation's old gateway is still running.")
''', str(home)], cwd=root, env=env, stdin=subprocess.DEVNULL,
                            capture_output=True, encoding="utf-8", errors="replace", timeout=90)
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        raise ValueError(detail[-1] if detail else "Could not stop this installation's old gateway.")


def validate_runtime_delta(root, stage, new_commit):
    index = stage / RUNTIME_PLAN
    plan = read_json(index)
    index.unlink()
    previous, removed = plan["previous"], plan["removed"]
    packaged = {path.relative_to(stage).as_posix() for path in stage.rglob("*") if path.is_file()}
    if (set(previous) != packaged or packaged.intersection(removed)
            or any(not is_runtime_file(name) for name in removed)
            or not {SOURCE_RECEIPT, SOURCE_STAMP} <= packaged
            or read_json(stage / SOURCE_RECEIPT).get("commit") != new_commit
            or read_json(stage / SOURCE_STAMP).get("commit") != new_commit):
        raise ValueError("Invalid Workshop runtime delta.")
    with Progress("核对本地文件", len(previous) + len(removed)) as progress:
        for name, before in previous.items():
            if name in {SOURCE_RECEIPT, SOURCE_STAMP}:
                progress.done += 1
                continue
            path = safe_target(root, name)
            if name.startswith(MIGRATION_PACKAGE) and not path.exists():
                # A previous interrupted upgrade may have removed the module.
                progress.done += 1
                continue
            if ((path.exists() and not path.is_file())
                    or file_hash(path) not in {before, file_hash(stage / name)}):
                raise ValueError(f"Local changes in {name}; runtime update stopped before writing.")
            progress.done += 1
        for name, before in removed.items():
            path = safe_target(root, name)
            if path.exists() and file_hash(path) != before:
                raise ValueError(f"Local changes in {name}; runtime update stopped before writing.")
            progress.done += 1
    return removed


def restore_migration_package(root, stage, scratch, manifest, origin, target, runtime):
    """Some 1.x deltas assume the old install already has this package."""
    init = MIGRATION_PACKAGE + "__init__.py"
    if (stage / init).is_file() or safe_target(root, init).is_file():
        return
    transition = manifest["runtime_upgrade"]
    baseline = transition["payloads"][target]
    if baseline == runtime:
        return
    # The 0.23.4 delta in this same signed release contains the entire package.
    archive = scratch / "migration.zip"
    download_asset(origin, baseline, manifest["assets"][baseline], archive, root=root, label="缺失的运行组件")
    with zipfile.ZipFile(archive) as package:
        if json.loads(package.read(SOURCE_RECEIPT))["commit"] != transition["to"]:
            raise ValueError("Mismatched migration package")
        for entry in package.infolist():
            name = entry.filename
            if not name.startswith(MIGRATION_PACKAGE):
                continue
            if (not re.fullmatch(r"[a-z_]+[.]py", name[len(MIGRATION_PACKAGE):])
                    or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG)):
                raise ValueError("Unexpected migration package member")
            dest = safe_target(stage, name)
            if dest.exists() or safe_target(root, name).exists():
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            with package.open(entry) as source, dest.open("xb") as output:
                shutil.copyfileobj(source, output)
    if not (stage / init).is_file():
        raise ValueError("Missing hermes_cli.left_core_migration in the runtime package")


def runtime_route(transition, commit):
    """Choose the delta for the installed baseline, including single-source releases."""
    if not transition:
        return None
    if commit == transition["from"]:
        return transition
    return transition.get("alternates", {}).get(commit)


def finish_runtime_upgrade(root):
    """Complete a runtime update after the old Agent has reported the launcher update."""
    updater = safe_target(root, UPDATER_SCRIPT)
    program = updater.read_bytes()
    encoded = program.partition(RUNTIME_DATA_PREFIX)[2].partition(b"\n")[0].strip()
    if not encoded:
        return
    pending = json.loads(b64decode(encoded, validate=True))
    with update_lock(root), record_failures(root, "manual") as attempt:
        commit = read_json(safe_target(root, SOURCE_RECEIPT)).get("commit")
        if commit != pending["from"] and commit not in pending.get("alternates", []):
            return
        state = read_json(safe_target(root, STATE))
        if state.get("release") != pending["release"]:
            return
        if skipped(safe_target(root, AUTO), pending["release"]):
            raise IncompatibleUpdate("Skipped runtime release")
        attempt["tag"] = pending["release"]
        attempt["previous"] = runtime_previous(root, pending["release"])
        target = platform_target()
        key = f"{installed_agent(root, target)}/{target}"
        print("正在更新 Agent，请勿关闭窗口。" if interactive() else
              f"Completing the Workshop runtime upgrade for {key}...", flush=True)
        manifest, origin = release_manifest(pending["release"], root)
        transition = manifest["runtime_upgrade"]
        route = runtime_route(transition, commit)
        if (not route or state.get("target") != key or transition["from"] != pending["from"]
                or key not in manifest["targets"]):
            raise IncompatibleUpdate("Runtime upgrade does not match this installation.")

        with tempfile.TemporaryDirectory(prefix=".workshop-runtime-", dir=root) as directory:
            scratch = Path(directory)
            stage = scratch / "payload"
            stage.mkdir()
            seen = set()
            runtime = route["payloads"][target]
            archive = scratch / "runtime.zip"
            note(root / AUTO, "downloading", **attempt)
            download_asset(origin, runtime, manifest["assets"][runtime], archive, root=root, label="运行环境")
            stage_archive(archive, stage, lambda name: name == RUNTIME_PLAN or is_runtime_file(name), seen,
                          label="运行环境")
            removed = validate_runtime_delta(root, stage, transition["to"])
            restore_migration_package(root, stage, scratch, manifest, origin, target, runtime)

            webapp = transition["webapp"]
            archive = scratch / "webapp.zip"
            receipt = manifest["assets"][webapp]
            download_asset(origin, webapp, receipt, archive, root=root, label="网页组件")
            stage_archive(archive, stage, lambda name: name.startswith(WEBAPP), seen, label="网页组件")
            if not (stage / WEBAPP / "index.html").is_file():
                raise ValueError("The runtime upgrade is missing the new Web App.")
            state["assets"]["webapp"] = receipt["sha256"]
            (stage / STATE).write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            with gateway_guard(root):
                replace_files(root, stage, scratch / "backup", remove=removed)
            note(root / AUTO, "installed", **attempt)
        print("运行环境更新完成。" if interactive() else
              f"Workshop runtime upgrade complete for {key}.", flush=True)


def update(root, release=None, *, check=False, cached=None, required=False):
    # Cached installs are observed by auto_start, including recovery. A read-only
    # check must not replace the latest result of an actual update attempt.
    with record_failures(root, "manual", enabled=not check and cached is None) as attempt:
        return _update(root, release, check=check, cached=cached, attempt=attempt, required=required)


def _update(root, release, *, check, cached, attempt, required):
    target = platform_target()
    agent = installed_agent(root, target)
    if cached is None:
        if release and skipped(safe_target(root, AUTO), release):
            print(f"Skipped after rollback: {release}.")
            return
        manifest, origin = release_manifest(release, root)
    else:
        manifest, origin = cached, None
    attempt["tag"] = manifest["release"]
    key = f"{agent}/{target}"
    if key not in manifest["targets"]:
        raise IncompatibleUpdate(f"There is no release asset for {key}.")
    assets = manifest["targets"][key]
    if not isinstance(assets, dict) or set(assets) - {"launcher", "webapp", "skills"} or not {"launcher", "webapp"} <= assets.keys():
        raise ValueError("Invalid update target.")

    with update_lock(root, background=cached is not None):
        cache = safe_target(root, AUTO)
        if (cache / "undo.json").exists():
            raise ValueError("Restart to recover the interrupted program update first")
        if not required and skipped(cache, manifest["release"]):
            if cached is not None:
                raise ValueError("Skipped release")
            print(f"Skipped after rollback: {manifest['release']}.")
            return
        if cached is not None:
            plan = program_plan(root, manifest, required=required)
            if not plan and (not required or version_tuple(manifest["release"]) <=
                             version_tuple(read_json(safe_target(root, STATE))["release"])):
                raise ValueError("Stale update")
        installed = read_json(safe_target(root, SOURCE_RECEIPT))
        if installed.get("commit") not in manifest["compatible_hermes_commits"]:
            raise IncompatibleUpdate(f"Installed Hermes {installed.get('version', 'unknown')} needs a compatible runtime package.")
        transition = manifest.get("runtime_upgrade")
        route = runtime_route(transition, installed["commit"])
        runtime_pending = bool(route)
        if route and route is not transition:
            assets = {**assets, "webapp": route["bridge_webapp"]}
        if transition and installed.get("commit") == transition["to"]:
            assets = {**assets, "webapp": transition["webapp"]}
        previous = read_json(safe_target(root, STATE))
        tag = manifest["release"]
        if (origin and origin.startswith(MIRROR + "/") and previous.get("release")
                and version_tuple(previous["release"]) > version_tuple(tag)):
            raise ValueError("The company mirror is older than this installation.")
        receipts = {part: manifest["assets"][name] for part, name in assets.items()}
        digests = {part: receipt["sha256"] for part, receipt in receipts.items()}
        previous_assets = previous.get("assets", {})
        changed = [part for part in assets if digests[part] != previous_assets.get(part)]
        if previous.get("release") == tag and previous.get("target") == key and not changed:
            if not check:
                _write_installed_files(root, windows=target == "win32-x64")
            if runtime_pending:
                print(f"Update ready: {key} {tag}. Reopen the launcher to finish the runtime upgrade.")
            else:
                print(f"Up to date: {key} {tag}.")
            return
        total = sum(receipts[part]["size"] for part in changed)
        if runtime_pending:
            total += sum(manifest["assets"][name]["size"]
                         for name in (route["payloads"][target], transition["webapp"]))
        print(f"Update available: {key} -> {tag} ({total:,} bytes).", flush=True)
        if check:
            return
        if cached is None and changed:
            note(cache, "downloading", tag, method="manual", previous=previous.get("release"))
        with tempfile.TemporaryDirectory(prefix=".workshop-stage-", dir=root) as directory:
            scratch = Path(directory)
            stage = scratch / "payload"
            stage.mkdir()
            seen = set()
            permitted = {
                "launcher": LAUNCH_FILES[target].__contains__,
                "webapp": lambda path: path.startswith(WEBAPP),
                "skills": lambda path: is_skill_file(path, target) and path in receipts["skills"]["previous"],
            }
            for part in changed:
                name = assets[part]
                label = {"launcher": "启动器", "webapp": "网页组件", "skills": "技能包"}[part]
                if cached is None and not interactive():
                    print(f"Downloading {name}", flush=True)
                archive = scratch / f"{part}.zip"
                if cached is None:
                    download_asset(origin, name, receipts[part], archive, root=root, label=label)
                else:
                    receipt = receipts[part]
                    source = safe_target(cache, receipt["sha256"] + ".zip")
                    shutil.copyfile(source, archive)
                    if archive.stat().st_size != receipt["size"] or file_hash(archive) != receipt["sha256"]:
                        raise ValueError("Damaged cached package")
                stage_archive(archive, stage, permitted[part], seen, label=label)
            removed_skills = []
            if "skills" in changed:
                skill_receipt = receipts["skills"]
                alternate_baselines = skill_receipt.get("compatible_previous", {})
                for name, before in skill_receipt["previous"].items():
                    source = safe_target(stage, name)
                    if not source.is_file():
                        raise ValueError(f"The release is missing {name}.")
                    installed = safe_target(root, name)
                    allowed_hashes = {before, file_hash(source), *alternate_baselines.get(name, ())}
                    if ((installed.exists() and not installed.is_file())
                            or file_hash(installed) not in allowed_hashes):
                        raise ValueError(f"Local changes in {name}; update stopped before writing.")
                for name, before in skill_receipt.get("removed", {}).items():
                    if not is_skill_file(name, target) or name.casefold() in seen:
                        raise ValueError(f"Unexpected retired skill file {name!r}.")
                    seen.add(name.casefold())
                    installed = safe_target(root, name)
                    if installed.is_file() and file_hash(installed) == before:
                        removed_skills.append(name)
                    if target.startswith("darwin-"):
                        # The Mac launcher copies the bundled skills into Hermes's active profile.
                        active = safe_target(root, f"data/{name}")
                        if active.is_file() and file_hash(active) == before:
                            removed_skills.append(f"data/{name}")
            expected_files = {"launcher": LAUNCH_FILES[target], "webapp": (f"{WEBAPP}index.html",)}
            if any(not ((stage if part in changed else root) / path).is_file()
                   for part, paths in expected_files.items() for path in paths):
                raise ValueError("The release is missing launcher or Webapp files.")
            updater = safe_target(stage if "launcher" in changed else root, UPDATER_SCRIPT)
            replacements = packaged_replacements(root, updater, windows=target == "win32-x64")
            for name, content in replacements.items():
                (stage / name).write_bytes(content)
            next_state = {"release": tag, "target": key, "assets": digests, "rollback": None}
            revision = manifest.get("model_revision_by_target", {}).get(
                key, manifest.get("model_revision") or previous.get("model_revision"),
            )
            if revision:
                next_state["model_revision"] = revision
            if "launcher" in changed and not runtime_pending:
                snapshot_launcher(root, stage, previous, next_state, updater)
            (stage / STATE).write_text(json.dumps(next_state, indent=2) + "\n", encoding="utf-8")
            if cached is None:
                replace_files(root, stage, scratch / "backup", remove=removed_skills)
                # On a two-step migration the launcher alone isn't a successful install.
                note(cache, "ready" if runtime_pending else "installed", tag,
                     method="manual", previous=previous.get("release"))
            else:
                with program_gateway_guard(root) if required else nullcontext():
                    activate_program(root, stage, cache, tag, previous.get("release"), required=required)
        if USAGE_GUIDE in replacements:
            print("Usage guide updated.")
        status = "Update ready for" if runtime_pending else "Updated"
        print(f"{status} {key} to {tag}. User data stays in {root / 'data'}.")
        if not runtime_pending and desktop_ready(root, tag):
            print("Langlobal Agent 已添加到" + ("开始菜单。" if target == "win32-x64" else "用户应用程序目录。"))
            return
        if target == "win32-x64":
            launcher = WINDOWS_STARTER if (root / WINDOWS_STARTER).is_file() else "start_hermes.bat"
        else:
            launcher = "setup.command"
        print(f"Reopen {root / launcher} to confirm the model and start the Webapp.")


# The build workstation embeds only the program verification key. The skill
# signing keys cannot authorize executable updates.
PROGRAM_KEY = ""
AUTO = ".workshop-auto"
SNAPSHOT = AUTO + "/previous.zip"
AUTO_DOMAIN = b"Langlobal Workshop program release v1\0"
MAX_AGE = 86400


def version_tuple(tag):
    if not isinstance(tag, str) or not re.fullmatch(r"workshop-[0-9]{4}(?:\.[0-9]{1,8}){2,5}", tag):
        raise ValueError("Invalid stable version")
    return tuple(map(int, tag[9:].split(".")))


def signed_bytes(manifest):
    body = {k: v for k, v in manifest.items() if k != "program_signature"}
    return AUTO_DOMAIN + json.dumps(body, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False, allow_nan=False).encode()


def verify_program(manifest, *, key=None):
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    public = Ed25519PublicKey.from_public_bytes(b64decode(key or PROGRAM_KEY, validate=True))
    try:
        public.verify(b64decode(manifest["program_signature"], validate=True), signed_bytes(manifest))
    except (InvalidSignature, KeyError) as exc:
        raise ValueError("Missing or invalid Workshop program signature") from exc
    approval = manifest["automatic"]
    now = time.time()
    if (manifest["schema"] != 1 or approval["repo"] != REPOSITORY or
            not approval["issued"] - 300 <= now < approval["expires"] or
            not 0 < approval["expires"] - approval["issued"] <= 31 * 86400):
        raise ValueError("Program authorization expired or invalid")


def auto_token(root):
    if not PROGRAM_KEY or safe_target(root, ".pa/off").exists():
        return None
    device = read_json(safe_target(root, ".pa/device.json"))
    token = device.get("token")
    if (device.get("account") and isinstance(token, str) and re.fullmatch(r"[\w-]{1,143}", token, re.ASCII)
            and device.get("platform") == platform_target()
            and device.get("role") == installed_agent(root, platform_target())):
        return token
    return None


# The launcher can run before the first sign-in unpacks .pa/app.
PROOF_BUNDLE = ""


def device_proof(route, token, body):
    root = Path(__file__).resolve().parents[1]
    path = safe_target(root, ".pa/app/hardware.py")
    files = ["hardware.py"] + (["device-key"] if sys.platform == "darwin" else [])
    with tempfile.TemporaryDirectory() as directory:
        if PROOF_BUNDLE:
            # Only use code carried by this signed updater. Never import from
            # an old workspace before its device helpers have been refreshed.
            with zipfile.ZipFile(io.BytesIO(b64decode(PROOF_BUNDLE, validate=True))) as bundle:
                for name in files:
                    target = Path(directory) / name
                    target.write_bytes(bundle.read(name))
                    if name == "device-key":
                        target.chmod(0o700)
            path = Path(directory) / "hardware.py"
        spec = importlib.util.spec_from_file_location("workshop_policy_key", path)
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        return helper.proof(route, token, body)


def policy_proof(token):
    return device_proof("program-policy", token, None)


def program_policy(token):
    """Only the company policy service receives the credential, never a download source."""
    import certifi
    import ssl

    url = "https://www.langlobal-tech.com/pa/v1/program-policy"
    request = urllib.request.Request(url, headers={"Cache-Control": "no-store"})
    request.add_unredirected_header("Authorization", "Bearer " + token)
    request.add_unredirected_header("X-Workshop-Proof", policy_proof(token))
    context = ssl.create_default_context(cafile=certifi.where())
    opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=context))
    with opener.open(request, timeout=6) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError("Program policy unavailable")
        data = response.read(4097)
        policy = json.loads(data) if len(data) <= 4096 else None
        if not isinstance(policy, dict) or type(policy.get("enabled")) is not bool:
            raise ValueError("Invalid program policy")
        return policy["enabled"]


def program_permitted(root, *, report=False, required=False):
    # A socket timeout alone does not bound DNS lookup or slow responses. Never
    # reuse a previous approval, even if the cached package is still signed.
    # Each attempt has an independent result and generates a fresh device proof.
    # A late response never authorizes a later check.
    startup = _startup_attempt.get()
    for attempt in range(3):
        try:
            return policy_attempt(root, required)
        except Exception as exc:
            if startup is not None and required:
                # Also covers reauthorization before draining the gateway and
                # immediately before writing undo.json. No files replaced yet.
                startup["step"] = "policy"
                raise
            if attempt == 2 or not transient_network(exc):
                if report:
                    raise
                return False
            time.sleep(1 + attempt)


def policy_attempt(root, required):
    allowed = threading.Event()
    failures = []

    def request():
        try:
            token = auto_token(root)
            if not token:
                # Fresh installations have no binding. They still require the
                # signed stable release and cannot claim an administrator pause.
                if required:
                    allowed.set()
                return
            decision = program_policy(token)
            if type(decision) is not bool or auto_token(root) != token:
                raise ValueError("Unverified program policy")
            if decision:
                allowed.set()
        except Exception as exc:
            # Preserve the cache when offline. Only a background check reports failures.
            failures.append(exc)

    worker = threading.Thread(target=request, name="workshop-policy", daemon=True)
    worker.start()
    worker.join(timeout=8)
    if worker.is_alive():
        raise TimeoutError("Program policy unavailable")
    if failures:
        raise failures[0]
    return allowed.is_set()


def program_plan(root, manifest, *, required=False):
    verify_program(manifest)
    if not required and skipped(safe_target(root, AUTO), manifest["release"]):
        return {}
    target = platform_target()
    key = f"{installed_agent(root, target)}/{target}"
    state = read_json(safe_target(root, STATE))
    if state.get("target") != key or key not in manifest["targets"]:
        if required:
            raise IncompatibleUpdate("No matching stable release")
        return {}
    latest, current = version_tuple(manifest["release"]), version_tuple(state["release"])
    if latest < current:
        if required:
            verify_newer_install(root, state)
        return {}
    if latest == current and not required:
        return {}
    # Automatic updates are limited to the packaged launcher, client, manual
    # and web UI. Never silently migrate a runtime, skills or model settings.
    transition = manifest["runtime_upgrade"]
    commit = read_json(safe_target(root, SOURCE_RECEIPT)).get("commit")
    if commit != transition["to"] or commit not in manifest["compatible_hermes_commits"]:
        raise IncompatibleUpdate("Manual runtime migration required")
    revision = manifest.get("model_revision_by_target", {}).get(key, manifest.get("model_revision"))
    if revision != state.get("model_revision"):
        raise IncompatibleUpdate("Model migration requires a manual upgrade")
    assets = dict(manifest["targets"][key], webapp=transition["webapp"])
    if (assets["launcher"] != "workshop-" + key.replace("/", "-") + ".zip"
            or set(assets) != set(state["assets"])
            or not {"launcher", "webapp"} <= set(assets) <= {"launcher", "webapp", "skills"}):
        raise ValueError("Invalid department or asset set")
    plan = {}
    for part, name in assets.items():
        receipt = manifest["assets"][name]
        if (not ASSET.fullmatch(name) or not re.fullmatch(r"[0-9a-f]{64}", receipt["sha256"])
                or not 0 < receipt["size"] <= 128 * 1024**2):
            raise ValueError("Invalid package")
        if receipt["sha256"] != state["assets"][part]:
            if part == "skills":
                raise IncompatibleUpdate("Separate skill update required")
            plan[name] = receipt
    if required and latest == current and (plan or state["release"] != manifest["release"]):
        raise ValueError("Installed release differs from stable manifest")
    return plan


def save_json(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        scratch = Path(f.name)
        f.write(json.dumps(data, ensure_ascii=False).encode())
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(scratch, path)
    finally:
        scratch.unlink(missing_ok=True)


def release_label(tag):
    if isinstance(tag, str) and re.fullmatch(r"workshop-[0-9]{4}(?:\.[0-9]{1,8}){2,5}", tag):
        return tag
    return None


def runtime_previous(root, tag):
    """A manual update can span two launcher processes. Use this only for display."""
    try:
        info = read_json(safe_target(root, AUTO + "/status.json"))
        if info.get("release") == tag and info.get("method") == "manual":
            return release_label(info.get("previous"))
    except Exception:
        pass
    return None


def failure_code(exc):
    if isinstance(exc, (BusyUpdate, BlockingIOError)):
        return "busy"
    if isinstance(exc, IncompatibleUpdate):
        return "incompatible"
    if isinstance(exc, (URLError, HTTPException, TimeoutError, ConnectionError)):
        return "network"
    if isinstance(exc, OSError):
        return "storage"
    if isinstance(exc, (ValueError, KeyError, TypeError, SyntaxError, zipfile.BadZipFile)):
        return "verify"
    if isinstance(exc, (subprocess.SubprocessError, RuntimeError)):
        return "install"
    return "unknown"


@contextmanager
def record_failures(root, method, *, enabled=True):
    attempt = {"method": method}
    try:
        yield attempt
    except Exception as exc:
        # A second background worker losing the lock has no result to publish.
        if enabled and not (method == "auto" and isinstance(exc, BlockingIOError)):
            # The native updater also consumes check_failed for background download errors.
            status = "failed" if method == "manual" and attempt.get("tag") else "check_failed"
            error = failure_code(exc)
            if method == "auto" and (error == "network" or type(exc).__name__ == "HardwareUnavailable"):
                error = startup_error(exc)
                if transient_network(exc):
                    attempt["cached"] = verified_pending(root, attempt.get("tag"))
            note(root / AUTO, status, error=error, **attempt)
        raise


def verified_pending(root, tag):
    # A diagnostic hint only. Never extend the cache lifetime on a failed check.
    try:
        cache = safe_target(root, AUTO)
        manifest = read_json(safe_target(cache, "ready.json"))["manifest"]
        if tag and tag != manifest["release"]:
            return None
        plan = program_plan(root, manifest)
        if plan and cached_plan(cache, manifest, plan):
            return manifest["release"]
    except Exception:
        pass
    return None


def desktop_ready(root, tag):
    try:
        if os.getenv("WORKSHOP_BROWSER") == "1" or os.getenv("WORKSHOP_NO_SHORTCUT") == "1":
            return False
        result = read_json(safe_target(root, AUTO + "/desktop.json"))
        return bool(tag and result.get("release") == tag and result.get("installed") is True
                    and read_json(safe_target(root, STATE)).get("release") == tag)
    except (OSError, ValueError, AttributeError):
        return False


def install_desktop(root, tag):
    """Reconcile only this installation's committed launcher. No network or UI."""
    try:
        # Windows can pass an 8.3 alias for the same installation directory.
        root = root.resolve(strict=True)
        if (not PROGRAM_KEY or not release_label(tag) or os.getenv("WORKSHOP_BROWSER") == "1"
                or os.getenv("WORKSHOP_NO_SHORTCUT") == "1"
                or Path(__file__).resolve() != safe_target(root, UPDATER_SCRIPT)
                or safe_target(root, AUTO + "/undo.json").exists()):
            return False
        state = read_json(safe_target(root, STATE))
        platform_id = platform_target()
        if (state.get("release") != tag or
                state.get("target") != f"{installed_agent(root, platform_id)}/{platform_id}"):
            return False
        script = safe_target(root, "scripts/workshop_setup_browser.py")
        # Rollback targets and plain source builds can predate the desktop protocol.
        if b'\nDESKTOP_ZIP = b"' not in script.read_bytes():
            return False
        result = safe_target(root, AUTO + "/desktop.json")
        result.parent.mkdir(mode=0o700, exist_ok=True)
        try:
            # Always read the newly installed files, even when the caller imported
            # the previous release before it started the update transaction.
            run = subprocess.run(
                [sys.executable, "-I", "-B", "-X", "utf8", str(script), "--install-desktop"],
                cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, timeout=45, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            installed = run.returncode == 0
        except (OSError, subprocess.SubprocessError):
            installed = False
        save_json(result, {"release": tag, "installed": installed})
        return installed
    except Exception:
        # Application links are optional. Never undo or retry a committed program
        # transaction because the user's Applications or Start Menu is read-only.
        return False


def note(cache, status, tag=None, *, method="auto", previous=None, error=None, percent=None,
         step=None, cached=None):
    # Already-distributed handbook helpers call this function in the NEW updater
    # after the old transaction commits and the helper checks the new receipt.
    # Use the same completion event for those helpers and native installs. Never
    # infer completion by reading the diagnostic log or a staged download.
    record = _record_status(cache, status, tag, method=method, previous=previous, error=error,
                            percent=percent, step=step, cached=cached)
    if status == "installed" and not error:
        install_desktop(cache.parent, tag)
    return record


def _record_status(cache, status, tag=None, *, method="auto", previous=None, error=None, percent=None,
                   step=None, cached=None):
    """Best-effort diagnostics, never used to authorize or plan an update."""
    try:
        cache = safe_target(cache.parent, AUTO)
        cache.mkdir(mode=0o700, exist_ok=True)
        if previous is None and status != "installed":
            previous = read_json(safe_target(cache.parent, STATE)).get("release")
        record = dict(status=status, release=release_label(tag), time=int(time.time()),
                      method=method, previous=release_label(previous))
        if status == "downloading" and percent is not None:
            record["percent"] = percent
        if error:
            record["error"] = error
            if step:
                record["step"] = step
            if cached:
                record["cached"] = cached
        if status == "installed" and record["release"]:
            # An immediate launch can check again and replace status.json with
            # "current". Preserve the last successful transition separately.
            try:
                save_json(safe_target(cache, "last-install.json"), record)
            except Exception:
                pass
        save_json(safe_target(cache, "status.json"), record)
        return record
    except Exception:
        pass


def skipped_versions(cache):
    entries = read_json(safe_target(cache, "skipped.json")).get("releases", [])
    if not isinstance(entries, list) or not all(release_label(tag) for tag in entries):
        raise ValueError("Invalid skipped releases")
    versions = set(entries)
    old = read_json(safe_target(cache, "rejected.json")).get("release")
    if release_label(old):
        versions.add(old)
    return versions


def skipped(cache, tag):
    return tag in skipped_versions(cache)


def record_skip(cache, destination, tag):
    versions = skipped_versions(cache)
    versions.add(tag)
    destination.mkdir(mode=0o700, exist_ok=True)
    save_json(safe_target(destination, "skipped.json"), {"releases": sorted(versions)})
    save_json(safe_target(destination, "rejected.json"), {"release": tag})


def cached_plan(cache, manifest, plan):
    """Only reuse complete, verified files for the exact authenticated manifest."""
    try:
        pending = read_json(safe_target(cache, "ready.json"))
        return (pending.get("manifest") == manifest
                and all(file_hash(safe_target(cache, r["sha256"] + ".zip")) == r["sha256"]
                        for r in plan.values()))
    except (OSError, ValueError, AttributeError):
        return False


def latest_program(root):
    # This is also the single feed substitution point for offline trial builds.
    try:
        manifest, origin = release_manifest(None, root)
        verify_program(manifest)
        version_tuple(manifest["release"])
    except (TypeError, KeyError) as exc:
        raise ValueError("Invalid stable release") from exc
    return manifest, origin


def fetch_program(root, cache, *, periodic=False, scheduled=False):
    # No lock on the installation while the network is slow.
    with record_failures(root, "auto") as attempt, update_lock(cache, background=True):
        if (cache / "undo.json").exists():
            return
        if scheduled:
            clock = safe_target(cache, "poll.json")
            if periodic:
                try:
                    last = read_json(clock).get("at", 0)
                    previous = read_json(safe_target(cache, "status.json"))
                    retry = (previous.get("status") == "check_failed" and
                             previous.get("method") == "auto" and
                             previous.get("error") in ("timeout", "network") and
                             previous.get("time", 0) >= last)
                    if 0 <= time.time() - last < (85 if retry else 840):
                        return
                except (ValueError, TypeError, AttributeError):
                    pass
            save_json(clock, {"at": int(time.time())})
        attempt["step"] = "policy"
        if not program_permitted(root, report=True):
            return
        attempt["step"] = "manifest"
        manifest, origin = latest_program(root)
        tag = attempt["tag"] = manifest["release"]
        attempt["step"] = "plan"
        plan = program_plan(root, manifest)
        if skipped(cache, tag):
            note(cache, "rejected", tag, error="rollback")
            return
        if not plan:
            note(cache, "current", tag)
            return
        attempt["step"] = "policy"
        if cached_plan(cache, manifest, plan):
            if program_permitted(root, report=True):
                # Refresh the 24-hour offline window only after a live check.
                save_json(cache / "ready.json", dict(fetched=time.time(), manifest=manifest))
                note(cache, "ready", tag)
                return tag
            return
        with tempfile.TemporaryDirectory(dir=cache) as directory:
            stage = Path(directory)
            if not program_permitted(root, report=True):
                return
            status = safe_target(cache, "status.json")
            try:
                previous = read_json(status)
            except (OSError, ValueError):
                previous = None
            total = sum(r["size"] for r in plan.values())
            done = 0
            last = time.monotonic()
            downloading = note(cache, "downloading", tag, percent=0)

            def progress(count):
                nonlocal last, downloading
                now = time.monotonic()
                if now - last >= 3:
                    last = now
                    downloading = note(cache, "downloading", tag,
                                       percent=min(99, (done + count) * 100 // total))

            for name, receipt in plan.items():
                attempt["step"] = "download"
                download_asset(origin, name, receipt, stage / name, root=root, on_bytes=progress)
                attempt["step"] = "policy"
                done += receipt["size"]
                if not program_permitted(root, report=True):
                    # Do not leave an interrupted transfer marked as downloading,
                    # or replace a manual update's newer receipt.
                    if downloading and read_json(status) == downloading:
                        if previous:
                            save_json(status, previous)
                        else:
                            status.unlink(missing_ok=True)
                    return
            if plan != program_plan(root, manifest):
                # Another updater may have already finished. Do not replace its receipt.
                return
            # Publish the pointer last. Interrupted staging leaves the old plan usable.
            keep = set()
            for name, receipt in plan.items():
                path = safe_target(cache, receipt["sha256"] + ".zip")
                os.replace(stage / name, path)
                keep.add(path)
            save_json(safe_target(cache, "ready.json"), dict(fetched=time.time(), manifest=manifest))
            note(cache, "ready", tag)
            for path in cache.glob("*.zip"):
                if path not in keep and re.fullmatch(r"[0-9a-f]{64}\.zip", path.name):
                    try:
                        path.unlink()
                    except OSError:
                        pass
            return tag


def request_idle_stop(home, identity, query, mark):
    """Only a live answer from the verified owner can authorize a planned stop."""
    owner = identity(home / "gateway.pid")
    if owner is None:
        return False
    work = query(home, "active-work", timeout=6)
    if (not isinstance(work, dict) or work.get("pid") != owner[0]
            or type(work.get("active_agents")) is not int or work["active_agents"] != 0
            or work.get("active_work") != [] or identity(home / "gateway.pid") != owner):
        return False
    return mark(owner[0])


def drain_idle_gateway(root):
    # Import the packaged runtime in isolation. Its planned-stop watcher handles
    # both Windows and macOS without a process sweep, signals or forced kills.
    python = safe_target(root, "hermes-runtime/python/" + (
        "python.exe" if os.name == "nt" else "bin/python3.14"))
    env = os.environ.copy()
    home = safe_target(root, "data")
    env.update(HERMES_HOME=str(home), HERMES_PORTABLE_ROOT=str(root))
    code = """
import importlib.util, sys
from pathlib import Path
from gateway.control_socket import query_gateway_control
from gateway.status import get_running_pid_identity_strict, write_planned_stop_marker
from hermes_cli.gateway import get_hermes_home
home = Path(sys.argv[2])
if get_hermes_home().resolve() != home:
    sys.exit(1)
spec = importlib.util.spec_from_file_location("restart_updater", sys.argv[1])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
ok = module.request_idle_stop(home, get_running_pid_identity_strict,
                              query_gateway_control, write_planned_stop_marker)
sys.exit(0 if ok else 1)
"""
    try:
        result = subprocess.run([str(python), "-I", "-B", "-c", code,
                                 str(Path(__file__).resolve()), str(home)],
                                cwd=root, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise BusyUpdate("Cannot verify the local gateway") from exc
    if result.returncode:
        raise BusyUpdate("Work is active or the gateway could not confirm idle")


@contextmanager
def program_gateway_guard(root):
    lock = safe_target(root, "data/gateway.lock")
    lock.parent.mkdir(exist_ok=True)
    with lock.open("a+b") as handle:
        if not try_gateway_lock(handle):
            if not program_permitted(root, report=True, required=True):
                raise PolicyPaused()
            with Progress("正在等待空闲的 Agent 服务退出"):
                drain_idle_gateway(root)
                deadline = time.monotonic() + 45
                while not try_gateway_lock(handle):
                    if time.monotonic() >= deadline:
                        raise BusyUpdate("Gateway is still running")
                    time.sleep(.25)
                # The Windows launcher and gateway may still be unwinding.
                deadline = time.monotonic() + 8
                while program_busy(root) and time.monotonic() < deadline:
                    time.sleep(.25)
        yield


def idle_helper(root, process, argv):
    # These two long-lived helpers do not load any files replaced by a
    # launcher-only update. Never exempt arbitrary Python, TUI or Node jobs.
    if not argv:
        return False
    args = argv[1:]
    while args and args[0] in ("-B", "-I", "-u"):
        args = args[1:]
    if args[:2] == ["-X", "utf8"]:
        args = args[2:]
    if args != ["-m", "browser_harness.daemon"]:
        if len(args) != 2 or args[1] != "--wecom-mcp":
            return False
        script = Path(args[0])
        if not script.is_absolute():
            script = Path(process.cwd()) / script
        if script.resolve() != root / "scripts/workshop_setup_browser.py":
            return False
    python = root / "hermes-runtime/python" / ("python.exe" if os.name == "nt" else "bin/python3.14")
    return Path(process.exe()).resolve() == python.resolve()


def program_busy(root, *, launcher_pid=None):
    try:
        import psutil
    except ModuleNotFoundError:
        # The small Windows setup interpreter omits psutil. Use the existing
        # Hermes interpreter to inspect processes, excluding only this caller.
        if os.name != "nt" or launcher_pid is not None:
            raise
        code = ("import sys, pathlib; sys.path.insert(0, sys.argv[1]); "
                "import workshop_update as u; "
                "sys.exit(int(u.program_busy(pathlib.Path.cwd(), launcher_pid=int(sys.argv[2]))))")
        result = subprocess.run(
            [str(safe_target(root, "hermes-runtime/python/python.exe")), "-I", "-B", "-c",
             code, str(safe_target(root, "scripts")), str(os.getpid())],
            cwd=root, stdin=subprocess.DEVNULL, timeout=15)
        return result.returncode != 0
    # Other jobs in this installation must still block replacement.
    for p in psutil.process_iter(["pid", "name"]):
        if p.pid in (os.getpid(), launcher_pid) or not any(t in (p.info["name"] or "").lower()
                                           for t in ("python", "hermes", "node", "agent-browser")):
            continue
        try:
            argv = p.cmdline()
            if idle_helper(root, p, argv):
                continue
            prefix = str(root).casefold() + os.sep
            if (any(arg.casefold().startswith(prefix) for arg in argv)
                    or Path(p.cwd()).resolve() == root):
                return True
        except psutil.NoSuchProcess:
            continue
        except psutil.AccessDenied:
            if (root / "data/gateway.pid").exists():
                return True
    return False


def drop_packages(cache):
    for item in cache.glob("*.zip"):
        if re.fullmatch(r"[0-9a-f]{64}\.zip", item.name):
            item.unlink(missing_ok=True)


def program_path(name):
    return (name in LAUNCH_FILES[platform_target()]
            or name in (USAGE_GUIDE, STATE, SNAPSHOT, AUTO + "/skipped.json", AUTO + "/rejected.json")
            or (name == WINDOWS_STARTER and platform_target() == "win32-x64")
            or name.startswith(WEBAPP))


def recover_program(root, cache):
    # The journal is published only after every backup is complete. Leave it
    # in place until recovery finishes so a second interruption is retryable.
    journal = cache / "undo.json"
    if not journal.exists():
        return
    record = read_json(journal)
    for name, digest in sorted(record["files"].items(), key=lambda item: item[0] == STATE):
        if not program_path(name):
            raise ValueError("Invalid rollback destination")
        dest = safe_target(root, name)
        if digest is None:
            dest.unlink(missing_ok=True)
        elif file_hash(dest) != digest:
            original = safe_target(cache, "backup/" + name)
            if file_hash(original) != digest:
                raise ValueError("Incomplete backup")
            with tempfile.TemporaryDirectory(dir=cache) as directory:
                tmp = Path(directory) / "restore"
                shutil.copy2(original, tmp)
                os.replace(tmp, dest)
    if not record.get("manual_rollback"):
        record_skip(cache, cache, record["release"])
    journal.unlink()
    shutil.rmtree(cache / "backup", ignore_errors=True)
    note(cache, "rolled_back", record["release"], error="rollback")


def probe_program(root):
    subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "setup_config.py", "--help"],
                   cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, check=True, timeout=15)


def activate_program(root, stage, cache, tag, previous=None, *, manual_rollback=False, required=False):
    files = {}
    backup = cache / "backup"
    if backup.exists():
        shutil.rmtree(backup)
    sources = [source for source in stage.rglob("*") if source.is_file()]
    with Progress("备份原文件", len(sources)) as progress:
        for source in sources:
            name = source.relative_to(stage).as_posix()
            if not program_path(name):
                raise ValueError("Unexpected program file")
            if name.endswith(".py"):
                compile(source.read_bytes(), name, "exec")
            dest = safe_target(root, name)
            files[name] = file_hash(dest)
            if dest.exists():
                copy = backup / name
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, copy)
            progress.done += 1
    try:
        if required and not program_permitted(root, report=True, required=True):
            raise PolicyPaused()
        if (not required and not manual_rollback and not program_permitted(root)) or program_busy(root):
            raise BlockingIOError("Installation active")
    except Exception:
        shutil.rmtree(backup, ignore_errors=True)
        raise
    save_json(cache / "undo.json", dict(release=tag, files=files, manual_rollback=manual_rollback))
    try:
        # Keep every original in place until its replacement is atomic.
        with Progress("安装更新", len(files)) as progress:
            for name in sorted(files, key=lambda n: n == STATE):
                dest = safe_target(root, name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.replace(stage / name, dest)
                progress.done += 1
        with Progress("正在检查新版启动器"):
            probe_program(root)
        (cache / "undo.json").unlink()
    except BaseException:
        with Progress("正在恢复原版本"):
            recover_program(root, cache)
        raise
    shutil.rmtree(backup, ignore_errors=True)
    if manual_rollback:
        note(cache, "rolled_back", previous, method="manual", previous=tag, error="rollback")
        install_desktop(root, tag)
    else:
        note(cache, "installed", tag, previous=previous)


ROLLBACK_DOMAIN = b"Langlobal Workshop offline rollback v1\0"
ROLLBACK_PREFIX = b"\n# WORKSHOP_ROLLBACK_DATA:"


def recovery_archive(source, *, key=None):
    """Open only recovery data signed independently of automatic update expiry."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    encoded = source.partition(ROLLBACK_PREFIX)[2].partition(b"\n")[0].strip()
    if not encoded:
        raise IncompatibleUpdate("No rollback package")
    data = b64decode(encoded, validate=True)
    public = Ed25519PublicKey.from_public_bytes(b64decode(key or PROGRAM_KEY or MIRROR_KEY, validate=True))
    try:
        public.verify(data[:64], ROLLBACK_DOMAIN + data[64:])
    except InvalidSignature as exc:
        raise ValueError("Invalid rollback signature") from exc
    return zipfile.ZipFile(io.BytesIO(data[64:]))


def launcher_digest(files, platform_id):
    """Canonical digest independent of ZIP dates, ordering and filesystem modes."""
    if set(files) != set(LAUNCH_FILES[platform_id]):
        raise ValueError("Unexpected launcher files")
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def capture_legacy_install(root):
    """Old auto-installers probe the new launcher before deleting their backup."""
    journal = read_json(safe_target(root, AUTO + "/undo.json"))
    state_path = safe_target(root, STATE)
    state = read_json(state_path)
    if ("rollback" in state or journal.get("manual_rollback") or not state.get("release")
            or journal.get("release") != state["release"]):
        return
    backup = safe_target(root, AUTO + "/backup/" + STATE)
    expected = journal["files"].get(STATE)
    if not expected or file_hash(backup) != expected:
        raise IncompatibleUpdate("Cannot verify the previous installation receipt")
    previous = read_json(backup)
    tag = previous["release"]
    receipt = previous["assets"]["launcher"]
    if (previous["target"] != state["target"] or version_tuple(tag) >= version_tuple(state["release"])):
        raise IncompatibleUpdate("Invalid legacy transition")
    state["rollback"] = {"release": tag, "launcher": receipt}
    save_json(state_path, state)


def snapshot_launcher(root, stage, previous, next_state, updater):
    # Record the actual transition in the same transaction as the release receipt.
    # Diagnostics can be lost or overwritten by background checks.
    tag = previous.get("release")
    if (not tag or previous.get("target") != next_state["target"]
            or not previous.get("assets", {}).get("launcher")):
        return
    receipt = previous["assets"]["launcher"]
    next_state["rollback"] = {"release": tag, "launcher": receipt}
    source = updater.read_bytes()
    if not source.partition(ROLLBACK_PREFIX)[2].partition(b"\n")[0].strip():
        return  # Earlier launchers have no signed recovery index.
    with recovery_archive(source) as archive:
        meta = json.loads(archive.read("index.json"))
    if "snapshots" not in meta:
        return
    if meta["from"] != next_state["release"] or meta["target"] != next_state["target"]:
        raise IncompatibleUpdate("Wrong recovery package")
    if tag in meta["versions"]:
        if meta["versions"][tag] != receipt:
            raise IncompatibleUpdate("Unexpected previous release")
        return
    entry = meta["snapshots"].get(tag)
    if not entry or entry["launcher"] != receipt:
        raise IncompatibleUpdate("Cannot verify the installed release for rollback")
    platform_id = platform_target()
    files = {n: safe_target(root, n).read_bytes() for n in LAUNCH_FILES[platform_id]}
    if launcher_digest(files, platform_id) != entry["digest"]:
        raise IncompatibleUpdate("Installed launcher differs from the signed release")
    dest = stage / SNAPSHOT
    dest.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(dest, "x", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            item = zipfile.ZipInfo(name)
            item.external_attr = (0o755 if name == "setup.command" else 0o644) << 16
            z.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)


def verified_snapshot(root, entry):
    # Also check on restore. The local ZIP is not itself a trust anchor.
    path = safe_target(root, SNAPSHOT)
    if path.stat().st_size > 128 * 1024**2:
        raise ValueError("Recovery package too large")
    raw = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        allowed = LAUNCH_FILES[platform_target()]
        if sorted(names) != sorted(allowed) or sum(i.file_size for i in archive.infolist()) > 128 * 1024**2:
            raise ValueError("Invalid recovery files")
        digest = launcher_digest({n: archive.read(n) for n in names}, platform_target())
        if digest != entry["digest"]:
            raise ValueError("Recovery files differ from the signed release")
    return raw


def stage_previous_webapp(root, stage, data):
    # The signed patch contains only overwritten files. Verify the retained
    # assets too, before changing either the launcher or the release receipt.
    with zipfile.ZipFile(io.BytesIO(data)) as patch:
        files = json.loads(patch.read("inventory.json"))
        if WEBAPP + "index.html" not in files:
            raise ValueError("Missing rollback Webapp entry point")
        for name, digest in files.items():
            if not name.startswith(WEBAPP):
                raise ValueError("Unexpected rollback Webapp member")
            installed = safe_target(root, name)
            if name not in patch.NameToInfo:
                if file_hash(installed) != digest:
                    raise IncompatibleUpdate("Previous Webapp assets unavailable")
                continue
            content = patch.read(name)
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError("Invalid rollback Webapp content")
            if stage is not None:
                dest = safe_target(stage, name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as output:
                    output.write(content)


def rollback_plan(root, *, stage=None):
    state = read_json(safe_target(root, STATE))
    platform_id = platform_target()
    target = installed_agent(root, platform_id) + "/" + platform_id
    current = state["release"]
    if "rollback" in state:
        prior = state["rollback"] or {}
        tag = prior.get("release")
    else:
        # Only transition-era installers rely on last-install.json. Never infer
        # the previous version from a base installer or the public release order.
        last = read_json(safe_target(root, AUTO + "/last-install.json"))
        tag = last.get("previous") if last.get("status") == "installed" and last.get("release") == current else None
    declined = skipped_versions(safe_target(root, AUTO))
    if (not release_label(tag) or version_tuple(tag) >= version_tuple(current)
            or tag in declined or current in declined):
        raise IncompatibleUpdate("No eligible previous installation")
    source_commit = read_json(safe_target(root, SOURCE_RECEIPT)).get("commit")
    with recovery_archive(safe_target(root, UPDATER_SCRIPT).read_bytes()) as z:
        meta = json.loads(z.read("index.json"))
        if (meta["from"] != current or meta["target"] != target or state["target"] != target
                or source_commit != meta["commit"] or safe_target(root, RUNTIME_PLAN).exists()
                or state.get("model_revision") != meta["revision"]
                or {k: v for k, v in state["assets"].items() if k != "launcher"} != meta["unchanged"]):
            raise IncompatibleUpdate("Incompatible rollback package")
        entry = meta.get("snapshots", {}).get(tag)
        receipt = entry["launcher"] if entry else meta["versions"].get(tag)
        if not receipt or ("rollback" in state and receipt != prior.get("launcher")):
            raise IncompatibleUpdate("Exact previous version unavailable")
        payload = verified_snapshot(root, entry) if entry else z.read(tag + ".zip")
        webapp = meta.get("webapps", {}).get(tag)
        if webapp:
            stage_previous_webapp(root, stage, z.read(f"webapp/{webapp}.zip"))
        return current, tag, receipt, payload, webapp


def rollback(root, expected=None):
    cache = safe_target(root, AUTO)
    cache.mkdir(mode=0o700, exist_ok=True)
    with update_lock(cache, background=True), update_lock(root, background=True):
        if (cache / "undo.json").exists():
            raise BusyUpdate("Restart to recover the interrupted update")
        target = platform_target()
        with tempfile.TemporaryDirectory(prefix=".workshop-restore-", dir=root) as temp:
            stage = Path(temp) / "stage"
            stage.mkdir()
            current, tag, receipt, payload, webapp = rollback_plan(root, stage=stage)
            if expected is not None and expected != (current, tag):
                raise ValueError("Rollback target changed")
            archive = Path(temp) / "previous.zip"
            archive.write_bytes(payload)
            allowed = LAUNCH_FILES[target]
            seen = set()
            stage_archive(archive, stage, allowed.__contains__, seen)
            if seen != {name.casefold() for name in allowed}:
                raise ValueError("Incomplete rollback package")
            if target.startswith("darwin-"):
                (stage / "setup.command").chmod(0o755)
            updater = stage / UPDATER_SCRIPT
            for name, data in packaged_replacements(root, updater, windows=target == "win32-x64").items():
                (stage / name).write_bytes(data)
            state = read_json(safe_target(root, STATE))
            state["release"] = tag
            state["rollback"] = None  # This transition has been consumed.
            state["assets"]["launcher"] = receipt
            if webapp:
                state["assets"]["webapp"] = webapp
            save_json(stage / STATE, state)
            # The skip ledger and release receipt commit or recover together.
            record_skip(cache, stage / AUTO, current)
            (cache / "ready.json").unlink(missing_ok=True)
            drop_packages(cache)
            activate_program(root, stage, cache, tag, current, manual_rollback=True)
        return tag


def restart_notice(tag):
    version = release_label(tag)
    if not version:
        return
    message = f"{version[9:]} 已下载。完成工作后请完整退出 Agent，下次启动时自动安装。"
    if os.name == "nt":
        # Use the system notification area. Never take focus or restart the gateway.
        script = (
            "Add-Type -AssemblyName System.Windows.Forms;"
            "$n = New-Object System.Windows.Forms.NotifyIcon;"
            "try { $n.Icon = [System.Drawing.SystemIcons]::Information; $n.Visible = $true;"
            "$n.ShowBalloonTip(8000, 'Langlobal Agent', $env:WORKSHOP_NOTICE, 'Info');"
            "Start-Sleep -Seconds 10 } finally { $n.Dispose() }"
        )
        command = [os.path.join(os.environ["SystemRoot"], "System32", "WindowsPowerShell",
                                "v1.0", "powershell.exe"), "-NoProfile", "-NonInteractive", "-Command", script]
    elif sys.platform == "darwin":
        command = ["/usr/bin/osascript", "-e",
                   'display notification (system attribute "WORKSHOP_NOTICE") with title "Langlobal Agent"']
    else:
        return
    # Do not keep Python in the portable directory during the Windows balloon.
    # A user reopening the launcher immediately must not see a busy downloader.
    subprocess.Popen(command, env=dict(os.environ, WORKSHOP_NOTICE=message),
                     cwd=Path.home(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def notify_ready(root, cache, tag):
    # Per-installation, once per release. Never hold the update lock during OS calls.
    try:
        with update_lock(cache, background=True):
            path = safe_target(cache, "notified.json")
            if (not auto_token(root) or read_json(path).get("release") == tag
                    or read_json(safe_target(cache, "ready.json")).get("manifest", {}).get("release") != tag):
                return
            save_json(path, {"release": tag})
        restart_notice(tag)
    except Exception:
        pass  # Notification preferences and OS errors cannot turn a download into a failure.


@contextmanager
def download_reports(root):
    """Observe the background transfer only. Launcher startup never waits for telemetry."""
    finished = threading.Event()

    def observe():
        try:
            # Only load the bundled client beside this updater, never from an arbitrary --root.
            if Path(__file__).resolve() != root / UPDATER_SCRIPT:
                return
            path = safe_target(root, ".pa/app/workspace.py")
            spec = importlib.util.spec_from_file_location("workshop_download_status", path)
            helper = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(helper)
            helper.watch_download(root, finished)
        except Exception:
            pass  # The normal workspace worker retries from the same local receipts.

    worker = threading.Thread(target=observe, name="workshop-download-status", daemon=True)
    try:
        worker.start()
    except RuntimeError:
        worker = None
    try:
        yield
    finally:
        finished.set()
        if worker:
            worker.join(timeout=2)


def verify_newer_install(root, state):
    """A staged full installer may legitimately precede mirror promotion."""
    with recovery_archive(safe_target(root, UPDATER_SCRIPT).read_bytes()) as archive:
        index = json.loads(archive.read("index.json"))
    if (index["from"] != state["release"] or index["target"] != state["target"]
            or index["revision"] != state.get("model_revision")
            or index["commit"] != read_json(safe_target(root, SOURCE_RECEIPT))["commit"]
            or index["unchanged"] != {k: v for k, v in state["assets"].items() if k != "launcher"}
            or not re.fullmatch(r"[0-9a-f]{64}", state["assets"]["launcher"])):
        raise ValueError("Cannot authenticate the newer installation")


_START_STEPS = ("recovery", "manifest", "plan", "policy", "download", "install", "startup")
_START_ERRORS = ("busy", "incompatible", "network", "storage", "verify", "install", "unknown",
                 "missing_file", "permission", "device_auth", "timeout", "disk_full")


def startup_error(exc):
    if isinstance(exc, FileNotFoundError):
        return "missing_file"
    if isinstance(exc, PermissionError):
        return "permission"
    if isinstance(exc, TimeoutError) or (isinstance(exc, URLError) and isinstance(exc.reason, TimeoutError)):
        return "timeout"
    if isinstance(exc, OSError) and exc.errno == errno.ENOSPC:
        return "disk_full"
    if (type(exc).__name__ == "HardwareUnavailable"
            or isinstance(exc, HTTPError) and exc.code in (401, 403)):
        return "device_auth"
    return failure_code(exc)


def post_start_issue(token, event):
    import certifi
    import ssl
    route = "network/startup-status"
    url = "https://www.langlobal-tech.com/pa/v1/" + route
    body = json.dumps(event).encode()
    request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    request.add_unredirected_header("Authorization", "Bearer " + token)
    request.add_unredirected_header("X-Workshop-Proof", device_proof(route, token, body))
    ctx = ssl.create_default_context(cafile=certifi.where())
    opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=ctx))
    with opener.open(request, timeout=2) as response:
        return (response.status == 200 and response.geturl() == url
                and json.loads(response.read(1024)).get("ok") is True)


def flush_start_issue(root, path, device):
    # The file is local input. Rebuild the wire payload from bounded fields.
    with path.open("rb") as f:
        record = json.loads(f.read(2049))
    event = {k: record.get(k) for k in ("version", "release", "step", "error", "time")}
    if (not device or record.get("device") != device or event["step"] not in _START_STEPS
            or event["error"] not in _START_ERRORS or type(event["time"]) is not int
            or not 0 < event["time"] <= 4102444800 or not release_label(event["version"])
            or (event["release"] is not None and not release_label(event["release"]))):
        return
    token = auto_token(root)
    if token and read_json(safe_target(root, ".pa/device.json")).get("id") == device:
        if post_start_issue(token, event):
            # Keep the last receipt locally. A delayed acknowledgement may
            # never delete or mark a different, newer attempt as delivered.
            save_json(safe_target(path.parent, "startup-sent.json"), record_key(device, event))


def record_key(device, event):
    return {"digest": hashlib.sha256(json.dumps([device, event], sort_keys=True).encode()).hexdigest()}


def startup_report(root, attempt=None, exc=None):
    """Keep the most recent startup failure even if status.json becomes current."""
    try:
        if not PROGRAM_KEY or Path(__file__).resolve() != root / UPDATER_SCRIPT:
            return
        path = safe_target(root, AUTO + "/startup-issue.json")
        if exc is None and not path.is_file():
            return
        if not auto_token(root):
            return
        device = read_json(safe_target(root, ".pa/device.json")).get("id")
        if not device:
            return
        if exc is not None:
            version = release_label(read_json(safe_target(root, STATE)).get("release"))
            if not version:
                return
            path.parent.mkdir(exist_ok=True)
            save_json(path, dict(device=device, version=version, release=release_label(attempt.get("release")),
                                 step=attempt.get("step", "startup"), error=startup_error(exc), time=int(time.time())))
        elif path.stat().st_size <= 2048:
            pending = read_json(path)
            if pending.pop("device", None) != device:
                return
            if read_json(safe_target(path.parent, "startup-sent.json")) == record_key(device, pending):
                return
        else:
            return

        def deliver():
            try:
                flush_start_issue(root, path, device)
            except Exception:
                pass  # Retry the last unsent issue on the next launch or prefetch.
        worker = threading.Thread(target=deliver, name="workshop-startup-status", daemon=True)
        worker.start()
        worker.join(timeout=2.5)
    except Exception:
        pass  # Monitoring must never change the launcher result.


def required_start(root, cache, attempt=None):
    attempt = {} if attempt is None else attempt
    attempt["step"] = "recovery"
    # Recovery must precede any network/policy decision. A restart re-enters
    # this gate using the recovered updater before starting the application.
    if (cache / "undo.json").exists():
        with update_lock(cache), update_lock(root):
            recover_program(root, cache)
            (cache / "ready.json").unlink(missing_ok=True)
            drop_packages(cache)
        return 10
    if not safe_target(root, STATE).exists():
        # A packaged launcher carries a signed recovery index. A missing receipt
        # there indicates a damaged installation, not a source checkout.
        script = safe_target(root, UPDATER_SCRIPT)
        if script.is_file() and script.read_bytes().partition(ROLLBACK_PREFIX)[2].partition(b"\n")[0].strip():
            raise ValueError("Missing installed release receipt")
        return 0
    cache.mkdir(mode=0o700, exist_ok=True)
    with update_lock(cache):
        attempt["step"] = "manifest"
        manifest, origin = latest_program(root)
        tag = manifest["release"]
        attempt.update(step="plan", release=tag)
        with update_lock(root):
            if (cache / "undo.json").exists():
                raise BusyUpdate("Recovery pending")
            plan = program_plan(root, manifest, required=True)
            if version_tuple(tag) <= version_tuple(read_json(safe_target(root, STATE))["release"]):
                note(cache, "current", tag)
                return 0
        attempt["step"] = "policy"
        if not program_permitted(root, report=True, required=True):
            raise PolicyPaused()
        # Ready metadata is not authorization. Reuse individual verified blobs
        # even after a manifest refresh or an interrupted multi-file download.
        attempt["step"] = "download"
        with tempfile.TemporaryDirectory(dir=cache) as directory:
            for name, receipt in plan.items():
                path = safe_target(cache, receipt["sha256"] + ".zip")
                if path.is_file() and path.stat().st_size == receipt["size"] and file_hash(path) == receipt["sha256"]:
                    continue
                note(cache, "downloading", tag)
                staged = Path(directory) / name
                download_asset(origin, name, receipt, staged, root=root)
                os.replace(staged, path)
        attempt["step"] = "install"
        update(root, cached=manifest, required=True)
        (cache / "ready.json").unlink(missing_ok=True)
        drop_packages(cache)
        return 10


def defer_update_check(root, cache, attempt, exc):
    step = attempt.get("step")
    if step not in ("manifest", "policy", "download"):
        return False
    if not isinstance(exc, (URLError, HTTPException, TimeoutError, ConnectionError)) and not (
            step == "policy" and type(exc).__name__ == "HardwareUnavailable"):
        return False
    # Never run a partially replaced installation, or install from stale cache.
    try:
        with update_lock(root):
            if (cache / "undo.json").exists():
                return False
            state = read_json(safe_target(root, STATE))
            target = platform_target()
            if state.get("target") != f"{installed_agent(root, target)}/{target}":
                return False
            version_tuple(state["release"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False
    note(cache, "check_failed", attempt.get("release"), step=step, error=startup_error(exc))
    return True


def auto_start(root, *, fetch=False, periodic=False, scheduled=False):
    if not PROGRAM_KEY:
        return 0
    cache = safe_target(root, AUTO)
    if fetch:
        startup_report(root)
        if auto_token(root):
            try:
                cache.mkdir(mode=0o700, exist_ok=True)
                with download_reports(root):
                    tag = fetch_program(root, cache, periodic=periodic, scheduled=scheduled)
                if scheduled and tag:
                    notify_ready(root, cache, tag)
            except Exception:
                # fetch_program already recorded any failure under a fixed code.
                pass
        return 0
    attempt = {}
    token = _startup_attempt.set(attempt)
    try:
        result = required_start(root, cache, attempt)
        startup_report(root)
        return result
    except PolicyPaused:
        return 0
    except Exception as exc:
        if defer_update_check(root, cache, attempt, exc):
            return 0
        startup_report(root, attempt, exc)
        if isinstance(exc, (BusyUpdate, BlockingIOError)):
            note(cache, "waiting", attempt.get("release"), error="busy")
            print("Agent 仍在工作或未确认空闲。请等任务结束，再打开启动器。无需重启电脑。", file=sys.stderr)
            return 12
        else:
            try:
                recovered = read_json(cache / "status.json").get("status") == "rolled_back"
            except (OSError, ValueError, AttributeError):
                recovered = False
            if not recovered:
                note(cache, "check_failed", attempt.get("release"), error=failure_code(exc))
        print("无法完成版本核验或安装更新。请关闭其他工作窗口、检查网络后重试。", file=sys.stderr)
        return 11
    finally:
        _startup_attempt.reset(token)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=os.environ.get("HERMES_PORTABLE_ROOT"), type=Path)
    parser.add_argument("--release", help="approved release tag; default: latest stable release")
    parser.add_argument("--check", action="store_true", help="show the matching release without installing it")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rollback", action="store_true", help="Restore the previous signed launcher during an administrator pause")
    mode.add_argument("--auto-start", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--auto-fetch", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--periodic", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.periodic and not args.auto_fetch:
        parser.error("--periodic requires --auto-fetch")
    if not args.root:
        parser.error("Provide the Workshop install directory as --root.")
    if args.auto_start or args.auto_fetch:
        root = args.root
        try:
            root = root.resolve(strict=True)
            return auto_start(root, fetch=args.auto_fetch, periodic=args.periodic, scheduled=args.auto_fetch)
        except Exception:
            if (root / AUTO / "undo.json").exists():
                print("Workshop recovery pending. Close active sessions and restart.", file=sys.stderr)
                return 11
            if args.auto_fetch:
                return 0
            print("Workshop could not verify the required program release.", file=sys.stderr)
            return 11
    try:
        root = args.root.resolve(strict=True)
        if args.rollback:
            if PROGRAM_KEY and program_permitted(root, report=True, required=True):
                raise IncompatibleUpdate("Rollback requires an authenticated administrator pause")
            print("Restored", rollback(root))
            return 0
        update(root, args.release, check=args.check)
    except (OSError, HTTPException, ValueError, KeyError, TypeError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Workshop update failed: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
