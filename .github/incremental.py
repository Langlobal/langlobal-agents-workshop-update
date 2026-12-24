"""Stage only the incremental objects named by the operator-pinned manifest."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

out = Path("assets")
draft = json.loads(Path("draft.json").read_bytes())
manifest = json.loads((out/"workshop-update.json").read_bytes())
assert manifest["release"] == draft["tag_name"] and draft["draft"]
assert len(manifest["targets"]) == 8 and manifest["program_signature"]
assert not any(a["name"].endswith("-full.zip") for a in draft["assets"])


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def get(item):
    name, receipt = item
    sha, size = receipt["sha256"], receipt["size"]
    assert re.fullmatch("[a-z0-9][a-z0-9.-]+[.]zip", name) and not name.endswith("-full.zip")
    assert re.fullmatch("[0-9a-f]{64}", sha) and 0 < size <= 128*1024**2
    path = out/name
    # The release owner can pre-stage exact objects when the company mirror is
    # slow overseas. Check the service digest AND hash the bytes on this runner.
    existing = [item for item in draft["assets"] if item["name"] == name]
    if existing:
        item, = existing
        assert item["state"] == "uploaded" and item["size"] == size
        assert item["digest"] == "sha256:" + sha and type(item["id"]) is int
        with path.open("xb") as stream:
            subprocess.run(["gh", "api", "repos/" + os.environ["GH_REPO"] +
                            "/releases/assets/" + str(item["id"]),
                            "-H", "Accept: application/octet-stream"],
                           stdout=stream, check=True, timeout=180)
    elif name.startswith(("workshop-skills-", "workshop-runtime-", "hermes-webapp")):
        # Try the preceding stable archive before fetching a duplicate UI from the mirror.
        command = ["gh", "release", "download", "-p", name, "-D", "base"]
        if subprocess.run(command).returncode == 0 and digest(Path("base")/name) == sha:
            shutil.copyfile(Path("base")/name, path)
    if not path.exists():
        subprocess.run(["curl", "--proto", "=https", "-fsS", "--max-filesize", str(size),
                        "--retry", "2", "--retry-all-errors", "--connect-timeout", "20", "--max-time", "480",
                        "-o", path, "https://www.langlobal-tech.com/pa/workshop/objects/"+sha+".zip"], check=True)
    assert path.stat().st_size == size and digest(path) == sha
    print("Verified", name, flush=True)


with ThreadPoolExecutor(4) as pool:
    list(pool.map(get, manifest["assets"].items()))
checks = {p.name:digest(p) for p in sorted(out.iterdir())}
(out/"SHA256SUMS").write_text("".join(f"{value}  {name}\n" for name,value in checks.items()))
for asset in draft["assets"]:
    assert asset["state"] == "uploaded" and asset["digest"] == "sha256:"+digest(out/asset["name"])
