"""Test published department packages with synthetic profiles on native runners."""
from repack import materialize
import hashlib
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

migration = Path(__file__).resolve().with_name("check_plugin_migration.py")
tag, role = os.environ["TAG"], os.environ["ROLE"]
assert re.fullmatch(r"workshop-[0-9]+(?:\.[0-9]+)+", tag)
assert role in {"pm", "art", "resource", "sales"}
windows = os.name == "nt"
assert windows or platform.machine() == "arm64"
target = "win32-x64" if windows else "darwin-arm64"
key = role + "/" + target
package = f"workshop-{role}-{target}-full.zip"
old_tag = "workshop-2026.12.22.6"
origin = "https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/"


def fetch(version, name, checks=None):
    path = Path.cwd() / (version + "-" + name)
    subprocess.run(["curl", "-fsSL", "--retry", "4", "--max-time", "300", "-o", path,
                    origin + version + "/" + name], check=True)
    if checks:
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == checks[name]
    return path


def sums(version):
    return {n: h for h, n in (line.split() for line in fetch(version, "SHA256SUMS").read_text().splitlines())}


def unpack(version, path, checks):
    if version == tag:
        # Construct a disposable fresh profile only on this native runner.
        # Full installers are never attached to a release or CI artifact.
        base, output = Path("baseline"), Path("incremental")
        base.mkdir()
        output.mkdir()
        prior = "workshop-2026.12.22.10"
        fetch(prior, package, sums(prior)).rename(base/package)
        # Reproduce the retained WeDrive build from checksummed deltas, then
        # exercise its first mandatory upgrade against the signed candidate.
        retained = manifest["full_base_releases"][key]
        previous = checks if retained == tag else sums(retained)
        source = manifest if retained == tag else json.loads(fetch(retained, "workshop-update.json", previous).read_bytes())
        # The signed candidate names the current WeDrive build. Its own historical
        # delta can predate the corresponding WeDrive upload.
        assert source["release"] == retained and source["targets"][key] == manifest["targets"][key]
        assert source["runtime_upgrade"] == manifest["runtime_upgrade"]
        target_assets = source["targets"][key]
        for name in (target_assets["launcher"],target_assets["skills"],manifest["runtime_upgrade"]["webapp"]):
            assert previous[name] == source["assets"][name]["sha256"]
            fetch(retained,name,previous).rename(output/name)
        root = materialize(base, output, key, source, path)
        if retained != tag:
            for name in (manifest["targets"][key]["launcher"],manifest["runtime_upgrade"]["webapp"]):
                assert checks[name] == manifest["assets"][name]["sha256"]
                fetch(tag,name,checks).replace(output/name)
        return root
    else:
        archive = fetch(version, package, checks)
    if windows:
        with zipfile.ZipFile(archive) as z:
            z.extractall(path)
    else:
        subprocess.run(["ditto", "-x", "-k", archive, path], check=True)
    return path / (role if windows else role + "-mac")


def check_setup(root, python, env):
    # An unapproved installation opens the work-email form even with --ensure.
    # Exercise the real loopback page and Cancel without submitting an account.
    env = dict(env, BROWSER=f'"{Path(sys.executable).as_posix()}" -I -S -c pass %s')
    with tempfile.TemporaryDirectory() as scratch:
        log = Path(scratch) / "setup.log"
        command = [python, "-B", "setup_config.py", "--ensure", "--data-dir", root / "data"]
        with log.open("wb") as out, subprocess.Popen(
            command, cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=out
        ) as process:
            try:
                deadline = time.monotonic() + 540
                while True:
                    match = re.search(rb"browser: http://127\.0\.0\.1:(\d+)(/[\w-]+)\r?\n", log.read_bytes())
                    if match:
                        break
                    if process.poll() is not None or time.monotonic() > deadline:
                        raise RuntimeError("Setup did not open the local sign-in page")
                    time.sleep(0.25)
                path = match[2].decode("ascii")
                http = HTTPConnection("127.0.0.1", int(match[1]), timeout=15)
                try:
                    http.request("GET", path)
                    response = http.getresponse()
                    page = response.read().decode()
                    assert response.status == 200 and response.getheader("Cache-Control") == "no-store"
                    assert 'name="work_email"' in page and "Langlobal Agent" in page
                    assert "A key is saved" in page and "fixture-only" not in page
                    http.request("POST", path, b"action=cancel",
                                 {"Content-Type": "application/x-www-form-urlencoded"})
                    response = http.getresponse()
                    assert response.status == 200 and b"Launch cancelled" in response.read()
                finally:
                    http.close()
                assert process.wait(timeout=15) == 2
            finally:
                if process.poll() is None:
                    process.kill()
    assert not any((root / ".pa" / name).exists() for name in ("request.json", "device.json"))


