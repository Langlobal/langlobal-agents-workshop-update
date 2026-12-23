"""Reconstruct a disposable test installation from the historical base and verified deltas."""
import base64
from concurrent.futures import ProcessPoolExecutor
import shutil
import subprocess
import hashlib
import json
import os
from pathlib import Path
from zipfile import ZipFile

ROOT = "hermes-runtime/source/"
WEB = ROOT + "apps/desktop/dist-webapp/"
MANIFEST = "workshop-update.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_path(name):
    if name.startswith("/") or "\\" in name or ".." in name.split("/") or ":" in name:
        raise ValueError(name)


def retag(base, output, manifest, tag):
    """Derive a full release from Latest. Only change the release binding in the launchers."""
    old_tag = manifest["release"]
    assert old_tag != tag
    manifest["release"] = tag
    manifest["full_base_releases"] = dict.fromkeys(manifest["targets"], tag)
    marker = b"\n# WORKSHOP_RUNTIME_DATA: "
    for target in manifest["targets"].values():
        name = target["launcher"]
        assert digest(base / name) == manifest["assets"][name]["sha256"]
        with ZipFile(base / name) as src, ZipFile(output / name, "w") as dest:
            assert src.namelist().count("scripts/workshop_update.py") == 1
            for item in src.infolist():
                data = src.read(item)
                if item.filename == "scripts/workshop_update.py":
                    head, sep, body = data.partition(marker)
                    encoded, _, tail = body.partition(b"\n")
                    pending = json.loads(base64.b64decode(encoded, validate=True))
                    assert sep and pending["release"] == old_tag
                    pending["release"] = tag
                    data = head + sep + base64.b64encode(json.dumps(pending).encode()) + b"\n" + tail
                dest.writestr(copy(item), data)
        manifest["assets"][name].update(size=(output / name).stat().st_size, sha256=digest(output / name))
    (output / MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")


def materialize(base, output, key, manifest, directory):
    role, platform = key.split("/")
    windows = platform == "win32-x64"
    prefix = role + ("/" if windows else "-mac/")
    package = f"workshop-{role}-{platform}-full.zip"
    target = manifest["targets"][key]
    transition = manifest["runtime_upgrade"]
    web = transition["webapp"]
    state = {"target": key, "release": manifest["release"], "assets": {
        part: manifest["assets"][web if part == "webapp" else name]["sha256"]
        for part, name in target.items()}}
    revision = manifest.get("model_revision_by_target", {}).get(key, manifest.get("model_revision"))
    if revision:
        state["model_revision"] = revision
    with ZipFile(base / package) as src:
        def original_hash(path):
            if prefix + path not in src.NameToInfo:
                return None
            return hashlib.sha256(src.read(prefix + path)).hexdigest()

        def overlay(name):
            with ZipFile(output / name) as patch:
                result = {}
                for path in patch.namelist():
                    check_path(path)
                    assert not path.endswith("/") and path not in result
                    result[path] = patch.read(path)
                return result

        def matches(path, data, allowed):
            if original_hash(path) not in {*allowed, hashlib.sha256(data).hexdigest()}:
                raise ValueError(f"Unexpected base file in {key}: {path}")

        assert prefix + "setup_config.py" in src.NameToInfo, prefix
        if prefix + ".workshop-release.json" in src.NameToInfo:
            assert json.loads(src.read(prefix + ".workshop-release.json"))["target"] == key
        changes = overlay(target["launcher"])
        script = changes["scripts/workshop_update.py"]
        for title, marker in [("使用说明.html", b"GUIDE"), ("Start Agent.exe", b"STARTER")]:
            if windows or marker == b"GUIDE":
                changes[title] = base64.b64decode(
                    script.split(b"\n# WORKSHOP_" + marker + b"_DATA: ")[1].splitlines()[0], validate=True)
                assert changes[title]
        removed = set()
        source = ROOT + ".workshop-source.json"
        commit = json.loads(src.read(prefix + source))["commit"]
        if commit != transition["to"]:
            route = transition if commit == transition["from"] else transition["alternates"][commit]
            patch = overlay(route["payloads"][platform])
            plan = json.loads(patch.pop(".workshop-runtime-delta.json"))
            assert set(plan["previous"]) == set(patch)
            for path, data in patch.items():
                assert path.startswith(ROOT) and not path.startswith(WEB)
                if path not in (source, ROOT + "install-stamp.json"):
                    matches(path, data, [plan["previous"][path]])
            for path, before in plan["removed"].items():
                assert path.startswith(ROOT) and not path.startswith(WEB)
                assert original_hash(path) in (None, before), path
                removed.add(path)
            assert json.loads(patch[source])["commit"] == transition["to"]
            changes.update(patch)
        skills = overlay(target["skills"])
        allowed = "data/skills/" if windows else "skills/"
        receipt = manifest["assets"][target["skills"]]
        assert set(skills) == set(receipt["previous"])
        for path, data in skills.items():
            assert path.startswith(allowed)
            matches(path, data, [receipt["previous"][path], *receipt.get("compatible_previous", {}).get(path, [])])
        for path, before in receipt.get("removed", {}).items():
            assert path.startswith(allowed)
            if original_hash(path) == before:
                removed.add(path)
        changes.update(skills)
        changes[".workshop-release.json"] = (json.dumps(state, indent=2) + "\n").encode()
        assert not removed.intersection(changes)
        expected = {p: hashlib.sha256(b).digest() for p,b in changes.items()}
        # Install directly into the disposable runner. Do not produce an installer ZIP.
        if windows:
            src.extractall(directory)
        else:
            subprocess.run(["ditto", "-x", "-k", base / package, directory], check=True)
        root = (directory / prefix).resolve(strict=True)
        assert root.parent == directory.resolve()
        def location(name):
            check_path(name)
            f = root / name
            assert f.resolve() == f and f.is_relative_to(root)
            return f

        shutil.rmtree(location(WEB))
        for name in removed:
            location(name).unlink(missing_ok=True)
        for name, data in changes.items():
            dest = location(name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        with ZipFile(output / web) as ui:
            for entry in ui.infolist():
                assert entry.filename.startswith(WEB) and not entry.is_dir()
                dest = location(entry.filename)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as f:
                    f.write(ui.read(entry))
        assert all(hashlib.sha256(location(n).read_bytes()).digest() == h for n,h in expected.items())
        assert all(not location(n).exists() for n in removed)
        assert json.loads(location(source).read_bytes())["commit"] == transition["to"]
        assert b'agent["reasoning_effort"] = "high"' in location("setup_config.py").read_bytes()
        assert not list(root.rglob("modules/game-media-lqa"))
        return root
