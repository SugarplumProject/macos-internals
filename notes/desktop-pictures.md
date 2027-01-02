# Desktop pictures

## The default picture is a link, and there is a JPEG of it

2027-01-02 · 20G1443 · [binary] · SugarplumProject/sugarplum#149

`/System/Library/CoreServices/DefaultDesktop.heic`, the path in Dock, is a link to `/System/Library/Desktop Pictures/Big Sur Graphic.heic`: 6016 by 6016 pixels in Display P3, with two pictures, the light and the dark one, each in tiles of 1024 by 1024. `DefaultBackground.jpg` in the resources of `SystemDesktopAppearance.framework` is the light one as a JPEG of the same size, and `/System/Library/CoreServices/DefaultBackground.jpg` is a link to that. Both links start at the root.

Scaled to 64 by 64 pixels, the two differ by 0.6 of 255 on average and by 9 at most.

## HEIC pictures are decoded in another process

2027-01-02 · 20G1443 · [binary] [run] · SugarplumProject/sugarplum#149, SugarplumProject/sugarplum#305

ImageIO has MediaToolbox decode a HEIC picture tile by tile, which uses a VideoToolbox decompression session. Big Sur has one HEVC decoder that needs no graphics driver, `/System/Library/Video/Plug-Ins/VCPHEVC.bundle`. [binary] It loads on Darling. [run]

VideoToolbox runs it in the XPC service `com.apple.coremedia.videodecoder`, which is in its own framework, unless the decoder's info says `VTAllowSandboxedDecode` false. The preference `vtdecoder_use_xpc_server` of `com.apple.coremedia` looks like the switch for that and is not: it only chooses between two clients of the same service. [binary] Where the service cannot be reached, creating a session fails with -12911, and with -12903 if the preference is off. [run]

`VTRestrictVideoDecoders(flags, codecs, count)` makes the process decode by itself. Bit 0 does that, the next three avoid hardware and `IOSurface`s [inferred], and the call is refused unless all four are set. It is also refused after the first decoder was registered. Without codecs it restricts none. [binary] The session is then created on Darling. [run]

The tiles then fail with -16991, which MediaToolbox returns where it makes `IOSurface`s for them. Darling makes none, which is probably why. [inferred]

An app gets no error from any of this. `CGImageSourceCreateImageAtIndex` returns a picture, and all of it is black. [run]

## SQLite writes with guarded calls

2027-01-02 · 20G1443 · [run] · SugarplumProject/sugarplum#149

Apple's SQLite opens its files with `guarded_open_np` and writes with `guarded_pwrite_np` (system call 486). Darling has the first and not the second, so every write failed with "disk I/O error", and Dock's database of pictures, `~/Library/Application Support/Dock/desktoppicture.db`, stayed at 0 bytes.
