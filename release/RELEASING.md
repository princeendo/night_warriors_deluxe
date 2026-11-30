# Making a Release

The `v0.3.0` release is **0.3.0: Training Mode**. It uses the
[EXP-0068 build](../research/experiments/EXP-0068/README.md), which also
includes the regional title art. The release patch requires the untouched US
Redump disc 5836 (T-1208H V1.001).

## Build and verify

Check the task ledger, confirm `main` is up to date with `origin/main`,
and use the personal commit identity documented in local guidance. Verify
the untouched source hashes against the [disc record](../references/saturn_us/README.md).

Use the [release build and patch commands](README.md#rebuild-the-patch-from-this-repository)
to rebuild the BIN/CUE from source, create the xdelta and zip, and apply
the packaged patch to a clean source image. The patched Track 1 must
match SHA-256 `f26edccbe3b14e628f2155061c13e22810cc1757611d8a9600b7ce30dd92688e`.

The xdelta record is [night_warriors_deluxe_v0.3.0.json](night_warriors_deluxe_v0.3.0.json).
Build the package a second time and compare the two zips. The xdelta ZIP
is 70,894 bytes with SHA-256
`673a0310eccbf0eafce88d9fbf6704fdca7c0b20d5356592a036777c4cfd749c`.

## Tag and publish

Commit the release records and notes before creating an annotated
`v0.3.0` tag. Push the tag and its commit. Use the personal GitHub
account `princeendo` to create the release and upload
`build/release/v0.3.0/night_warriors_deluxe_0.3.0_xdelta.zip`.
Use [notes_v0.3.0.md](notes_v0.3.0.md) as the release description.
Check the published release's tag, author, and asset size and SHA-256
through the GitHub API. Store the complete BIN/CUE and its ZIP in the
private archive.

## Reddit

Use [reddit_post_v0.3.0.md](reddit_post_v0.3.0.md) and attach the
four [screenshots](reddit_images_v0.3.0.md) in carousel order.
