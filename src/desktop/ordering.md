# Order and levels

Every window has a **level**, a number, and a place among the windows of its level. AppKit changes both mostly with **transactions**: lists of changes that the server applies as one step. The messages are in [Level and ordering](../reference/windows/ordering.md).

## Transactions

AppKit sets levels and orders windows through transactions, not through `SLSSetWindowLevel` and `SLSOrderWindow`. A menu window gets level 101 with `SLSTransactionSetWindowLevel` (and `SLSSetWindowLevelsForActivation(cid, wid, 101, 101)`) and is ordered out by `SLSTransactionOrderWindow` from `_NSCGSWindowOrderingStateApplyOperations` in the pre-commit actions. [mac] The functions only add an operation to the transaction, which is sent when it is committed: [binary]

- `SLSTransactionCreate(uint32 cid)` returns a CF object (`CFRuntimeCreateInstance`, 0x30 bytes), which callers release.
- `void SLSTransactionSetWindowLevel(txn, uint32 wid, int32 level)` (opcode 6) and `void SLSTransactionOrderWindow(txn, uint32 wid, int32 mode, uint32 relative)` (opcode 1; only the low byte of `mode` is stored, so -1 below, 0 out, 1 above). Both return void.
- `int SLSTransactionCommit(txn, bool synchronous)` appends 0xff, sends the buffer and returns a status.
- `SLSTransactionOrderWindowGroup(txn, wid, mode, relative)` (opcode 2, same shape as the window order) and `SLSTransactionResetWindow(txn, wid)` (opcode 0x16) return void. What the reset does is not known. AppKit sends it when it closes a window.
- `int SLSSetWindowLevelsForActivation(int cid, uint32 wid, int32 active, int32 inactive)` sets the window properties `kCGSActiveWindowLevel` and `kCGSInactiveWindowLevel` to those values and a window flag (tag 0x1c) that says they differ. With equal levels it clears both and the flag, which is what AppKit does for menus (`101, 101`).

What apps do at launch, on a Mac without a GPU (December 20, 2026): [mac]

- Calculator, TextEdit and Finder's first browser window reach the screen through `SLSOrderFrontConditionally(cid, wid, 0)`; AppKit made no `SLSOrderWindow` or `SLSOrderWindowList` call and Calculator and TextEdit made no transaction. Under Darling the same calls appear for Calculator and TextEdit [run], so ordering is all that shows those windows. [inferred]
- Finder made three transactions, each committed with `synchronous` 0: one setting its desktop window's level to `kCGDesktopIconWindowLevel` (`INT32_MIN + 45`); one with two `SLSTransactionAddWindowToSpaceAndRemoveFromSpaces` and `SLSTransactionOrderWindowGroup(desktop window, -1, 0)`; and one `SLSTransactionOrderWindowGroup(browser window, -1, other browser window)`. The commit returned the same value that unrelated void functions left in `eax`, so an asynchronous commit's result is not a status. [inferred]
- Dock does not use AppKit for its windows. It orders them with `SLSOrderWindow(…, 1, 0)` and `SLSOrderSurface(…, 1, 0)`, and once with `SLSOrderWindowListWithOperation` (one window, place 1) from a background thread. Its desktop picture window is on a second connection at `INT32_MIN + 24`, one below `kCGDesktopWindowLevel`.

## How the order works

From tests on a Mac, December 21, 2026: a program that orders windows of its own and reads the stack from the window list, and TextEdit and Finder with DTrace on WindowServer ([`ws-ordering.d`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/ws-ordering.d)) and on TextEdit ([`client-transactions.d`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/client-transactions.d)).

