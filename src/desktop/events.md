# Events in the app

How AppKit and HIToolbox take events from SkyLight, and which fields they read. The [reference](../reference/formats/events.md) has the format in which events arrive.

## Reading events

- HIToolbox asks for a Mach port with `SLSGetEventPort`, wraps it in a `CFMachPort`, and on each wake calls `SLEventCreateNextEvent` until it returns NULL. A header-only Mach message is enough to wake it. [binary] [run]
- An event is a CF type. [binary]
- HIToolbox and AppKit read events only through `SLEvent*` accessors. AppKit takes the window number from field 51. [binary]
- Big Sur `SLEventGetFlags` zero-extends the event's 32-bit flags field, and `SLEventSetFlags` writes the low 32 bits. The public CoreGraphics `CGEventFlags` type is 64 bits. The left/right modifier masks are named in IOKit's `IOLLEvent.h`. [binary] [Big Sur IOKit header](https://github.com/phracker/MacOSX-SDKs/blob/master/MacOSX11.3.sdk/System/Library/Frameworks/IOKit.framework/Versions/A/Headers/hidsystem/IOLLEvent.h#L230-L238)
- On Big Sur the app composes dead keys itself rather than taking the text from the event's string; see [Event fields on delivery](#event-fields-on-delivery). [mac] Under Darling it does so too, with the layout from its [preferences](preferences.md).

- A control's mouse-down runs a nested event loop inside `nextEventMatchingMask:`, so drag and release must arrive through the same run loop. [run]
- `SLSGetCurrentCursorLocation` writes a pair of doubles through its second argument and returns zero. `SLSCurrentInputPointerPosition` returns the same pair by value. Both read the same shared cursor location and fall back to the default point when it is unavailable. [binary]
- `SLEventSourceButtonState` takes a source and a button index, checks the shared state for indexes 0 through 31, and returns a Boolean. [binary]
- `SLSInputModifierKeyState`'s key argument uses IOKit's `NX_MODIFIERKEY_*` indexes (`ev_keymap.h`: 0 alpha lock, 1 shift, 2 control, 3 alternate, 4 command, 5 numeric pad, 6 help, 7 secondary fn, 8 num lock). Only 4 is confirmed by a run on Big Sur; the rest are read from the header. [inferred]
- Under Darling a `mach_absolute_time` sample converted to nanoseconds fell between Linux `CLOCK_MONOTONIC` samples taken just before and after it. Linux `CLOCK_MONOTONIC_RAW` was about 558 ms ahead. So a server that runs outside Darling can take the times of its events from `CLOCK_MONOTONIC`, and they compare with those that the app makes. [run]

## Event fields on delivery

From a trace of TextEdit on a Mac, while a [test program](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/scenario.sh) posted events with `CGEventPost` at the HID tap (December 20, 2026). A posted event carries only what its poster put in it. So these notes show what WindowServer adds on delivery and what AppKit reads, not what a hardware event holds. [mac] unless tagged otherwise.

- The session tap sees no window fields. WindowServer adds them on delivery: 39 and 40, the receiving app's process serial number and pid; 52, the receiving app's own connection, on key events too; 55, the `NSEvent` type; 58, the timestamp; 59, the flags. The tap saw an extra `0x20000000` flag bit on every posted event, and the app saw neither that bit nor it in 59. Fields 50 (248) and 53 (3) never changed. 41, 43 and 44 stay the poster's pid, uid and gid.
- Moves, presses, releases and drags carry the window under the pointer in 51, 91 and 92. Scroll and entered events carry only 51. Key and flags-changed events carry none of the three.
- AppKit gives each key event its window itself. For every key down, key up and flags-changed event it sets field 51 to its key window and calls `SLEventSetWindowLocation`, so WindowServer does not pick the key window.
- Fields AppKit read (integer getter unless noted):

  | Events | Fields read |
  | --- | --- |
  | Mouse | 0, 1, 2, 4, 5, 7 |
  | Keys | 8, 9, 10, 41, 76, 77 (key up), 78 (key down), 80 |
  | Scroll | 11 to 13, 88, 93 to 95 (as doubles), 96, 97, 99, 100, 123, 137 |
  | Entered | 61, 62 |
  | AppKit-defined | 83, 149, 150 |
  | Type 20 | 65, 69, 107, 146 |
  | Nearly every event | 51, 87, 110, 166, 169 |

  None was above 169. 87, 110 and 166 were always 0. 169 held the timestamp on events WindowServer made itself (entered, AppKit-defined, type 20) and was 0 on posted ones.
- Pressure: integer field 2 read 255 on a press or drag and 0 on a release or move.
- Key characters: AppKit called `SLEventKeyboardGetUnicodeString` only with a zero length and no buffer, so only to ask for the length. On a key down it read field 78, the character with only Shift applied: `a` gave 97 with Control, Option or Command held and 65 with Shift. On a key up it read 77, the character with all modifiers applied: Control-A 1, Option-A 229 (`å`), Option-E 180 (`´`). Field 76 was always 252, and 80 was 10 on every key down. What the fields mean and how WindowServer fills them is in [Key characters](../appendix/evidence.md#key-characters).
- Dead keys: Option-E then E typed `é` in TextEdit. Yet the poster's `CGEventCreateKeyboardEvent` gave the Option-E key down a one-unit string and the E key down an empty one, so the app composed the `é` itself. [mac]
- Where keys are translated: in the app. DTrace on TextEdit's `UCKeyTranslate` ([`key-translate.d`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/key-translate.d), December 21, 2026) shows HIToolbox's `KeyEventPostedObserver` calling `TSMProcessRawKeyCode` → `TSMTranslateKeyEvent` → `UCKeyTranslate` with the app's current input source as each key event is posted to the app's queue, with the app's own dead-key state: Option-E returned no character and dead state 1, the following E was translated with dead state 1 inside `ProcessDeadKeyInlineSession`. With the German layout selected, key 16 came back as `z`. `-[NSEvent charactersIgnoringModifiers]` and menu key-equivalent matching (`KeyEventMatchesUniCharAndModifiers`, dozens of calls per key) translate again with the no-dead-keys option. So the typed text does not depend on the event's string or on any dead-key state in SkyLight. [mac]
- Scroll: a line scroll of 3 carried 11 = 3, 93 = 3.0 and 88 (continuous) = 0. A pixel scroll of 60 carried 96 = 60, 11 = 6, 93 = 6.0 and 88 = 1. AppKit read 96 only on the continuous events. Phase (99), momentum (123) and scroll count (100) were 0, because the poster sets none of them.
- Tracking regions: when the pointer was already inside a region the app had just added with `SLSAddTrackingRegion`, WindowServer sent a mouse-entered event (type 8) 22 to 33 ms later. It was for window 51, with the region ID that call returned in field 61, 62 = 0 and the timestamp in 169. TextEdit adds its text view's region again after every Return, so each typed line produced one entered event ([#91](https://github.com/SugarplumProject/sugarplum/issues/91)).
- AppKit-defined events (type 13) carry their subtype in field 83. A moved window gave subtype 4, at the window's new origin, with its new width and height as `float` bits in 149 and 150. Subtypes 22 and 23 came at (0, 0) with field 51 and no 52.
- The timestamp and field 58 are `mach_absolute_time` nanoseconds. The app read each event 0.15 to 1.7 ms after its timestamp.
- What posted events lacked: an event number (field 0), deltas (4 and 5), and a system-defined event before each press and release, which the host-driven clicks in [Menu bar tracking on real macOS](menu-tracking.md#on-a-mac-step-by-step) did have. Their flags were exactly what the poster set, with no left/right device bits, and their keyboard type was 46, from the default event source. Posted drags 30 ms apart were all delivered and none was merged.
