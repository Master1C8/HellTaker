#!/bin/zsh
# Adapted from StardewTranslationInstaller/Scripts/build-windows-release.sh.
set -euo pipefail
project_dir="${0:A:h:h}"
root="${project_dir:h:h}"
cd "$project_dir"
output="${HELLTAKER_RELEASE_OUTPUT:-$root/dist/helltaker-localization-installer-0.1.0-windows}"
[[ ! -e "$output" ]] || { print -u2 "Release directory exists; reconcile it before rebuilding: $output"; exit 1; }
compiler="${WINDOWS_CC:-/opt/homebrew/bin/x86_64-w64-mingw32-gcc}"
windres="${WINDOWS_WINDRES:-/opt/homebrew/bin/x86_64-w64-mingw32-windres}"
magick="${MAGICK:-/opt/homebrew/bin/magick}"
for tool in "$compiler" "$windres" "$magick" /usr/bin/sips; do
  [[ -x "$tool" ]] || { print -u2 "Required build tool is missing: $tool"; exit 1; }
done
python="${HELLTAKER_PYTHON:-python3}"
"$python" "$root/scripts/restore_archival_inputs.py" --input windows-packs
"$python" Scripts/prepare_payload.py --verify
mkdir -p "$root/installer/.build-app"
work="$(mktemp -d "$root/installer/.build-app/windows.XXXXXX")"
trap 'rm -rf "$work"' EXIT
sips -s format png "$root/installer/App/App.icns" --out "$work/App.png" >/dev/null
"$magick" "$work/App.png" -define icon:auto-resize=256,128,64,48,32,16 "$work/App.ico"
cp Installer.manifest Installer.rc "$work/"
(
  cd "$work"
  "$windres" -DVERSION_MAJOR=0 -DVERSION_MINOR=1 -DVERSION_PATCH=0 \
    -DVERSION_TEXT='\"0.1.0\"' Installer.rc -O coff -o InstallerResources.o
)
mkdir -p "$output/Helltaker Languages/Resources"
stage="$output/Helltaker Languages"
"$compiler" -std=c11 -O2 -s -Wall -Wextra -Werror -municode -mwindows \
  HelltakerInstaller.c "$work/InstallerResources.o" -o "$stage/Helltaker Languages.exe" \
  -lcomctl32 -lshell32 -lole32 -luuid
cp install.ps1 InstallerCore.psm1 Resources/PackageConfig.json "$stage/Resources/"
cp -R Resources/Packs "$stage/Resources/"
cp PLAYER_GUIDE.txt "$stage/README.txt"
python3 - "$stage" "$output/Helltaker-Languages-0.1.0-Windows.zip" <<'PY'
from pathlib import Path
import stat,sys,zipfile
stage,output=map(Path,sys.argv[1:])
with zipfile.ZipFile(output,'x') as z:
    for path in sorted(stage.rglob('*')):
        if not path.is_file(): continue
        name=stage.name+'/'+path.relative_to(stage).as_posix()
        info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
        info.create_system=3
        info.external_attr=(stat.S_IFREG|0o644)<<16
        info.compress_type=zipfile.ZIP_STORED if path.suffix=='.zip' else zipfile.ZIP_DEFLATED
        z.writestr(info,path.read_bytes(),compresslevel=9)
with zipfile.ZipFile(output) as z: assert z.testzip() is None
assert output.stat().st_size<=100_000_000,'Distributable exceeds 100 MB'
print(output)
PY
cp PLAYER_GUIDE.txt "$output/README.txt"
file "$stage/Helltaker Languages.exe"