- **Only `kCGWindowListOptionOnScreenOnly` lists windows front to back.** `kCGWindowListOptionAll` keeps its own order, which did not change when a window was raised. [mac]
- **A window is not shown until it is ordered in.** A raw window that was drawn and flushed but never ordered stayed off screen and not ordered in; `SLSOrderWindow(…, 1, 0)` then showed it. [mac]
- **A transaction is applied at its commit, as one step.** WindowServer runs every operation of a transaction (`PKGTransactionOrderWindow`, `PKGTransactionSetWindowLevel`) inside the commit message (`_XTransactionCommitAsync` or `_XTransactionCommitSync`); with 400 ms between the operations, nothing changed on screen until the commit. A level set and an order in one transaction land together. [mac]
- **The transaction is a CF object** of type `SLSTransaction` (its type id is `SLSTransactionGetTypeID()`), retain count 1. The commit returned the same meaningless value for asynchronous and synchronous commits. Every commit by TextEdit and Finder was asynchronous; no code outside SkyLight was seen reading a transaction (the one `CFGetTypeID` on a former transaction address came from Core Animation after the transaction was released, most likely a reused address). [mac]
- **Order modes.** `SLSOrderWindow` mode 1 and 2 with relative window 0 raise the window to the top of its level; 1 with a relative window places it directly above that window; 2 ignores the relative window and raises to the top; 0 orders it out. Modes 3 and -2 are refused with 1001 (`kCGErrorIllegalArgument`) and change nothing. `SLSOrderWindowList` applies its entries in order in one call and rewrites op 2 to 1 in the caller's array. [mac]
- **The stack is always sorted by level.** Tested on December 23, 2026 with [`window-levels.py`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/window-levels.py), which opens windows of its own at several levels. [mac]
  - A window whose level changes goes to the top of its new level, whether the level went up or down. Setting the level it already has moves nothing. `SLSSetWindowLevel` and `SLSTransactionSetWindowLevel` do the same.
  - An order against a window of another level stays inside the window's own level. Against a window of a higher level it goes to the top of its own level, against one of a lower level to the bottom, for modes 1 and -1 alike.
  - A level change of a window in an ordering group looks at the group's windows that are at the new level. If the window is the topmost of them in group order, only it moves. Otherwise all of them go to the top of the level in group order, so a window attached above another stays above it. Windows of the group at other levels stay where they are.
  - A group order puts each attached window directly above or below its parent and then keeps it inside its own level. A level 3 window attached above a level 0 parent therefore lands at the bottom of level 3, even if it was at the top.
  - A group order without a relative window places a group that spans levels by its extremes: to the front puts the parent as if at the top of the group's lowest level, and to the back as if at the bottom of its highest. A level 0 parent with a level 3 child goes to the top of level 0 in both cases, and with a level -1 child to the bottom of level 0. The samples fit this, but the rule itself is [inferred]. Our server places the parent within its own level instead ([#133](https://github.com/SugarplumProject/sugarplum/issues/133)).
