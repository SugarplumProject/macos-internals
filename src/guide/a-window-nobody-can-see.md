# A window nobody can see

With your small library inside Calculator handling layers, the app no longer crashes after creating window `100`. Instead, it sends dozens of messages about that window, and your server handles them without error. You look back over the run: Calculator gave window `100` a size, gave it a place on the desktop, asked to put it in front, and drew its picture inside the app. Every piece seems to have arrived. Yet when you look at the screen, it is completely empty.

The window has a size, a place, and a picture, so what is missing?

## A window that keeps jumping back to zero

You read back what Calculator did with window `100` from the log. First came [`ShapeWindow`](../reference/windows/geometry.md#shapewindow), setting an area of 326 by 261. Next came [`MoveWindowOnMatchingDisplayChangedSeed`](../reference/windows/geometry.md#movewindowonmatchingdisplaychangedseed), placing the window at `(171, 111)`. Then came another shape, and another move. At last Calculator settled on 232 by 321, at `(171, 51)`. Window `100` had been created empty and got its real size later, more than once, ending at Calculator's actual dimensions.

Each `ShapeWindow` sends a set of rectangles out of line to say what area the window covers. That set of rectangles is a **shape**: the geometric area a window occupies, described by rectangle coordinates.

After shaping and moving, Calculator sent [`OrderFrontConditionally`](../reference/windows/ordering.md#orderfrontconditionally), asking to put window `100` in front. On a Mac, a window that has been drawn but never told to appear stays off screen. Bringing a window onto the screen in the stacking order is **ordering in**: the separate step that makes a window visible.

So Calculator shaped the window, moved it, and ordered it in. You check your server's own window list to see what you stored. Window `100` is there: 232 by 321, ordered in, sitting at `(0, 0)`.

`(0, 0)` is the top-left corner of the desktop, not `(171, 51)` where Calculator asked to put it. You follow the log line by line to see who moved it back: a shape, a move to `(171, 51)`, and then one more `ShapeWindow`. Each time a shape arrived, the window's position jumped back to `(0, 0)`.

```quiz
question = "The log says: move to (171, 51), then shape 232 by 321, starting at (0, 0). Where should the window be now?"

[[choice]]
text = "At (0, 0). The shape came last."
why = "That is what your server thought. On a Mac the window stays where it was."

[[choice]]
text = "At (171, 51)."
correct = true
why = "A shape's coordinates are inside the window. They don't move it."
```

The cause is your own server code. A shape is a set of rectangles with coordinates, and Calculator's shape started at `(0, 0)`. Because the rectangle carried a corner, you took that corner for the window's place on the screen. With a window already sitting at the top-left corner of the desktop, you would never have noticed.

You check the Mac recording to confirm. Almost every [shape](../reference/formats/data.md#region) in the recording starts at `(0, 0)`, even for windows sitting all over the desktop, and after `ShapeWindow`, Apple's server still has the window where the last move put it. The two messages count from different zeros: **window coordinates** measure points from a window's own top-left corner, while **desktop coordinates** measure points from the top-left corner of the screen.

## The seed that came back

Before you fix `ShapeWindow`, you look at one remaining field in `MoveWindowOnMatchingDisplayChangedSeed`. Unlike `ShapeWindow`, it is a one-way request. Here are the last 16 bytes of one move from the Mac recording, moving window `63` to `(118, 54)`:

```text
3f 00 00 00  76 00 00 00  36 00 00 00  04 00 00 00
```

Read as four little-endian 32-bit integers, they are `63` (`0x3f`) for the window id, `118` (`0x76`) for `x`, `54` (`0x36`) for `y`, and `4`.

You have seen `4` before. It is the second seed you wrote down from the display state in chapter 4. By the routine's name, and confirmed in Apple's binary, a move applies to one arrangement of displays. If the display arrangement changed since the app computed that position, the server does not move the window.

You update your server so `ShapeWindow` sets only the size and leaves the window's desktop position untouched. Then you run Calculator again under Darling. Your window list now puts window `100` at `(171, 51)`, 232 by 321, ordered in.

The screen is still empty.

## The picture your own server turned away

Shape, place, and order are all right now: three of four. That leaves the pixels.

You look in the server log for the frames coming over from your inserted library. A frame did arrive, and your own server turned it away:

```text
frame refused: not the backing size of the window
    pid=89 wid=100 frame=232x321 expected=464x642 scale=2.0
```

Compare the two sizes: `464` is twice `232`, and `642` is twice `321`. Your screen has two pixels for every point in each direction, so a 232 by 321 point window expects a 464 by 642 pixel picture. The library inside Calculator drew one pixel per point instead.

This problem is not in the protocol. It is your two halves disagreeing about scale. You tell the library the screen's scale and run Calculator a third time under Darling.

A frame arrives at 464 by 642 pixels. Your server accepts it, and Calculator appears on the screen.

![Calculator showing 0 on an empty dark desktop, with an empty light bar at the top](images/calculator-first-window.png)

**A window is seen only when four things come together: a shape, a place, an order to show it, and pixels. Each comes on its own, and a shape and a place count from different zeros.**

Calculator is on the screen, showing `0`.

You move the pointer over the `2` and click. Nothing changes: nothing in your server tells the app that there was a click.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `ShapeWindow` | Answers | Sets the window's size from the shape and leaves its desktop position alone. |
| `MoveWindowOnMatchingDisplayChangedSeed` | Moves (one-way) | Updates the window's desktop position. |
| `OrderFrontConditionally` | Shows (one-way) | Orders the window in, in front. |

## What really happened

- These were three runs on December 21, 2026, on Darling, across 34 minutes.
- In the first run the window sat at `(0, 0)` and nothing showed; the log had no word of the refused frame yet, so at first we found only the wrong position. That was a real mistake, but not the reason why the screen was empty. The server's window list called the window ordered in, but not on screen.
- In the second run the position was right and the `frame refused` line turned up in the log. In the third run, with the scale fixed, Calculator appeared on screen.
- When `OrderFrontConditionally` leaves a window where it is, and whether Apple's server does anything with a stale display seed beyond skipping the move, remain open.

## In the specification

- [`ShapeWindow`](../reference/windows/geometry.md#shapewindow)
- [`MoveWindowOnMatchingDisplayChangedSeed`](../reference/windows/geometry.md#movewindowonmatchingdisplaychangedseed)
- [`OrderFrontConditionally`](../reference/windows/ordering.md#orderfrontconditionally)
- [Regions](../reference/formats/data.md#region)
