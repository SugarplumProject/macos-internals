# The missing second

Calculator is on the screen on Linux, running under Darling. You wake it, it fetches its events, and pressing `2`, `+`, `3`, `=` puts `5` in the display. Now you click through its buttons and time each press until the first new picture appears. Most presses are quick. A few take about 1.1 seconds. The slowest, a click on `=`, takes 2109 ms. Every time, the digit that appears is right. You look for an error. There is none in any of your logs, and nothing fails.

Why does a correct answer sometimes come a second late?

## A fair suspect

Your first suspect is an answer you copied from the Mac recording without understanding all of it. Whenever Calculator calls [`DisplayGetRefreshTiming`](../reference/displays-and-spaces/displays.md#displaygetrefreshtiming), your server sends back four words taken straight from that recording:

`0 0 0x01fca055 0`

The third word is 33,333,333 in decimal. Read as nanoseconds, that is 30 times a second. By its name, the message probably tells apps how often the screen refreshes, and the recording came from a Mac virtual machine without a GPU. You don't know yet what the three zeros mean. A copied reply about timing, full of unknown fields, looks like an obvious place to blame a slow screen.

But the numbers don't fit. A thirtieth of a second is nowhere near a whole one. So you leave the copied words alone and look at the measurements again: a little over one second, and a little over two. That does not look like a slow frame rate. It looks like a wait that gives up after exactly one second, and on the slowest press, two of those waits in a row.

## A one-way message that waits

If Calculator is waiting for something, your server must be leaving something out. You go through the messages that Calculator sends after the slow click on `=`.

First comes [`DisableUpdateForConnection`](../reference/connections/state.md#disableupdateforconnection). Next come four messages that change regions of the window. Then comes [`ReenableUpdateForConnectionSync`](../reference/connections/state.md#reenableupdateforconnectionsync). And then Calculator goes quiet for one second. When it comes back, it soon sends the same six messages again, and another second passes. Only then does the new picture arrive.

So there are two waits, and each one starts at the same message.

In the Mac recording, those two messages always came in equal numbers. By their names, the first probably tells the server to keep changes off the screen, and the second ends that pause. That is **holding back updates**: keeping a batch of window changes off the screen until the app says the batch is done.

You check the headers of both messages. Both are one-way requests. Neither names a reply port. Your server reads them and sends nothing back, which follows the rule you already have: if a message names no reply port, there is nowhere to send a reply.

Still, `ReenableUpdateForConnectionSync` has `Sync` right in its name. You look past its header. The message has two port descriptors and, after them, a number.

```quiz
question = "The message has no reply port. What else in it could someone be waiting on?"

[[choice]]
text = "Nothing. It is a one-way message."
why = "One-way only means that no reply message comes back."

[[choice]]
text = "The number at the end."
why = "You can read a number, but that tells the app nothing."

[[choice]]
text = "Something behind one of the port descriptors."
correct = true
why = "Even without a reply port, a message can hand you a right to something the app made."
```

The first descriptor is null here. To find out what the second one holds, you open Apple's SkyLight binary and read the code that sends the message.

SkyLight asks the kernel for a **semaphore**: a counter that a thread can wait on, asleep, until another thread signals it. It puts a right to that semaphore in the second descriptor and sends the message to your server. Then it blocks the calling thread until someone signals the semaphore or one second has passed.

What travels in the message is a **send right to a semaphore**. Whoever holds it can signal the semaphore, even from another process. Your server had been given one every time, and had never used it.

The blocked thread is usually the app's main thread, so nothing new is drawn meanwhile. When the second is up, the thread simply goes on, one second late. SkyLight does have an error message for this: `enable_updates_common timed out waiting for updates to reenable`. It hands that to the macOS system log, which is not one of the logs you were reading.

## Signal it, then let it go

The fix is direct. Whenever `ReenableUpdateForConnectionSync` arrives, you take the right out of the second descriptor and signal the semaphore once. If the right is null or dead, there is nothing to signal.

```mermaid
sequenceDiagram
    participant App as Calculator
    participant Server as Your server

    App->>Server: DisableUpdateForConnection, updates off
    App->>Server: Window changes
    App->>Server: ReenableUpdateForConnectionSync, with send right to a semaphore
    Note over App: Thread blocks until signalled, up to 1 second
    Server-->>App: Signal semaphore
    Note over App: The app goes on
```

You run Calculator again on Darling and click the same buttons. It sends 15 of these messages in the run, and you signal every one. Each time, its next message comes within 1.5 ms. The click on `=`, which took 2109 ms to show anything new, now has its last new picture after 163 ms. The slowest press is a different one, at 568 ms.

And the four copied words? You never touched them. Your server still sends the same `DisplayGetRefreshTiming` reply, and the stalls are gone. The suspect was innocent.

One detail is easy to miss. The right that came with the message is yours now, and signalling does not use it up. Your server keeps it until you release it. Without that step, you hold one more right for every `ReenableUpdateForConnectionSync` you receive. So the full rule has two steps: signal the semaphore once, then release the right.

That leaves one question: when should you signal? Apple's server, read in its binary, does one of two things. If the message turned updates back on, it first waits for a notification inside the server. We think that notification means the update has reached the screen, but that is a guess. If the message did not turn updates back on, it signals at once.

Your server counts the two messages, but it never holds any drawing back. It has nothing to wait for, so it always signals at once.

**"No reply" does not mean that nobody is waiting. A message without a reply port can still carry something the app waits on.**

The one-second and two-second stalls are gone, though the slowest press still takes about half a second. Calculator is on the screen, takes clicks and is quick. It has no menu bar.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `DisplayGetRefreshTiming` | Copies | Sends the four recorded words `0 0 0x01fca055 0`. |
| `DisableUpdateForConnection` | Ignores | One-way. Counts it, but does not hold back updates. |
| `ReenableUpdateForConnectionSync` | Answers with a signal | One-way, so no reply message. Lowers the count, signals the semaphore at once and releases the right. |

## What really happened

- Found and fixed on December 23, 2026, running Calculator with Apple's SkyLight on Darling on Linux against Sugarplum's server. The copied `DisplayGetRefreshTiming` reply really was the suspect. How the investigation got from there to the semaphore was not written down, so the steps here are a possible path. They follow the message log of the run with the 2109 ms press.
- All times are from single runs on Darling. The 1.1 s presses and the 2109 ms press are from different runs before the fix. The 163 ms and 568 ms are from one run after it, where the 568 ms press was a click in a menu. In a later run, while the computer was busy, the slowest press took 799 ms. Except for the 163 ms, a time ends at the first new picture, which need not be the one with the new digit.
- SkyLight does not make a new semaphore for every message. It keeps one and sends it again, and replaces it only after a wait has timed out. We read this in the binary.
- That Apple's server waits until the update is on the screen is a guess. Sugarplum's server signals at once because it does not hold back drawing.
- In our own work, Calculator got its menu bar the day before this fix, so the order of this chapter and the next is swapped.

## In the specification

- [`DisplayGetRefreshTiming`](../reference/displays-and-spaces/displays.md#displaygetrefreshtiming)
- [`DisableUpdateForConnection`](../reference/connections/state.md#disableupdateforconnection)
- [`ReenableUpdateForConnectionSync`](../reference/connections/state.md#reenableupdateforconnectionsync)
