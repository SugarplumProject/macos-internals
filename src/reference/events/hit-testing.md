# Finding the window at a point

## How the server searches

`FindWindow` and `WindowRoutingRecordsForScreenLocation` share one search, `_WSFindWindow`:

- It walks a list of windows from front to back and answers the first one that the point hits. The caller can start the walk at a window, or below it. [binary]
- A start window that does not exist or is not ordered in counts as no start window: the walk starts at the front. One that is ordered in but not in the list finds nothing. [binary]
- The walk skips one window that the session holds. Which one is not known. [binary]
- The menu bar is in the list as window 3. It belongs to the server, but it is answered with the connection of the front app as its owner: `_WSWindowResolveActivationDependentOwnership` asks `_CGXForegroundAppConnection`. [binary] The app gets the bar's events by the same rule ([Menu bar](../../desktop/menu-bar.md#the-apps-side)). [mac]
- `GetWindowRightHolder` follows the same rule. [binary] `GetWindowOwner` does not. For window 3 it answers connection 0, the server's own, whichever app is in front [mac], because it looks up the connection the window really belongs to (`_WSGetSharedWindow`). [binary]
- An app that opens a menu does not ask for the window: the press already names window 3. [mac]

In our server the walk is the same one that decides where input goes. It has the bar between the windows above the Dock's level and the rest.

## FindWindow

{{routine FindWindow}}

> **Our server:** answered, from the lookup that input uses. The two bytes at 48 and 52 are not acted on.

## WindowRoutingRecordsForScreenLocation

{{routine WindowRoutingRecordsForScreenLocation}}

> **Our server:** answered, with the one record of the owner: no region here is drawn by another process.

## SetMouseFocusWindow

{{routine SetMouseFocusWindow}}

> **Apps:** Calculator sends it for a menu it has just opened. [mac]

> **Our server:** provisional. Not acted on.
