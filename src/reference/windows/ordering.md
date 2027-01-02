# Level and ordering

## SetWindowLevel

{{routine SetWindowLevel}}

> **Our server:** answered, and the window moves as on Big Sur.

## GetWindowLevel

{{routine GetWindowLevel}}

> **Our server:** answered, the menu bar included. [GetWindowOwner](attributes.md#getwindowowner), [GetWindowRightHolder](attributes.md#getwindowrightholder) and [GetWindowTransform](geometry.md#getwindowtransform) answer for window 3 too; the other routines here take it for a window that does not exist.

## WindowIsOrderedIn

{{routine WindowIsOrderedIn}}

> **Our server:** answered. A window that is fading out counts as not ordered in.

## OrderFrontConditionally

{{routine OrderFrontConditionally}}

> **Our server:** answered. Always brings the window to the front, whatever the time.

## OrderWindow

{{routine OrderWindow}}

> **Apps:** Calculator closes a menu with it. Before that it sets the window's properties `FadeOnOrderOut` and `FadeDuration`, and it orders the window out twice, about 240 ms apart. [mac]

> **Our server:** answered, by the same code as TransactionCommitAsync. Only the owner and the universal owner may order a window, a mode that does not exist gets 1001, and an ordered-out window fades if its properties ask for it. An order is never put in an open transaction.

## OrderWindowList

{{routine OrderWindowList}}

> **Apps:** while a menu is open and the pointer moves to another title of the menu bar, HIToolbox switches the menus with one list: the old one out, the new one in. [mac]

> **Our server:** answered, by the same code as [OrderWindow](#orderwindow), as one step.

## DoDeferredOrdering

{{routine DoDeferredOrdering}}

> **Our server:** answered. Completes the click that is pending on the window, if the sender owns it. The two flags, the time and the numbers are logged and not acted on.

## BlockWindowOrdering

{{routine BlockWindowOrdering}}

> **Our server:** provisional. Always 0: it has no such counter. A number other than 0 is logged at debug.

## TransactionCommitAsync

{{routine TransactionCommitAsync}}

> **Our server:** answered. Applies the operations below as one step. An operation on a window that the sender may not change or with a mode that does not exist is skipped. Any other opcode cannot be skipped, because its operands are not known: the list ends there, with one warning in the log for each opcode ([#299](https://github.com/SugarplumProject/sugarplum/issues/299)). A packed integer of more than 8 bytes ends the list too.

## TransactionCommitSync

{{routine TransactionCommitSync}}

> **Our server:** answered, by the same code as TransactionCommitAsync. The status is 0 also if an operation was skipped.

### The list of operations

- An operation is an opcode byte and its operands. 0xff ends the list, and so do the end of the data, an opcode of 0 or above 0x3d, and an operand that is cut short. What was read before that is applied. [binary]
- A packed integer is a tag byte and then as many bytes as its high nibble says, most significant first. The low bit of the tag is the sign: the value starts from all ones instead of 0. So `00` is 0, `01` is -1 and `10 47` is 0x47. [binary]
- A packed `f32` or `f64` is a packed integer if it is whole. Otherwise it is the tag 0x48 or 0x88 and then the number's own 4 or 8 bytes, least significant first. [binary] In the samples 283 is `20 01 1b`, and the largest `f32` is `48 ff ff 7f 7f`. [mac]
- A text is one byte for its encoding, a `u32` count of units and the units: 1 is UTF-16, whose unit is 2 bytes, 2 is UTF-8, and 0 is no text, without a count. Any other first byte, a count of 0 or a text that is cut short ends the list. [binary] Every sample is UTF-8. [mac]

| Opcode | Operation | Operands |
| --- | --- | --- |
| 0x01 | order a window | packed window id, mode in one signed byte, packed id of the window it is placed against |
| 0x02 | order a window with its group | the same |
| 0x06 | set a window's level | packed window id, packed level |
| 0x13 | set a window's system level, which takes the place of its level until it is cleared; only in `goal27-mig-dock`, for the app switcher | packed window id, packed level |
| 0x16 | reset a window | packed window id |
| 0x3a | make a window a status item, or change how it is one | see [Status items](#status-items) |
| 0x3c | the window is a status item no more; in no recording | packed window id |
| 0x3d | highlight a status item while its menu is open | packed window id, then x, y, width and height as packed `f64`s, in the window's coordinates: (-2, 0) and 4 points wider than the window when it opens, all 0 when it closes |

The opcodes are [binary]. Recorded lists also have others, which our server does not read: it stops at the first one. [mac] 0x3b, which registers a copy of an item for another display, is one of those that are not read.

### Status items

The operands of 0x3a (`SLSTransactionSystemStatusBarRegisterSortedWindow`), in order:

| Type | Meaning | Mark |
| --- | --- | --- |
| packed | window id | [mac] |
| packed | priority, an `i32`: 1000 for most items, `i32::MAX` - 10 for the clock and - 30 for Control Center | [mac] |
| text | UUID of the display, all F in every sample, or no text | [mac] |
| packed | flags: 0x2 the owner is not told when the item is shown or hidden, 0x40 an item with a preferred position counts as priority 1000. 0x51 or 0x11 in every sample; 0x1 and 0x10 are not understood | [binary] |
| packed | index, an `i32`: after how many of the items that have one it is inserted. Negative for none | [binary] |
| packed `f32` | preferred position: points from the right end of the bar, or the largest `f32` for none | [mac] |
| packed | appearance, 0 in every sample | [mac] |

What the server does with them is in [Status items](../../desktop/status-items.md).

> **Our server:** 0x3a and 0x3c are applied, and the app is told of its item's place by [events](../formats/events.md#status-item-events). The display of an item is not looked at, because there is one. 0x3d changes nothing: it says which part of an item is highlighted while its menu is open, and this server draws no highlight there.

## ReorderWindows

{{routine ReorderWindows}}

> **Our server:** provisional. Does nothing. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## GetWindowMovementGroup

{{routine GetWindowMovementGroup}}

> **Our server:** answered.

## AddWindowToWindowMovementGroup

{{routine AddWindowToWindowMovementGroup}}

> **Apps:** AppKit sends it for child windows and for the menu of a status item. [mac]

> **Our server:** answered. A window cannot be attached to itself or to one below it. The group follows a status item that moves; the server does not drag windows, and does not read operation 0x15.

## RemoveWindowFromWindowMovementGroup

{{routine RemoveWindowFromWindowMovementGroup}}

> **Our server:** answered. The window's Spaces stay as they are.

## ClearWindowMovementGroup

{{routine ClearWindowMovementGroup}}

> **Our server:** answered.

## GetWindowOrderingGroup

{{routine GetWindowOrderingGroup}}

> **Our server:** answered.

## AddWindowToWindowOrderingGroup

{{routine AddWindowToWindowOrderingGroup}}

> **Our server:** answered. Both windows must be the sender's.

## RemoveWindowFromWindowOrderingGroup

{{routine RemoveWindowFromWindowOrderingGroup}}

> **Our server:** answered. The window must be the sender's.

## GetOnScreenWindowCount

{{routine GetOnScreenWindowCount}}

> **Our server:** answered.

## GetWindowListWithTags

{{routine GetWindowListWithTags}}

> **Our server:** answered.

## CopyWindowsWithOptionsAndTags

{{routine CopyWindowsWithOptionsAndTags}}

> **Our server:** answered. Not modelled: the parent of a window with tag bit 7 (and so option 0x8), the rule for the desktop levels, and option 0x4. A connection has every right on its own windows and none on others.
