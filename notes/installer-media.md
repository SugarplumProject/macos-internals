# The installer of Big Sur

## Where the system is in InstallAssistant.pkg, and how to read it without a Mac

2026-12-29 · 20G1443 · [run] · SugarplumProject/sugarplum#217

`InstallAssistant.pkg` and `SharedSupport.dmg` in "Install macOS Big Sur.app" are the same file, byte for byte. It is a xar archive at its start and a disk image at its end: the `koly` trailer of a UDIF image is the last thing in it, and its `DataForkOffset` leads to the image. The image is a whole disk with a GPT and one HFS+ volume, and all its chunks are raw or zero, so nothing has to be decompressed to read a file in the middle.

On the volume are three zip archives. The system is in the largest, the over-the-air update, in a folder named after its asset. Don't take the first zip: one is `UpdateBrain`. The files of the system are in `payloadv2/payload.NNN`, each of which is a `pbzx` stream (xz chunks) of an Apple Archive (magic `YAA1` or `AA01`). In the zip these are stored, not deflated, but for `payload.005`. The first four have one large file each.

All of this can be read in place, with neither mounting nor root nor a temporary copy. The sizes and hashes of the results equal those that `ipsw` extracts.

## Nothing inside the update says whether a file is right

2026-12-29 · 20G1443 · [run] · SugarplumProject/sugarplum#217

The Apple Archives of this update have no digests of their files, and the xz chunks have no checksums (check type "none"). So a damaged download can unpack without an error. Whoever extracts from it has to compare with known hashes. [inferred] Apple relies on the signature of the package and on the sealed system volume instead.

## A stick made by createinstallmedia has two partition maps

2026-12-29 · 20G1443 · [run] · SugarplumProject/sugarplum#217

An image that was made with createinstallmedia and `hdiutil` has two Apple partition maps on top of each other, one for blocks of 512 bytes and one for 2048, because it is a hybrid that also starts as a CD. Both lead to the same HFS+ volume. A reader that takes the block size of the first map for both finds nothing at the places of the other.

Linux shows the whole stick as `udf` and its second partition as `hfsplus`. Mounted read-only, that has the app with `SharedSupport.dmg` in it.
