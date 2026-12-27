# Finder

What Finder needs from the system, and how its windows look. Its program file is [protected](shared-cache.md#binary-formats).

- The sidebar inserts an iCloud virtual node (`x-apple-finder:icloud`) into both Devices and Places, and resolves its icon on a background queue. [run]
- That icon's binding is a symlink to `/System/Volumes/Data`. If that path is a link back to `/`, LaunchServices' `LinkBinding` resolves to itself and asserts, so no folder ever opens. It must be a real directory. [run]
- Opening a folder calls `-[_NSProgressSubscriber startForFileURL:]`, which waits synchronously for a reply from `com.apple.ProgressReporting`. A service that is registered but never answers hangs Finder. [run]
- AppKit's search field needs `magnifyingglass` and `xmark.circle.fill` from CoreGlyphs and `magnifyingglass.and.chevron.down` from CoreGlyphsPrivate, and throws on nil. [run]
- DesktopServices crashed in `TNode::VolumeIs` when browsing a volume backed by Linux. [run]
- PackageKit, which Finder loads, imports `freadlink` (syscall 551), for descriptors opened with `O_SYMLINK`. [binary]
- A Finder window's look follows the scroll bar style (`AppleShowScrollBars`). With classic scroll bars there is a line under the toolbar in icon view and the sidebar is about 143 points wide; with overlay ones (`WhenScrolling`) the line is gone and the sidebar is 134 points. [mac]
- Share and Tag in the toolbar are enabled once a file is selected, and grey without a selection. [mac]
- On Apple's SkyLight under Darling the line is there and the sidebar is about 149 points wide, 6 more than on Big Sur with classic scroll bars, and the view switcher is collapsed to one button where Big Sur's is expanded in a window of the same size (920x436). Why is not known ([#147](https://github.com/SugarplumProject/sugarplum/issues/147)). [run]
