#!/bin/zsh
# Same coherent CLT/Testing setup as the pinned Stardew base.
set -euo pipefail
cd "${0:A:h:h}"
export DEVELOPER_DIR="${DEVELOPER_DIR:-$(xcode-select -p)}"
frameworks="$DEVELOPER_DIR/Library/Developer/Frameworks"
python3 Scripts/prepare_fixture.py
export HELLTAKER_FIXTURE_ROOT="$PWD/.build/FixtureOriginals"
export HELLTAKER_INSTALLER_RESOURCES="${HELLTAKER_INSTALLER_RESOURCES:-$PWD/Resources}"
swift test --build-system native --disable-sandbox --no-parallel --disable-xctest \
  -Xswiftc -F -Xswiftc "$frameworks" -Xlinker -rpath -Xlinker "$frameworks" "$@"
