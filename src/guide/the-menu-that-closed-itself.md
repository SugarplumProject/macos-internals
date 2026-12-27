# The menu that closed itself

Two apps work under Darling, with keys and menus, and the right end of the menu bar is still bare. You start SystemUIServer, the Apple program that owns bar icons such as Eject. The Eject icon appears near the right edge of the bar. It is a **status item**: an icon at the right end of the bar, a small window of its own process. You click the Eject icon. A menu opens and closes so fast that you barely see it.

The Eject menu opens and is gone at once, so who closes it?

## Twenty-eight milliseconds

You open the server log from that click. The menu window was ordered in at `.4599`, and ordered out at `.4884`, 28 milliseconds later.

You check who asked your server to hide it. It was not another app, and not your server. SystemUIServer itself sent an ordinary `OrderWindow` request ordering the menu out. The app wanted its own menu closed.

Between the click and the menu disappearing, your server refused three messages: `InterruptMenuBarReveal`, `StealKeyFocusReturningID`, and `AddWindowToWindowMovementGroup`. By now you know how easily a refusal can pull you down the wrong road. The first, a one-way request, came right after the press. By its name, it probably stops an animation that reveals a hidden menu bar, and your menu bar is never hidden. By their names, the other two are about who gets the keys and which windows move together. You put all three aside and keep looking.

Calculator's menus stay open when you click them, so something differs here. You open HIToolbox again and read what happens when the mouse button comes up. A click has two halves: pressing the button opens the menu, and releasing it lets HIToolbox decide whether that was a click, which leaves the menu open, or a press, drag, and release, which closes it. The menu stays open only if the release comes within a third of a second after tracking began, and within 6 points of where it began. Here the menu's window came up only after the release, but the rule is the same.

That rule should have kept the menu open. You had not moved the mouse at all between pressing and releasing, and in the log the release comes 81 milliseconds after the press, far under a third of a second.

You read a few lines further in HIToolbox. For an app's menu in the bar, the starting point comes from the press event. For a status item's menu, AppKit gives HIToolbox no press event at all. Instead, HIToolbox asks for the pointer's position when tracking begins.

You go back to your server log and search for any request asking where the pointer is. There is none.

```quiz
question = "HIToolbox needs the pointer's position, and your log shows no request for it. Where does it get it?"

[[choice]]
text = "From the click event."
why = "For an app's menu, yes. For a status item it does not look there."

[[choice]]
text = "It keeps the last position it saw."
why = "It could, but it doesn't. It wants the position at that moment."

[[choice]]
text = "From memory that you share with it."
correct = true
why = "Reading a page sends no message. You can't see it happen."
```

## A page of zeros is an answer

For eleven chapters, one assumption held without fail: if an app needs information from WindowServer, you will see a request for it in your log. Not this time.

You follow HIToolbox's lookup in Apple's binary and trace it to [`GetEventShmem`](../reference/events/receiving.md#geteventshmem), a request you already answered in chapter 4. That request hands out the **scoreboard**: the shared page holding live state such as the pointer's position. Back in chapter 4, you created that page, left it full of zeros, and nothing complained.

Until now. When you clicked the Eject icon, HIToolbox read the pointer's starting position straight out of the scoreboard without sending a message. Because the page was still all zeros, HIToolbox read `(0, 0)`, the top-left corner of the screen. Then the button release arrived at the far end of the bar, where the menu opened at `(1193, 25)`, more than a thousand points away.

A thousand points is far more than 6. By HIToolbox's check, you had dragged all the way across the screen and let go. So SystemUIServer sent `OrderWindow` to close the menu.

You check the scoreboard's layout in Apple's binary. Two 32-bit floats (`f32`), `x` and then `y`, sit at the very start of the page in desktop coordinates. Unlike the event fields in chapter 7, these are little-endian floats. Constructed from that format, here are the first eight bytes when the pointer is at `(1205, 12)`:

```text
00 a0 96 44  00 00 40 41
```

You update your server to write the pointer's `x` and `y` floats into the start of the scoreboard whenever the pointer moves, before waking any app for that move.

You run SystemUIServer again under Darling and click the Eject icon. The Eject menu opens and stays open. And the three refusals you set aside? In the log of the run that works, your server still refuses all of them.

**Not everything goes through messages. Apps read some things straight from memory that the server shares with them, and nobody tells you when they do. A page of zeros is an answer too, and it can be a wrong one.**

Status items and their menus work now. That pays one part of the debt from chapter 4, though the other shared pages are still zero. The bar has its icons, and the bottom of the screen is empty.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| Scoreboard (`GetEventShmem`) | Updates | Writes the pointer's `x` and `y` as little-endian `f32` values whenever the pointer moves, before waking apps. |
| `InterruptMenuBarReveal`, `StealKeyFocusReturningID`, `AddWindowToWindowMovementGroup` | Refuses | The Eject menu opens without them. |

## What really happened

- Found and fixed on December 25, 2026, on Darling: the failing run at 15:09, and the working one at 15:46.
- In an earlier run that day the Time Machine icon had been missing, for a reason unrelated to the protocol.
- We do not know that anyone suspected the three refusals; the chapter does, and the log clears them. Our server answers the other two now, and accepts `InterruptMenuBarReveal` without effect.
- What else apps read from the scoreboard and the other shared pages remains open.

## In the specification

- [Shared pages](../reference/formats/shared-pages.md)
- [`GetEventShmem`](../reference/events/receiving.md#geteventshmem)
- [Menu bar](../reference/displays-and-spaces/menu-bar.md)
