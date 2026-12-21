"""Assemble public installers using only published bases and verified update files."""
import base64
from concurrent.futures import ProcessPoolExecutor
from copy import copy
import hashlib
import json
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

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


def repack(base, output, key, manifest):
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
        with ZipFile(output / package, "w", compression=ZIP_DEFLATED, compresslevel=2) as dest:
            for entry in src.infolist():
                path = entry.filename.removeprefix(prefix)
                if path.startswith(WEB) or path in removed:
                    continue
                data = changes.pop(path) if path in changes else src.read(entry)
                dest.writestr(copy(entry), data, compresslevel=2)
            for name, data in changes.items():
                dest.writestr(prefix + name, data)
            with ZipFile(output / web) as ui:
                for entry in ui.infolist():
                    check_path(entry.filename)
                    assert entry.filename.startswith(WEB)
                    data = ui.read(entry)
                    entry.filename = prefix + entry.filename
                    dest.writestr(entry, data)
    with ZipFile(output / package) as result:
        assert result.testzip() is None and len(result.namelist()) == len(set(result.namelist()))
        assert all(hashlib.sha256(result.read(prefix + n)).digest() == h for n,h in expected.items())
        assert all(prefix + n not in result.NameToInfo for n in removed)
        assert json.loads(result.read(prefix + source))["commit"] == transition["to"]
        assert b'agent["reasoning_effort"] = "high"' in result.read(prefix + "setup_config.py")
        assert not any("/modules/game-media-lqa/" in n for n in result.namelist())
    print(package, digest(output / package), flush=True)


if __name__ == "__main__":
    base, output = Path("base"), Path("assets")
    manifest = json.loads((output / MANIFEST).read_text())
    old = json.loads((base / MANIFEST).read_text())
    assert old["runtime_upgrade"] == manifest["runtime_upgrade"] and old["targets"] == manifest["targets"]
    if os.getenv("REBUILD_TAG"):
        assert old == manifest
        retag(base, output, manifest, os.environ["REBUILD_TAG"])
    allowed = {manifest["runtime_upgrade"]["webapp"], *(row["launcher"] for row in manifest["targets"].values())}
    assert set(old["assets"]) == set(manifest["assets"])
    for name, receipt in manifest["assets"].items():
        assert name in allowed or old["assets"][name] == receipt
        assert digest(output / name) == receipt["sha256"] and (output / name).stat().st_size == receipt["size"]
    if os.getenv("FULL", "true") == "true":
        assert set(manifest["full_base_releases"]) == set(manifest["targets"])
        assert set(manifest["full_base_releases"].values()) == {manifest["release"]}
        with ProcessPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(repack, base, output, key, manifest) for key in sorted(manifest["targets"])]
            for job in jobs:
                job.result()
    else:
        assert old.get("full_base_releases") == manifest.get("full_base_releases")
    (output / "SHA256SUMS").write_text("".join(
        f"{digest(path)}  {path.name}\n" for path in sorted(output.iterdir()) if path.name != "SHA256SUMS"
    ))
