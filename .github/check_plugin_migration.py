"""Exercise two offline sign-ins in a disposable profile with legacy Windows paths."""
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import zipfile


def offline_only(event, args):
    if event in ("socket.connect", "socket.getaddrinfo"):
        raise RuntimeError("Unexpected network access in offline sign-in")


def bundle(path):
    encoded = re.search(rb'NETWORK_BUNDLE\s*=\s*b"([A-Za-z0-9+/=]+)"', Path(path).read_bytes())
    return zipfile.ZipFile(io.BytesIO(base64.b64decode(encoded[1], validate=True)))


def main(previous, current, role):
    sys.addaudithook(offline_only)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "Workshop 测试"
        app = root / ".pa/app"
        with bundle(current) as archive:
            archive.extractall(app)
        sys.path.insert(0, str(app))
        import manage

        profile = dict(id="b"*12, token="synthetic-legacy-only", notice="dialogue-v2",
                       role=role, platform="win32-x64", channel="pilot", since=0, account="synthetic")
        cred = root / ".pa/device.json"
        manifest = root / ".pa/managed.json"
        manage.write(cred, profile)
        legacy, expected = {}, {}
        with bundle(previous) as original:
            for dst, src in (("__init__.py", "plugin.py"), ("plugin.yaml", "plugin.yaml")):
                rel = "data/plugins/langlobal-pa/" + dst
                before, after = original.read(src), (app / src).read_bytes()
                if dst == "__init__.py" and before == after:
                    before += b"\n# synthetic previous version\n"
                manage.atomic(root / rel, before)
                legacy[rel.replace("/", "\\")] = hashlib.sha256(before).hexdigest()
                expected[rel] = hashlib.sha256(after).hexdigest()
        manage.write(manifest, legacy)

        def fixture(route, token, body=None):
            assert token == profile["token"]
            if route == "network/device-key":
                return {"state": "deferred"}
            assert route == "network/me"
            return dict(account=profile["account"], role=role)

        synced = []
        manage.api = fixture
        manage.busy = lambda _: False
        manage.sync_personal = lambda d: synced.append(d.meta["id"])
        sys.argv = ["manage.py", "signin"]
        for attempt in (1, 2):
            manage.main()
            assert synced == [profile["id"]] * attempt and manage.read(cred) == profile
            assert manage.read(manifest) == expected
            assert all(hashlib.sha256((root / path).read_bytes()).hexdigest() == value
                       for path, value in expected.items())
        print(role + "/win32-x64 offline legacy plugin migration and two sign-ins passed", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