def test(root, bootstrap, manifest, upgrade):
    data = root / "data"
    runtime = root / "hermes-runtime"
    python = root / "python/python.exe" if windows else runtime / "python/bin/python3.14"
    env = dict(os.environ, HERMES_PORTABLE_ROOT=str(root), HERMES_HOME=str(data),
               HERMES_PROFILE=role+"-agent", PYTHONNOUSERSITE="1", HERMES_DISABLE_LAZY_INSTALLS="1")
    for name in ("PYTHONPATH", "PYTHONHOME", "GITHUB_TOKEN", "GH_TOKEN"):
        env.pop(name, None)

    def run(*args):
        subprocess.run(args, cwd=root, env=env, check=True, input=b"\n"*6, timeout=540)

    config = {"model": {"provider": "custom:langlobal-api", "default": "deepseek-flash", "streaming": False},
              "providers": {"langlobal-api": {"api": "https://api.deepseek.com/v1",
                            "key_env": "DEEPSEEK_API_KEY", "default_model": "deepseek-flash",
                            "transport": "openai_chat"}}, "display": {"language": "en"},
              "_langlobal": {"model_revision": manifest["model_revision"]}}
    if upgrade:
        config["agent"] = {"reasoning_effort": "max"}
    fixtures = {".env": b"DEEPSEEK_API_KEY=fixture-only\n",
                "sessions/example.jsonl": b'{"role":"user","content":"test"}\n',
                "skills/local-test/SKILL.md": b"local test\n", "knowledge-test.txt": b"keep"}
    for name, content in fixtures.items():
        (data / name).parent.mkdir(exist_ok=True, parents=True)
        (data / name).write_bytes(content)
    (data / "config.yaml").write_text(json.dumps(config), encoding="utf-8")
    command = [python, "-B", bootstrap, "--root", root, "--release", tag]
    if not upgrade and manifest["full_base_releases"][key] != tag:
        first = """
import json,runpy,sys,shutil
from pathlib import Path
root=Path.cwd()
up=runpy.run_path(str(root/"scripts/workshop_update.py"))
objects=Path(sys.argv[1])
m=json.loads((objects/"workshop-update.json").read_bytes())
assert json.loads((root/".workshop-release.json").read_bytes())["release"]==m["full_base_releases"][sys.argv[2]]
up["verify_program"](m)
def fixture_download(origin,name,receipt,path,**kwargs):
    assert origin=="fixture"
    shutil.copyfile(objects/name,path)
    assert up["file_hash"](path)==receipt["sha256"] and path.stat().st_size==receipt["size"]
up["required_start"].__globals__.update(latest_program=lambda root:(m,"fixture"),download_asset=fixture_download)
assert up["auto_start"](root)==10
"""
        run(runtime / "python/python.exe" if windows else python, "-I", "-B", "-c", first, objects, key)
    if upgrade:
        run(*command, "--check")
        # Exercise the documented upgrade prompt. Old releases have their own
        # signed update path and predate the current launcher's rollback index.
        receipt = root / ".pa/device.json"
        receipt.parent.mkdir(exist_ok=True)
        assert not receipt.exists()
        receipt.write_text(json.dumps({"account":"fixture","role":role,
                                       "platform":target,"token":"fixture"}))
        stage = """
from pathlib import Path
import hashlib, json, os, runpy, shutil, sys, tempfile, time
base=Path.cwd()
up=runpy.run_path(str(base/"scripts/workshop_update.py"))
objects=Path(sys.argv[1])
m=json.loads((objects/"workshop-update.json").read_bytes())
up["verify_program"](m)
assert m["release"]==sys.argv[2] and up["auto_enabled"](base)
cache=base/up["AUTO"]
cache.mkdir(exist_ok=True)
with up["update_lock"](cache, background=True):
    plan=up["program_plan"](base,m)
    assert plan
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        for name, entry in plan.items():
            src=objects/name
            tmpfile=Path(tmp)/name
            shutil.copyfile(src,tmpfile)
            assert tmpfile.stat().st_size==entry["size"]
            with tmpfile.open("rb") as f:
                assert hashlib.file_digest(f,"sha256").hexdigest()==entry["sha256"]
        assert up["program_plan"](base,m)==plan
        for name,entry in plan.items():
            os.replace(Path(tmp)/name, cache/(entry["sha256"]+".zip"))
        up["save_json"](cache/"ready.json",dict(fetched=time.time(),manifest=m))
"""
        # Match launch_hermes.ps1. The small setup interpreter lacks psutil.
        launcher_python = runtime / "python/python.exe" if windows else python
        if windows:
            startup = (root / "scripts/launch_hermes.ps1").read_text(encoding="utf-8-sig")
            assert r'".\hermes-runtime\python\python.exe" -I -B scripts\workshop_update.py --root . --auto-start' in startup
        run(launcher_python, "-I", "-B", "-c", stage, objects, tag)
        applied = subprocess.run([launcher_python,"-I","-B","scripts/workshop_update.py",
                                  "--root",root,"--auto-start"],cwd=root,env=env,timeout=300)
        assert applied.returncode==10, ("Expected restart",applied.returncode)
        assert json.loads(receipt.read_bytes())["token"]=="fixture"
        receipt.unlink()
    # Older transactions rely on the new updater to create the desktop entry.
    # Use the installed program and the runner's temporary profile, without signing in.
    if b"def install_desktop(" in (root / "scripts/workshop_update.py").read_bytes():
        verify_desktop = """
import runpy,sys
from pathlib import Path
base=Path.cwd()
up=runpy.run_path(str(base/"scripts/workshop_update.py"))
assert up["install_desktop"](base,sys.argv[1])
assert up["desktop_ready"](base,sys.argv[1])
if sys.platform=="darwin":
    app=base/"Langlobal Agent.app"
    assert (app/"Contents/MacOS/LanglobalAgent").is_file()
    links=Path.home().joinpath("Applications").glob("Langlobal Agent*.app")
    assert sum(link.is_symlink() and link.resolve()==app.resolve() for link in links)==1
else:
    assert len(list((base/".workshop-desktop").glob("*/Langlobal Agent.exe")))==1
"""
        run(runtime / "python/python.exe" if windows else python, "-I", "-B", "-X", "utf8",
            "-c", verify_desktop, tag)
        print("PASS desktop installation", key, flush=True)
    saved = (data / "config.yaml").read_bytes()
    check_setup(root, python, env)
    assert (data / "config.yaml").read_bytes() == saved
    state = json.loads((root / ".workshop-release.json").read_text())
    assert state["target"] == key and state["release"] == tag
    identity = json.loads((runtime / "source/.workshop-source.json").read_text())
    assert identity["commit"] == manifest["runtime_upgrade"]["to"]
    assert (root / "使用说明.html").is_file()
    assert (runtime / "source/apps/desktop/dist-webapp/index.html").is_file()
    if windows:
        assert (root / "Start Agent.exe").is_file()
        run("cmd.exe", "/d", "/c", "start_hermes.bat", "--check")
    else:
        run(root / "setup.command", "--version")
    assert (data / "skills" / (role+"-agent") / "SKILL.md").is_file()
    assert not (data / "skills/pm-agent/modules/game-media-lqa").exists()
    for name, content in fixtures.items():
        assert (data / name).read_bytes() == content, name
    expected = "max" if upgrade else "high"
    # Cancel never persists settings. Check the packaged defaults on an in-memory copy.
    run(python, "-B", "-c", "import runpy,yaml; c=yaml.safe_load(open('data/config.yaml',encoding='utf-8')); "
        "runpy.run_path('setup_config.py')['_set_startup_defaults'](c); "
        f"assert c['agent']['reasoning_effort']=={expected!r}; "
        "assert c['display']['language']=='en' and c['model']['streaming'] is False")
    run(*command, "--check")
    print("PASS", key, "upgrade" if upgrade else "full", identity["version"], expected, flush=True)


