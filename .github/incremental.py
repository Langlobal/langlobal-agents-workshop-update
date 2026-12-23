"""Stage only the incremental objects named by the operator-pinned manifest."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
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
    # Reuse unchanged incremental components from previously verified GitHub tags.
    for tag in ("workshop-2026.12.22.10",):
        if name != "hermes-webapp-107.zip" and name.startswith(("workshop-skills-", "workshop-runtime-", "hermes-webapp")):
            if subprocess.run(["gh", "release", "download", tag, "-p", name, "-D", "base"]).returncode == 0:
                if digest(Path("base")/name) == sha:
                    shutil.copyfile(Path("base")/name, path)
                    break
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
