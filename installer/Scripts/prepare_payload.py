#!/usr/bin/env python3
"""Pin and verify existing reviewed archives; never read or modify a running game."""
import hashlib
import json
import shutil
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "installer"
DATA = "helltaker_osx.app/Contents/Resources/Data/"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_text())


def verify_archive(path, descriptor):
    assert sha(path.read_bytes()) == descriptor["sha256"], f"Archive changed: {path}"
    with zipfile.ZipFile(path) as z:
        members = z.infolist()
        names = [m.filename for m in members]
        assert len(names) == len(set(names)), "Duplicate archive member"
        for member in members:
            p = PurePosixPath(member.filename)
            assert str(p) == member.filename and not p.is_absolute()
            assert all(x not in ("", ".", "..") for x in member.filename.split("/"))
            assert "\\" not in member.filename
            assert stat.S_IFMT(member.external_attr >> 16) == stat.S_IFREG
        manifest = json.loads(z.read("manifest.json"))
        assert manifest["platform"] == "macos" and manifest["steamBuildId"] == "6791993"
        assert manifest["releaseReady"] is False and manifest["texturesChanged"] is False
        assert set(names) == set(manifest["files"]) | {"manifest.json"}
        for name, row in manifest["files"].items():
            content = z.read(name)
            assert sha(content) == row["sha256"] and len(content) == row["bytes"]
        for name, key in [("metadata/native-candidate.json", "nativeCandidateSha256"),
                          ("metadata/editorial.json", "editorialReceiptSha256")]:
            assert sha(z.read(name)) == descriptor[key]
        editorial = json.loads(z.read("metadata/editorial.json"))
        final = json.loads(z.read("metadata/independent-final.json"))
        assert final["status"] == "clean" and not any(final[k] for k in ("findings", "unread_ids", "needs_context"))
        for name, key in [("logical/translation.json", "externalTargetSha256"),
                          ("logical/initial-translation.json", "initialTargetSha256"),
                          ("logical/glossary.json", "glossarySha256"),
                          ("metadata/independent-final.json", "finalIndependentReportSha256")]:
            assert sha(z.read(name)) == editorial[key]
        assert z.testzip() is None
        return manifest


