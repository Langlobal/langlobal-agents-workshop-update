"""Build PM full packages from a published base and a frontend/launcher-only release."""
import base64
import hashlib
import json
import os
from pathlib import Path
from zipfile import ZipFile

WEB = "hermes-runtime/source/apps/desktop/dist-webapp/"
MANIFEST = "workshop-update.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def repack(base, output, platform, manifest):
    key = "pm/" + platform
    prefix = "pm/" if platform.startswith("win32") else "pm-mac/"
    package = f"workshop-pm-{platform}-full.zip"
    launcher = manifest["targets"][key]["launcher"]
    web = manifest["runtime_upgrade"]["webapp"]
    with ZipFile(output / launcher) as patch:
        script = patch.read("scripts/workshop_update.py")
        guide = base64.b64decode(script.split(b"\n# WORKSHOP_GUIDE_DATA: ")[1].splitlines()[0], validate=True)
        replacements = {
            "scripts/workshop_update.py": script,
            "setup_config.py": patch.read("setup_config.py"),
            "使用说明.html": guide,
        }
    with ZipFile(base / package) as src, ZipFile(output / web) as ui, ZipFile(output / package, "w") as dest:
        state = json.loads(src.read(prefix + ".workshop-release.json"))
        assert state["target"] == key and manifest["full_base_releases"][key] == manifest["release"]
        state["release"] = manifest["release"]
        state["assets"].update(launcher=digest(output / launcher), webapp=digest(output / web))
        replacements[".workshop-release.json"] = (json.dumps(state, indent=2) + "\n").encode()
        for entry in src.infolist():
            if entry.filename.startswith(prefix + WEB):
                continue
            key = entry.filename.removeprefix(prefix)
            content = replacements.pop(key) if key in replacements else src.read(entry)
            dest.writestr(entry, content)
        assert not replacements, replacements
        for entry in ui.infolist():
            assert entry.filename.startswith(WEB) and ".." not in entry.filename and "\\" not in entry.filename
            content = ui.read(entry)
            entry.filename = prefix + entry.filename
            dest.writestr(entry, content)
    with ZipFile(output / package) as result:
        assert result.testzip() is None
        assert len(result.namelist()) == len(set(result.namelist()))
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
