# Source and output recovery

The owner selected the existing local source as canonical on 2026-11-03. Missing source dependencies were restored from GitHub without replacing existing files. Authored data, fonts, licenses, build recipes and retained review metadata stay in Git.

Original pre-cleanup revision: `d8eb513d611d609dccff8c75ff86451884f24f7b`. Git history is preserved.

Existing installers and original screenshot evidence are stored in the unpublished draft release `storage-recovery-2026-11-03` in `Master1C8/HellTaker`. No screenshot was recompressed or visually re-reviewed. Every screenshot archive member was verified against its original Git blob.

Screenshot archive: `Helltaker-Original-Screenshot-Evidence.zip`

SHA-256: `30e6d97911c99290740f014797f3ad64d6e1d0585567977111fafa53b59363c1`

From the canonical project root, restore missing originals with an authenticated account:

```sh
mkdir -p .recovery
gh release download storage-recovery-2026-11-03 --repo Master1C8/HellTaker --pattern "Helltaker-Original-Screenshot-Evidence.zip" --dir .recovery
echo "30e6d97911c99290740f014797f3ad64d6e1d0585567977111fafa53b59363c1  .recovery/Helltaker-Original-Screenshot-Evidence.zip" | shasum -a 256 -c -
unzip -n ".recovery/Helltaker-Original-Screenshot-Evidence.zip" -d .
```

`unzip -n` preserves existing files; reconcile them separately before claiming an exact historical restore. Git clone does not automatically download draft assets. Other historical inputs remain recoverable with `git restore --source=<revision> --worktree -- <exact-path>`. The original installed game and toolchain may still be required for full patch regeneration. Storage verification does not establish a new runtime, signing, editorial or visual acceptance.