def main():
    index_path = ROOT / "evidence/full-text-draft-delivery-index-2026-10-24-001.json"
    index = load(index_path)
    overrides = {
        "ja": "dist/helltaker-6791993-native-layout-2026-10-25-002/Helltaker-6791993-ja-native-layout.zip.json",
        "vi": "dist/helltaker-6791993-native-layout-2026-10-25-003/Helltaker-6791993-vi-native-layout.zip.json",
    }
    source = load(ROOT / "resources/source.json")
    native = load(ROOT / "evidence/unity-discovery-v2/source-files.json")
    originals = {k: v["sha256"] for k, v in source["files"].items()}
    originals.update({DATA + k: v["sha256"] for k, v in native.items() if k.startswith("level") or k == "sharedassets0.assets"})
    originals[DATA + "Managed/Assembly-CSharp.dll"] = native["Managed/Assembly-CSharp.dll"]["sha256"]
    assert len(originals) == 79
    catalog = load(ROOT / "shared/site-locales.json")["locales"]
    assert set(index["locales"]) == {r["code"] for r in catalog} - {"en"}
    config = dict(schemaVersion=1, packageID="fun.vnrevival.helltaker.languages", version="0.1.0",
                  steamAppID="1289310", steamBuildID="6791993", platform="macos", releaseReady=False,
                  originals=originals, identity={DATA + k: native[k]["sha256"] for k in ("globalgamemanagers", "globalgamemanagers.assets")},
                  languages=[])
    sources = []
    for row in catalog:
        code = row["code"]
        if code == "en":
            continue
        if code in overrides:
            descriptor = load(ROOT / overrides[code])
            path = ROOT / descriptor["archivePath"]
            assert descriptor["locale"] == code and not descriptor["authoredWordingChanged"]
            assert not descriptor["fontAssetBytesChanged"] and not descriptor["texturesChanged"]
        else:
            descriptor = index["locales"][code]
            path = ROOT / "dist/helltaker-6791993-text-drafts-001" / descriptor["archive"]
        manifest = verify_archive(path, descriptor)
        assert manifest["locale"] == code
        files = {n[len("payload/"):]: r["sha256"] for n, r in manifest["files"].items() if n.startswith("payload/")}
        assert set(files) == set(originals)
        target = APP / "Resources/Packs" / (code + ".zip")
        if target.exists():
            assert sha(target.read_bytes()) == descriptor["sha256"], "Existing generated archive differs"
        else:
            shutil.copyfile(path, target)
        config["languages"].append(dict(code=code, nativeName=row["nativeName"], archive=target.name,
                                        sha256=descriptor["sha256"], files=files))
        sources.append(dict(locale=code, path=str(path.relative_to(ROOT)), sha256=descriptor["sha256"],
                            nativeCandidateSha256=descriptor["nativeCandidateSha256"],
                            editorialReceiptSha256=descriptor["editorialReceiptSha256"],
                            sourceCodeCommit=manifest["sourceCodeCommit"]))
    (APP / "Resources/PackageConfig.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    (APP / "payload-provenance.json").write_text(json.dumps(dict(
        format="helltaker-installer-inputs-v1", archives=sources,
        baseProject="StardewTranslationInstaller", baseRevision="84441ee086e56aee619cbd52257e6584b1d68be2",
        sharedCatalogSha256=sha((ROOT / "shared/site-locales.json").read_bytes()),
        sourceIndexSha256=sha(index_path.read_bytes()), releaseReady=False), indent=2) + "\n")
    print(f"Verified {len(sources)} archives, {sum(p.stat().st_size for p in (APP / 'Resources/Packs').glob('*.zip')):,} bytes")


def verify_prepared():
    """Build from committed resources without requiring the old generated dist trees."""
    config = load(APP / "Resources/PackageConfig.json")
    provenance = load(APP / "payload-provenance.json")
    catalog_path = ROOT / "shared/site-locales.json"
    assert sha(catalog_path.read_bytes()) == provenance["sharedCatalogSha256"]
    catalog = {r["code"]: r["nativeName"] for r in load(catalog_path)["locales"] if r["code"] != "en"}
    pinned = {row["locale"]: row for row in provenance["archives"]}
    assert len(pinned) == len(config["languages"]) == 30
    assert set(pinned) == set(catalog) == {row["code"] for row in config["languages"]}
    assert config["steamBuildID"] == "6791993" and config["platform"] == "macos" and not config["releaseReady"]
    for row in config["languages"]:
        assert row["archive"] == row["code"] + ".zip"
        assert row["nativeName"] == catalog[row["code"]]
        assert row["sha256"] == pinned[row["code"]]["sha256"]
        path = APP / "Resources/Packs" / row["archive"]
        # The separately pinned archive digest authenticates these embedded references.
        assert sha(path.read_bytes()) == row["sha256"]
        # Layout-correction archives retain a historical top-level candidate shortcut;
        # bind to the correction receipt pinned in provenance and the actual member.
        descriptor = {key: pinned[row["code"]][key] for key in ("nativeCandidateSha256", "editorialReceiptSha256")}
        descriptor["sha256"] = row["sha256"]
        manifest = verify_archive(path, descriptor)
        assert manifest["locale"] == row["code"]
        assert row["files"] == {n[len("payload/"):]: r["sha256"] for n, r in manifest["files"].items() if n.startswith("payload/")}
        assert set(row["files"]) == set(config["originals"]) and len(row["files"]) == 79
    assert {p.name for p in (APP / "Resources/Packs").iterdir()} == {r["archive"] for r in config["languages"]}
    print("Verified all 30 committed installer archives and their complete manifests")


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify"]:
        verify_prepared()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("Usage: prepare_payload.py [--verify]")
