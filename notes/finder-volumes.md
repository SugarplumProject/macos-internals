# Finder and volumes

## Finder needs the root of a volume by its ID

2026-12-27 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#131

DesktopServices keeps a folder as a file reference URL, which holds an ID and no path. For a folder on another volume it first makes one for the root of that volume and reads its properties [run]. CoreFoundation makes such URLs only if the volume says that its object IDs are persistent (`VOL_CAP_FMT_PERSISTENTOBJECTIDS`) [inferred]. The kernel turns the ID back into a path with `fsgetpath`, where ID 2 is the root of every volume.

Darling answers that for the volumes in `getfsstat` only. The Linux disk at `/Volumes/SystemRoot` is not one of them, so `fsgetpath` gave `ENOTSUP` for its root and worked for everything below it [run]. The desktop folder is a link to that disk. Finder then had no node for it, and Go to Folder showed its spinner forever for any path, without an error [run]. With an answer for the root, Go to Folder works [run].

## `/var` is a link

2026-12-27 · [run] · SugarplumProject/sugarplum#131

As on macOS, `/var` in a new Darling prefix is a link to `private/var`. A script that compares a path below `/var` with its resolved form has to start from `/private/var`.
