"""Build PM full packages from a published base and a frontend/launcher-only release."""
import base64
from copy import copy
import hashlib
import json
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

WEB = "hermes-runtime/source/apps/desktop/dist-webapp/"
MANIFEST = "workshop-update.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def runtime_patch(src, prefix, platform, output, manifest):
    """Bring an older full installer up to the runtime used by the current release."""
    root = "hermes-runtime/source/"
    receipt = root + ".workshop-source.json"
    commit = json.loads(src.read(prefix + receipt))["commit"]
    transition = manifest["runtime_upgrade"]
    if commit == transition["to"]:
        return {}
    route = transition if commit == transition["from"] else transition["alternates"][commit]
    name = route["payloads"][platform]
    assert digest(output / name) == manifest["assets"][name]["sha256"]
    result = {}
    with ZipFile(output / name) as patch:
        index = ".workshop-runtime-delta.json"
        plan = json.loads(patch.read(index))
        assert not plan["removed"], "A delta with removals needs a full rebuild"
        assert set(plan["previous"]) == set(patch.namelist()) - {index}
        for path, before in plan["previous"].items():
            assert path.startswith(root) and not path.startswith(WEB)
            assert ".." not in path and "\\" not in path
            original = prefix + path
            if path not in (receipt, root + "install-stamp.json"):
                current = hashlib.sha256(src.read(original)).hexdigest() if original in src.NameToInfo else None
                assert current == before, path
            result[path] = patch.read(path)
    assert json.loads(result[receipt])["commit"] == transition["to"]
    return result


def repack(base, output, platform, manifest):
    key = "pm/" + platform
    prefix = "pm/" if platform.startswith("win32") else "pm-mac/"
    package = f"workshop-pm-{platform}-full.zip"
    launcher = manifest["targets"][key]["launcher"]
    web = manifest["runtime_upgrade"]["webapp"]
    with ZipFile(output / launcher) as patch:
        replacements = {path: patch.read(path) for path in patch.namelist()}
        script = replacements["scripts/workshop_update.py"]
        replacements["使用说明.html"] = base64.b64decode(
            script.split(b"\n# WORKSHOP_GUIDE_DATA: ")[1].splitlines()[0], validate=True)
    with (ZipFile(base / package) as src, ZipFile(output / web) as ui,
          ZipFile(output / package, "w", compression=ZIP_DEFLATED) as dest):
        state = json.loads(src.read(prefix + ".workshop-release.json"))
        assert state["target"] == key and manifest["full_base_releases"][key] == manifest["release"]
        assert state["assets"]["skills"] == digest(output / manifest["targets"][key]["skills"])
        state["release"] = manifest["release"]
        state["assets"].update(launcher=digest(output / launcher), webapp=digest(output / web))
        replacements[".workshop-release.json"] = (json.dumps(state, indent=2) + "\n").encode()
        assert all(prefix + name in src.NameToInfo for name in replacements)
        replacements.update(runtime_patch(src, prefix, platform, output, manifest))
        for entry in src.infolist():
            if entry.filename.startswith(prefix + WEB):
                continue
            path = entry.filename.removeprefix(prefix)
            content = replacements.pop(path) if path in replacements else src.read(entry)
            dest.writestr(copy(entry), content)
        for name, content in replacements.items():
            assert name.startswith("hermes-runtime/source/")
            dest.writestr(prefix + name, content)
        for entry in ui.infolist():
            assert entry.filename.startswith(WEB) and ".." not in entry.filename and "\\" not in entry.filename
            content = ui.read(entry)
            entry.filename = prefix + entry.filename
            dest.writestr(entry, content)
    with ZipFile(output / package) as result:
        assert result.testzip() is None
        assert len(result.namelist()) == len(set(result.namelist()))
        with ZipFile(output / manifest["targets"][key]["skills"]) as skills:
            assert all(result.read(prefix + n) == skills.read(n) for n in skills.namelist())
    print(package, digest(output / package), flush=True)


if __name__ == "__main__":
    base, output = Path("base"), Path("assets")
    manifest = json.loads((output / MANIFEST).read_text())
    old = json.loads((base / MANIFEST).read_text())
    assert old["runtime_upgrade"] == manifest["runtime_upgrade"] and old["targets"] == manifest["targets"]
    allowed = {manifest["runtime_upgrade"]["webapp"], *(row["launcher"] for row in manifest["targets"].values())}
    for name, receipt in manifest["assets"].items():
        assert name in allowed or old["assets"][name] == receipt
        assert digest(output / name) == receipt["sha256"] and (output / name).stat().st_size == receipt["size"]
    if os.getenv("FULL", "true") == "true":
        for platform in ("darwin-arm64", "win32-x64"):
            repack(base, output, platform, manifest)
    else:
        assert old.get("full_base_releases") == manifest.get("full_base_releases")
        assert set(old["assets"]) == set(manifest["assets"])
    (output / "SHA256SUMS").write_text("".join(
        f"{digest(path)}  {path.name}\n" for path in sorted(output.iterdir()) if path.name != "SHA256SUMS"
    ))
