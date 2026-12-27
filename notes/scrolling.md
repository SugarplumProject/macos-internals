# Scrolling

## A scroll goes to the window under the pointer, not to the active app

2026-12-27 · 20G1443 · [mac] · SugarplumProject/sugarplum#28, run scroll-wheel-1

Calculator was active and the pointer was over TextEdit's text. The wheel events went to TextEdit, with its window in field 51, and the text scrolled. TextEdit stayed inactive and its window stayed behind.

## How far a notch of the wheel scrolls

2026-12-27 · 20G1443 · [mac] for the distances, [public] for the method · SugarplumProject/sugarplum#28, run scroll-wheel-3

One slow notch is 1 point. Five notches 50 ms apart are 1, 7, 24, 36 and 46 points. Each axis is accelerated on its own. The speed comes from the last few notches (up to 8, about half a second), and a table turns speed into distance. A pause of more than half a second, or a turn the other way, starts again from slow. A point is a tenth of a line in the event, and a whole line is never less than 1.

The method is in Apple's published IOHIDFamily. With its numbers, all 91 vertical notches that we recorded come out right in points and in whole lines (`wheel.rs` in SugarplumProject/rust has them as a test).

## AppKit scrolls a touchpad gesture on a thread of its own, and aborts if the kernel lacks what that needs

2026-12-27 · 20G1443 · [run] for the crashes, [binary] for the calls · SugarplumProject/sugarplum#28, runs winit-1 to winit-3

A wheel never starts this thread. A scroll event with a phase does. It moves the content in step with the display while the main thread is busy. For that AppKit needs:

- a work interval, a hint to the scheduler: `work_interval_create` with the flags 0x30000001, then an instance for each frame, and `work_interval_leave` at the end
- `mk_timer_arm_leeway`, to wake up for the next frame

Each failure is an assertion that ends the app, so on a kernel without them every touchpad scroll is a crash. An interval that does nothing and a timer without leeway are enough. AppKit also asserts that it did not wake up early, so the timer and `mach_absolute_time` must use the same clock.

## AppKit moves the content further than the points of a gesture add up to

2026-12-27 · 20G1443 · [mac] · SugarplumProject/sugarplum#28, run scroll-gesture-1

A posted gesture of 27 events, 10 ms apart, with 156 points in all, then its end, and no momentum events. TextEdit's text moved 250 points down, and 258 up for the same gesture upwards. With a rest of 150 ms before the end it was 216 and 224. On Darling with the same events it was 230 and 217, and 233 and 226 with the rest. A wheel moves the text by exactly its points.

So the extra distance is AppKit's own, and it is not only the speed at the end. We don't know how it is made. It is not `scrollingDeltaY`: that multiplies the points only if the event's scroll count (field 100) is 3 or more [binary].
