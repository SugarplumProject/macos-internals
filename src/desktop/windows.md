# Windows

How apps make windows, and what the server keeps for each one. The messages are in the [reference](../reference/windows.md).

## Creating a window

- AppKit creates windows from a region, often at 1×1, then sets the real shape. [run]
- The macOS 11.3 SDK assigns public backing-store values 0 to retained, 1 to nonretained, and 2 to buffered. Big Sur `20G1443` SkyLight takes a 32-bit backing argument in `SLSNewWindow`, and its creation path also has distinct cases for 5 and 6. The public SDK leaves those cases unnamed. [binary] [macOS 11.3 SDK CGWindow.h](https://github.com/phracker/MacOSX-SDKs/blob/master/MacOSX11.3.sdk/System/Library/Frameworks/CoreGraphics.framework/Versions/A/Headers/CGWindow.h#L22-L27)
- The macOS 11.3 SDK declares `CGWindowLevel` as a signed 32-bit integer. `CGWindowLevelKey` is a separate enum whose members resolve to levels through `CGWindowLevelForKey`. [macOS 11.3 SDK CGWindowLevel.h](https://github.com/phracker/MacOSX-SDKs/blob/master/MacOSX11.3.sdk/System/Library/Frameworks/CoreGraphics.framework/Versions/A/Headers/CGWindowLevel.h#L18-L48)
- In Big Sur `20G1443`, CoreGraphics re-exports this lookup from SkyLight as `SLWindowLevelForKey`. Its table agrees with the SDK's named numeric levels. The Dock key 7 maps to level 20, and Floating and Torn-Off Menu both map to 3. [binary]
- Backing contexts are 8-bit premultiplied ARGB, little-endian (`CGBitmapInfo` `0x2002`). [run]
- A window's layer tree arrives as `SLSSetWindowLayerContext(cid, wid, CAContext *)`, an Objective-C object. `renderInContext:` on its layer draws it in software, but leaves [holes in menus](layers.md#menus-drawn-in-software). [run]
- `SLWindowServerCFMachPort` must return a port with a send right. [run]

## Transforms, alpha and snapping

- A window keeps one transform per *placement*, a number the client picks, and the server combines them. [binary] TextEdit used placement `0x8000000` for its opening animation and `0x8000001` for a slide. [mac]
- The transform on the wire is the inverse one, in the window's own points: it maps a point of the picture to a point of the window. The opening animation starts at scale 1000 with a translation that keeps the window's centre in place, so the picture starts at a thousandth of its size. [mac]
- Setting an alpha carries a duration. Zero ends a running fade and applies the alpha at once; anything else fades from the current alpha. [binary]
- An obscured cursor (while typing) comes back when the pointer reaches a different position, not on any event. [binary]
- When a live resize starts, AppKit asks the server for the rectangles to snap to. The server offers windows from level 0 up to the asking window's own level, leaving out windows of the same movement group and nearly transparent ones, whole if nothing covers them and in part otherwise, then the Dock. [binary] The one recorded answer was Calculator's frame and the Dock's. [mac]
- A window has one movement parent, and the nesting stops at five levels. The movement group a window reports is its direct children. [binary]
- Ordering groups are one flat list, front to back, stored with every member. Adding a window puts it directly in place in that list; ordering relative to a member that is in no group starts a new one. [binary]
