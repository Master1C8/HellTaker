#!/usr/bin/env python3
"""Verify the delivered ZIP and app statically, without opening either application."""
import hashlib
import json
import plistlib
import subprocess
import tempfile
import zipfile
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parent
release = ROOT / "dist/helltaker-localization-installer-0.1.0"
archive = release / "Helltaker-Languages-0.1.0-macOS.zip"
assert archive.stat().st_size <= 100_000_000, "Distributable exceeds 100 MB"
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
with tempfile.TemporaryDirectory(prefix="helltaker-delivery-") as temp:
    extracted = Path(temp)
    subprocess.run(["/usr/bin/ditto", "-x", "-k", str(archive), str(extracted)], check=True)
    app = extracted / "Helltaker Languages.app"
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(app)], check=True)
    executable = app / "Contents/MacOS/HelltakerInstaller"
    architectures = subprocess.check_output(["/usr/bin/lipo", "-archs", str(executable)], text=True).split()
    assert set(architectures) == {"arm64", "x86_64"}
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    assert info["LSMinimumSystemVersion"] == "14.0"
    assert info["CFBundleIdentifier"] == "fun.vnrevival.helltaker.languages"
    assert info["CFBundleExecutable"] == "HelltakerInstaller"
    resources = app / "Contents/Resources"
    assert (resources / "PackageConfig.json").read_bytes() == (APP / "Resources/PackageConfig.json").read_bytes()
    config = json.loads((resources / "PackageConfig.json").read_text())
    assert len(config["languages"]) == 30 and len(config["originals"]) == 79
    for pack in config["languages"]:
        data = (resources / "Packs" / pack["archive"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == pack["sha256"]
        with zipfile.ZipFile(resources / "Packs" / pack["archive"]) as z:
            manifest = json.loads(z.read("manifest.json"))
            assert manifest["locale"] == pack["code"]
            assert {n[len("payload/"):]: row["sha256"] for n, row in manifest["files"].items()
                    if n.startswith("payload/")} == pack["files"]
            for name, row in manifest["files"].items():
                assert hashlib.sha256(z.read(name)).hexdigest() == row["sha256"]
    assert len(list((resources / "Packs").iterdir())) == 30
    # Verify the unpacked delivery bytes match the local app, including permissions.
    local = release / app.name
    delivered_files = {p.relative_to(app) for p in app.rglob("*") if p.is_file()}
    assert delivered_files == {p.relative_to(local) for p in local.rglob("*") if p.is_file()}
    for relative in delivered_files:
        assert (app / relative).read_bytes() == (local / relative).read_bytes()
        assert ((app / relative).stat().st_mode & 0o777) == ((local / relative).stat().st_mode & 0o777)
    result = dict(format="helltaker-installer-static-verification-v1", archive=archive.name,
                  bytes=archive.stat().st_size, sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                  architectures=sorted(architectures), appBytes=sum((app / p).stat().st_size for p in delivered_files),
                  localeCount=30, payloadFilesPerLocale=79, signature="ad-hoc signature verified after ZIP extraction",
                  appAndArchiveParity="passed", archiveAndPayloadHashes="passed", notarization="not-run",
                  realGameInstallation="not-run", gameLaunch="not-run", nativeUI="not-run",
                  finalGameAcceptance="pending", releaseReady=False, originalTexturesChanged=False)
    (release / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
