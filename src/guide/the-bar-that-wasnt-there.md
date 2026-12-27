# The bar that wasn't there

Calculator sits on the screen under Darling, takes clicks, and answers without delay. Above it, a light strip runs across the top of the desktop. Your server draws that strip whenever an app is in front, and it was already there in the picture in chapter 6. On a Mac, Calculator's menus fill that strip. Here, it is completely blank. Nothing crashed, no warning appeared, and Calculator still took `2 + 3 =` and put `5` in its display as if nothing were missing.

Calculator has menus, so why is the bar empty, and why did nobody complain?

## A refusal that cost a picture

You read through the requests your server refused during that run. Back in chapter 3, refusing an unknown request did no harm; in chapter 5, it ended the app. Here, three refused requests appear together, all about the same piece of work: `GetWindowBackingInfo`, [`GetWindowBackingPort`](../reference/windows/backing.md#getwindowbackingport), and `SynchronizeWindowBackingStore`. You refused all three, and Calculator kept going. `2 + 3 =` still gave `5`.

A refusal that breaks nothing can still drop something you wanted. You open Apple's SkyLight binary to see what happens when `GetWindowBackingPort` fails. SkyLight does not report an error and does not crash. It draws nowhere and continues.

You stop refusing those three requests. For `GetWindowBackingInfo`, you return a send right to a shared page holding a number that changes whenever the pixel memory is replaced. For `SynchronizeWindowBackingStore`, you reply with success. For `GetWindowBackingPort`, you allocate a piece of memory for the window's pixels and reply with a send right to it, its size in bytes, the number of bytes in each row, and whether it has alpha. The app maps that memory and writes pixels straight into it. That is **backing memory**: memory for a window's pixels that the server makes and the app draws into.

Calculator's own main window never asked for backing memory. As chapter 5 showed, that window gets its picture from layers drawn inside the app. Backing memory is the older path, and in the Mac recordings only the menu bar windows use it.

You add those handlers and run Calculator again under Darling. Once Calculator finishes drawing into a window's backing memory, it sends [`FlushRegion`](../reference/windows/backing.md#flushregion), a one-way request carrying an out-of-line region. That is its signal to look now, so your server copies the rows out of the backing memory.

You inspect what your server copied during the run. Not one window, but six: window ids `101` through `106`. Every one of them is 1280 by 24, as wide as the screen and as high as the bar, and every one has drawn pixels in it, between 1949 and 2241 opaque pixels apiece. Calculator has painted six menu bars.

You look up at the top of the screen. The strip is still empty.

```quiz
question = "Six windows are drawn and none is on the screen. What is missing?"

[[choice]]
text = "The app has not ordered them in yet."
why = "It never does. On a Mac they stay off the screen too."

[[choice]]
text = "The server has to show one of them itself."
correct = true
why = "The bar belongs to the server. The app's window only holds the picture."

[[choice]]
text = "The pixels have not arrived."
why = "They have. You copied them after each FlushRegion."
```

## Six off-screen bars and one real one

Chapter 6 taught a clear rule: a drawn window stays invisible until the app orders it in. You check your server's window list for windows `101` through `106`. None of them was ever ordered in. You scan the rest of the log, expecting an ordering request that arrived late or went wrong. None arrives, and none ever will. Watching a Mac shows the same behavior: those windows never appear on the screen there either.

Then what is the menu bar on a Mac? It is a single window owned by WindowServer itself, window `3`, spanning the display. The app's own windows stay off screen. Each one is an **image window**: a window that only holds a picture for the server. On a Mac, WindowServer puts the app's picture into window `3`.

That still leaves six drawn image windows. Which one belongs in your strip? You look in the log right after the `FlushRegion` calls and find one more message, [`SetMenuBars`](../reference/displays-and-spaces/menu-bar.md#setmenubars), a one-way request that your server had been storing without decoding:

```text
SetMenuBars stored, not decoded body=60 array=116
```

You check how those 116 out-of-line bytes are laid out against a recorded `SetMenuBars` from TextEdit on a Mac. Here are the first 16 bytes of its bar entry:

```text
39 00 00 00  00 00 00 00  00 00 00 00  3a 00 00 00
```

Read as four little-endian 32-bit integers, they are window `57` (`0x39`), two zeros, and window `58` (`0x3a`). Checked in Apple's binary, the first integer names the image window with the titles, and the fourth names the one for a bar that is not active. Calculator's own message on the Mac looks the same: it names only two of its six windows, and the first one is the picture to show. The two zeros are places for a light and a dark version, by their names in the binary. The four other windows are such versions, and this Mac never named them.

```mermaid
sequenceDiagram
    participant App as Calculator
    participant Server as Your server

    App->>Server: GetWindowBackingPort
    Server-->>App: Send right to backing memory
    Note over App: Draws menu titles into memory
    App->>Server: FlushRegion
    App->>Server: SetMenuBars, naming the image window
    Note over Server: Draws the image window into the bar
```

You update your server to decode `SetMenuBars`, remember the first window id, and copy its picture onto your top strip. Then you run Calculator once more under Darling.

Across the top of the screen, next to the `5`, the titles appear: an apple, Calculator, File, Edit, View, Convert, Speech, Window, Help.

**The app draws its menu bar, but it never shows it. It draws the titles into memory that the server hands out, in windows that are never on the screen, and tells the server which one to put in the bar.**

Calculator has its menu bar now, though nothing opens from it yet. First you try something simpler: you press a key on your keyboard, and Calculator does not move.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `GetWindowBackingInfo` | Answers | Returns a send right to a page with a number that changes when the memory is replaced. |
| `GetWindowBackingPort` | Answers | Creates backing memory and returns a send right to it, with its size and bytes in a row. |
| `SynchronizeWindowBackingStore` | Answers | Returns success. |
| `FlushRegion` | Copies (one-way) | Copies the drawn pixels out of the window's backing memory. |
| `SetMenuBars` | Draws bar (one-way) | Remembers the image window named first and draws its picture into the bar. |

## What really happened

- Found and fixed on December 22, 2026, on Darling, in one morning: the six drawn windows with an empty bar at 9:42, and the titles on screen at 11:03.
- We did not first try to order the windows in; watching a Mac had already shown that they stay off the screen.
- This happened the day before the semaphore fix of chapter 8, so the order of the two chapters is swapped.
- That morning the bar was drawn with one pixel per point and looked soft on a screen with two; the cause was the copied display state of chapter 4, and it was fixed on December 25.
- That the other four windows are light and dark versions comes from watching a Mac and from Apple's binary; we have not seen a Mac show one. Why `SynchronizeWindowBackingStore` arrived 121 times in one run remains open.

## In the specification

- [`GetWindowBackingPort`](../reference/windows/backing.md#getwindowbackingport)
- [`FlushRegion`](../reference/windows/backing.md#flushregion)
- [`SetMenuBars`](../reference/displays-and-spaces/menu-bar.md#setmenubars)
- [Connecting and drawing](../reference/formats/sequences.md)
