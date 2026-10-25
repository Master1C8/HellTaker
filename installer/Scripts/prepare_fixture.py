#!/usr/bin/env python3
"""Read only the pinned original files; create a non-runnable disposable test fixture."""
import hashlib
import json
import os
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
config = json.loads((APP / "Resources/PackageConfig.json").read_text())
roots = [APP.parent / "build/ru-installed-backup-001", APP.parent / "build/ru-runtime",
         Path.home() / "Library/Application Support/Steam/steamapps/common/Helltaker"]
fixture = APP / ".build/FixtureOriginals"
files = config["originals"] | config["identity"]
for name, expected in files.items():
    candidates = [root / name for root in roots]
    matching = [p for p in candidates if p.is_file() and not p.is_symlink()
                and hashlib.sha256(p.read_bytes()).hexdigest() == expected]
    assert matching, f"No hash-matched original or retained backup: {name}"
    data = matching[0].read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, f"Source changed during fixture creation: {name}"
    target = fixture / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_bytes() == data, f"Existing fixture changed: {name}"
    else:
        target.write_bytes(data)
marker = fixture / "helltaker_osx.app/Contents/MacOS/Helltaker"
marker.parent.mkdir(parents=True, exist_ok=True)
marker.write_text("Non-runnable installer fixture. Never execute.\n")
os.chmod(marker, 0o755)
print(f"Read-only source check: {len(files)} originals; disposable non-runnable fixture prepared")
