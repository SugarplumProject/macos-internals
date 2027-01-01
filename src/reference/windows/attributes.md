# Creation and attributes

## CreateWindow

{{routine CreateWindow}}

> **Our server:** recorded. The window, its id and its owner are real; 0x30007, 1 and the color space are constants. Flags 0x94 give the window alpha, any other value does not. The state page is zeroed and writable by the client. [#114](https://github.com/SugarplumProject/sugarplum/issues/114).

## TerminateWindow

{{routine TerminateWindow}}

> **Our server:** answered. Releases a window of the sender's, with its state page, backing and structural regions, and tells the process's presenter that it is gone.

## GetWindowOwner

{{routine GetWindowOwner}}

> **Our server:** recorded. The owner is real, and 0 for the menu bar; the other two words are constants. Left to do: keep a sharing state per window, derive the access bits from it, and refuse a caller without access. [#117](https://github.com/SugarplumProject/sugarplum/issues/117).

## GetWindowRightHolder

{{routine GetWindowRightHolder}}

> **Our server:** answered. The owner has every right, and the front app those of the menu bar. No right can be given to another connection yet.

## GetWindowShmemReference

{{routine GetWindowShmemReference}}

> **Our server:** provisional. One page of zeros for each client, whichever window it asks about. Our server never writes to a window's page, so they all hold the same.

## GetWindowDepth

{{routine GetWindowDepth}}

> **Our server:** recorded. The constant 4. [#115](https://github.com/SugarplumProject/sugarplum/issues/115).

## SetWindowResolution

{{routine SetWindowResolution}}

> **Our server:** answered.

## GetWindowResolution

{{routine GetWindowResolution}}

> **Our server:** answered.

## SetWindowHasAlpha

{{routine SetWindowHasAlpha}}

> **Our server:** answered.

## GetWindowHasAlpha

{{routine GetWindowHasAlpha}}

> **Our server:** answered. A window that does not exist gets status 0 and the answer 0.

## SetWindowListAlpha

{{routine SetWindowListAlpha}}

> **Apps:** TextEdit sends it. [run]

> **Our server:** answered. The fade has the curve of a menu that closes [inferred]. A number that is not one is refused. The opacity stays when the window is ordered out and in again.

## GetWindowAlpha

{{routine GetWindowAlpha}}

> **Our server:** answered. 0 for a window that does not exist. While a window fades it is the opacity of that moment.

## SetWindowIsOneShot

{{routine SetWindowIsOneShot}}

> **Our server:** stored. No effect.

## SetWindowColorProfile

{{routine SetWindowColorProfile}}

> **Our server:** stored. Returned by [GetWindowColorProfile](#getwindowcolorprofile); colors are not converted.

## GetWindowColorProfile

{{routine GetWindowColorProfile}}

> **Our server:** stored. The id that was set, or 0xdf7d28d9.

## SetWindowProperty

{{routine SetWindowProperty}}

> **Our server:** stored. The title, `FadeOnOrderOut` and `FadeDuration` also take effect. At most 256 properties per window, 2048 per connection and 4096 bytes each, which bounds the title too. A key that is not UTF-8 sets nothing and gets 0, as on Big Sur.

## GetWindowProperty

{{routine GetWindowProperty}}

> **Our server:** answered. Every app gets the title of every window, because there is no right to record the screen.

## DeleteWindowProperty

{{routine DeleteWindowProperty}}

> **Our server:** stored. Deleting the title or a fade key restores its default.

## SetWindowListTags

{{routine SetWindowListTags}}

> **Our server:** answered. Changes the windows that the sender may change and skips the rest; status 1000 if the list names windows and it may change none.

## GetWindowTags

{{routine GetWindowTags}}

> **Our server:** answered.

## PackagesSetWindowConstraints

{{routine PackagesSetWindowConstraints}}

> **Our server:** stored. Only [PackagesGetWindowConstraints](#packagesgetwindowconstraints) uses it.

## PackagesGetWindowConstraints

{{routine PackagesGetWindowConstraints}}

> **Our server:** answered.

## PackagesEnableWindowOcclusionNotifications

{{routine PackagesEnableWindowOcclusionNotifications}}

> **Our server:** stored. Replies 0; no notification is sent yet.

## WindowIDArrayIsDefaultScreenCapturable

{{routine WindowIDArrayIsDefaultScreenCapturable}}

> **Our server:** provisional. Always no.

## WindowSetTrustedForObscuring

{{routine WindowSetTrustedForObscuring}}

> **Apps:** Dock said it of one of its windows each time it started. [mac]

> **Our server:** stored. No effect.