- **AppKit orders by group.** TextEdit's and Finder's transactions use `SLSTransactionOrderWindowGroup(txn, wid, mode, relative)` far more than `SLSTransactionOrderWindow` (TextEdit: 20 against 2 in one scenario). The group is the window plus the windows attached to it with `SLSAddWindowToWindowOrderingGroup(cid, parent, child, 1)` (a save sheet is attached to its document, and the sheet's second window to the sheet); AppKit also calls `SLSRemoveFromOrderingGroup` and `SLSCopyWindowGroup`. [mac] What AppKit did per action: [mac]

| Action | Calls |
| --- | --- |
| New document window (Cmd+N) | `SLSOrderFrontConditionally(new, event time)` while fading alpha in, no transaction. Finder: first a group order out of the new window, then the same call |
| Click on a background window of the active app | `SLSDoDeferredOrdering(cid, wid, 0, 0, event time)`; WindowServer raises the window itself (`CGXOrderWindowList`) |
| Close (Cmd+W) | One transaction: the next window's group above the closing one, the closing group out, `SLSTransactionResetWindow`; a second transaction orders it out with `SLSTransactionOrderWindow(…, 0)`; then `SLSReleaseWindow` |
| Minimize (Cmd+M) | A transaction with the group ordered out, 0.15 to 0.4 s after Dock has ordered the window out itself, see [Minimizing](#minimizing) |
| Restore from the Dock | `SLSOrderFrontConditionally(wid, 0)` twice |
| Save sheet | Transactions set both sheet windows' levels and order the sheet's group above the document, then each sheet window above its parent |
| Open panel, Fonts panel | Created, then ordered with a group order (the Fonts panel with level 3 set in the same transaction); closed with group order outs and `SLSReleaseWindow` |
| Finder desktop window at launch | A transaction sets `kCGDesktopIconWindowLevel` and orders its group below all (-1, 0); after activation `SLSOrderFrontConditionally(desktop window, event time)` |

- **`SLSOrderFrontConditionally` is conditional on the front process.** WindowServer's `_CGXOrderFrontConditionally` gets the caller's process, the window and the timestamp and returns whether it ordered. While the calling app was front, the window was raised for every timestamp tried (0, 1 ns, a stale one, now, 10 s ahead). While another app was front, 0 was always refused; a current or future timestamp was refused with TextEdit (and its document window) in front and accepted with Finder (desktop only) in front. The exact rule for that last case is open. [mac]

> **Our server:** keeps ordering groups for each connection. A window has one parent, and a cycle is refused. A group order out takes along everything attached under the window. Any other group order places the window as a single order would, then each attached window that is ordered in directly above or below its parent. One that is ordered out stays out, so a hidden sheet does not come back with its document. What an `ordering` other than 1 and -1 means is not known. [inferred]

`SLSCopyWindowGroup(cid, wid, group, &ids, &count)` (0x7fff24b69161) sends WindowServer a message, copies the window IDs of the reply into a `malloc`'d `uint32_t[]` that the caller frees (not a CFArray) and sets `*count` to the reply's byte size divided by 4. It zeroes both outputs first, returns 1001 for a NULL pointer or a `group` that is not `"movementGroup"` or `"orderingGroup"`, 1002 for an invalid connection, and leaves `*ids` NULL for an empty reply. [binary] `SLSReorderWindows(cid)` (0x7fff24b1fd0c) only sends an empty message (id 0x72c4) and returns its status. What it means is not known. [binary]

## Minimizing

The app asks Dock (`CoreDockMinimizeItems`), and Dock does the rest to the app's window. It may, as the [universal owner](../reference/connections/state.md#setuniversalowner). TextEdit's window, minimized and restored twice: [mac]

1. Dock asks for the window's owner, state page, property `DockProxyPSNLoHack`, place on the screen, tags and opacity, and for a picture of it.
2. It sets a tag on the window, makes a Space, and sends about 50 [warps](../reference/windows/geometry.md#setwindowwarp), which draw the window smaller and bent.
3. It clears the tag, orders the window out, removes the Space and takes the warp away.

To restore, it asks for most of the same, sets the first warp, orders the window in, and sends the other warps and the one that takes them away.

A click on the app's tile, and not on the minimized window, is different: Dock makes the app the front one and sends it the Apple event `aevt/rapp` (reopen). [binary] The app then brings its window back. Sending an Apple event needs `appleeventsd`, which tells the sender the port of the app. Without it the click only makes the app active. [run]

Dock divides by the size of the window's place on the screen. Without an answer it has an empty rectangle and stops there. [binary]

## Seen under Darling

[run]

- On the second Cmd+T AppKit orders TextEdit's Fonts panel out again with a transaction, as it ordered it in (December 24, 2026).
- Minimizing works with Dock running, by Cmd+M and by the yellow button, and a click on the window's place in the Dock restores it (January 1, 2027). That place stays empty, because our server does not give Dock the picture. Dock goes on without it. Without Dock AppKit logs `CoreDockMinimizeItems failed (-4959)`.
- The save and open panels normally run in another process and are hosted through ViewBridge, which Darling stubs. They work inside the app instead: see [Save and open panels](save-and-open-panels.md). TextEdit's Make Plain Text asks for confirmation only if the text has formatting to lose, such as bold. It goes through [file coordination](save-and-open-panels.md#saving) first.
