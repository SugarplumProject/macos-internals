# Starting an app

What an AppKit app does before its first window, and what it needs from the rest of the system. The guide tells one failure here as a story: [The window that never came back](../guide/the-window-that-never-came-back.md).

## Registration

`NSApplicationMain` → `+[NSApplication sharedApplication]` → HIToolbox menu bar setup → `GetCurrentProcess` → HIServices `_RegisterApplication`. It happens before any window exists, and aborts the process if either check fails: [run] [binary]

- `SystemVersion.plist` must report a major version from 10 to 15. Darling reports 26.4, and puts that file back at each boot.
- `launchservicesd` must hand back an application ASN.

## Launch events

- The first Apple event that an app gets is its **launch event**, `aevt/oapp`. `applicationDidFinishLaunching:` did not run after `finishLaunching` for an app started from a shell. Sending the app its own `aevt/oapp` AppleEvent ran it. [run]
- On Big Sur the first `aevt/oapp` event is sent by the launching side: LaunchServices has a routine for it (`hintAppleEventsAndSendInitialAppleEvent`). [binary] An app we start directly gets none. On Apple's SkyLight, Calculator and TextEdit start without it: TextEdit opened its untitled document in the runs with and without the event. [run]
- For an open event, AppKit first restores the app's saved windows and opens an untitled document only from the completion of that step. [binary] With a `com.apple.TextEdit.savedState` left by an earlier run, TextEdit started, drew its menu bar and never made a document window; with the folder moved away it made one every time (5 of 5 runs, against 0 of 2). [run]
- Calculator builds its keypad in `applicationDidFinishLaunching:`, by loading the `BasicAndSci.calcview` plug-in with `NSBundle`. Without that it has no keys. [run]
- It first draws a 326×215 frame with only the display, then the 232×321 keypad. This can take many seconds, so its first drawing does not mean that it is ready. [run]

## Launch arguments

- `-NSWindowHostsLayersInWindowServer NO` keeps Core Animation layers rendering in the app, which a program that draws the layers inside the app needs. [inferred] With a render server Finder, TextEdit and Calculator are drawn correctly without it. [run]
- `-ApplePersistenceIgnoreState YES` stops saved windows from reopening. Without it, a relaunched Finder restored an old window order. [run]
- Finder has no Quit item unless started with `-QuitMenuItem YES`. [run]

## Services that fail quietly

- `NSBundle` plug-in loading returns Cocoa error 3584 with Darling's `libquarantine`. Big Sur's works. [run]
- AppKit asks `IOSurface` for maximum width, height and row bytes during startup (QuartzCore `init_max_renderable_iosurface`), and can block there. See [IOSurface](iosurface.md). [run]
- A lock cycle can hang startup: the main thread holds a URL's resource-cache lock and wants the LaunchServices database lock (Finder magnification, via `NSScreen`), while the Safari recommendation worker holds the database lock and wants the URL lock. [run]
- Answering two private URL keys without LaunchServices avoids it: `_NSURLApplicationNapIsDisabledKey` and `_NSURLApplicationHighResolutionModeIsMagnifiedKey`. See the [probe](https://github.com/SugarplumProject/compat/blob/main/src/app_startup_metadata_probe.c). [run]