with tempfile.TemporaryDirectory() as scratch:
    work = Path(scratch)
    original = Path.cwd()
    try:
        os.chdir(work)
        checks = sums(tag)
        manifest = json.loads(fetch(tag, "workshop-update.json", checks).read_text())
        assert manifest["release"] == tag
        retained = manifest["full_base_releases"][key]
        assert re.fullmatch(r"workshop-[0-9]{4}\.[0-9]{2}\.[0-9]{2}\.[0-9]+", retained)
        assert tuple(map(int,retained[9:].split("."))) <= tuple(map(int,tag[9:].split(".")))
        assert not any(n.endswith("-full.zip") for n in checks)
        bootstrap = fetch(tag, "workshop_update_runtime.py", checks)
        fresh = unpack(tag, work / "fresh", checks)
        objects = work / "incremental"
        shutil.copyfile(work / (tag+"-workshop-update.json"),objects / "workshop-update.json")
        test(fresh, bootstrap, manifest, False)
        old = unpack(old_tag, work / "old", sums(old_tag))
        if windows:
            previous = work / "previous-browser.py"
            shutil.copyfile(old / "scripts/workshop_setup_browser.py", previous)
        test(old, bootstrap, manifest, True)
        if windows:
            subprocess.run([old / "hermes-runtime/python/python.exe", "-I", "-B", "-X", "utf8",
                            migration, previous, old / "scripts/workshop_setup_browser.py", role],
                           cwd=work, check=True, timeout=90)
        for name in ("setup_config.py", "使用说明.html", "scripts/workshop_update.py"):
            assert (old / name).read_bytes() == (fresh / name).read_bytes()
    finally:
        os.chdir(original)
