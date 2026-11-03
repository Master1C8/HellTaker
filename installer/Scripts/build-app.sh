#!/bin/zsh
# Adapted from the pinned Stardew base's universal app packaging.
set -euo pipefail
project_dir="${0:A:h:h}"
cd "$project_dir"
export DEVELOPER_DIR="${DEVELOPER_DIR:-$(xcode-select -p)}"
output="${HELLTAKER_RELEASE_OUTPUT:-$project_dir/../dist/helltaker-localization-installer-0.1.0}"
if [[ -e "$output" ]]; then
  print -u2 "Release directory exists; reconcile it before rebuilding: $output"
  exit 1
fi
python3 "$project_dir/../scripts/restore_archival_inputs.py" --input macos-packs
python3 Scripts/prepare_payload.py --verify
scratch="${HELLTAKER_SWIFT_SCRATCH_PATH:-$project_dir/.build-app}"
for architecture in arm64 x86_64; do
  swift build --build-system native -c release --disable-sandbox \
    --scratch-path "$scratch/$architecture" --triple "$architecture-apple-macosx14.0"
done
mkdir -p "$output"
app="$output/Helltaker Languages.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
arm_bin=$(swift build --build-system native -c release --disable-sandbox --scratch-path "$scratch/arm64" --triple arm64-apple-macosx14.0 --show-bin-path)
x86_bin=$(swift build --build-system native -c release --disable-sandbox --scratch-path "$scratch/x86_64" --triple x86_64-apple-macosx14.0 --show-bin-path)
lipo -create "$arm_bin/HelltakerInstaller" "$x86_bin/HelltakerInstaller" \
  -output "$app/Contents/MacOS/HelltakerInstaller"
cp App/Info.plist "$app/Contents/Info.plist"
cp App/App.icns "$app/Contents/Resources/App.icns"
cp -R Resources/Packs "$app/Contents/Resources/"
cp Resources/PackageConfig.json "$app/Contents/Resources/"
codesign --force --deep --sign - "$app"
codesign --verify --deep --strict "$app"
cp PLAYER_GUIDE.txt "$output/README.txt"
ditto -c -k --keepParent "$app" "$output/Helltaker-Languages-0.1.0-macOS.zip"
print "$output"
