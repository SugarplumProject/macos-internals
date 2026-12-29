# What you know now

You followed a server as it grew, one answer at a time. That shows how an app and WindowServer work together. It does not show the whole protocol.

## The map again

In the picture in the introduction, your server was a box with one name in it. Now you know what is inside. In the app, AppKit sits above Apple's SkyLight. Inside your server sit the subsystems each round added: connections from [chapter 2](twenty-four-bytes.md) and [chapter 3](say-no-but-say-something.md), display state from [chapter 4](asked-sixteen-times.md), windows from [chapter 6](a-window-nobody-can-see.md), event queues from [chapter 7](a-knock-with-no-message.md), the menu bar from [chapter 9](the-bar-that-wasnt-there.md), the front app from [chapter 11](two-apps.md), shared pages from [chapter 12](the-menu-that-closed-itself.md), and Spaces from [chapter 13](the-dock-gives-up.md).

Between the two move requests, replies, wakeups, and shared memory that needs no message at all.

```mermaid
flowchart LR
    App["<b>The app</b><br/><br/>AppKit<br/>SkyLight"]
    Server["<b>Your server</b><br/><br/>Connections (2, 3)<br/>Display state (4)<br/>Windows (6)<br/>Event queues (7)<br/>Menu bar (9)<br/>Front app (11)<br/>Shared pages (12)<br/>Spaces (13)"]

    App -->|"Requests"| Server
    Server -->|"Replies and wakeups"| App
    App <-.->|"Shared memory, no message"| Server
```

## Six things the failures taught

- Silence is worse than a refusal: an app that waits for a reply can hang for good, and an error is often enough to let it go on ([chapter 3](say-no-but-say-something.md)).
- An empty answer can mean something: "what you have is still right", which is only true for an app that has something ([chapter 4](asked-sixteen-times.md)).
- A refusal can be the end of an app ([chapter 5](a-request-that-should-not-have-come.md)), or cost a picture that nobody reports ([chapter 9](the-bar-that-wasnt-there.md)).
- "No reply" does not mean that nobody waits: a one-way request can carry a right to a semaphore, and the app sleeps until you signal it or a second has passed ([chapter 8](the-missing-second.md)).
- Not everything is a message: apps read live state straight out of shared pages, leaving nothing in your request log ([chapter 12](the-menu-that-closed-itself.md)).
- Not every failure is the server's: a window can be wrong because of a setting the app may not read ([chapter 14](every-keyboard-is-american.md)), a folder from its last run ([chapter 15](the-window-that-never-came-back.md)), a missing driver ([chapter 16](only-the-last-letter-counts.md)) or a missing compiler ([chapter 17](the-white-button.md)).

## What is not there

Working from what fails puts a handful of Apple's own programs on the screen, and it leaves large parts of the protocol untouched.

- Apple's tables have 660 routines. This book describes 191 of them; most of the rest never came up in the recordings.
- Some replies are still copied from a Mac without understanding every value. The list is in [Known unknowns](../appendix/unknowns.md).
- Some requests are accepted, and the server does nothing with them.
- Sugarplum normally draws an app's layers inside the app. Hosting Apple's own render server works for Calculator, but apps are drawn that way only in tests until it works for the others too.
- All of it was tried with a handful of Apple's own programs (Calculator, TextEdit, Finder, Dock, SystemUIServer, and ControlCenter), recorded on one virtual machine and run on another.

## Where to go

If you want to build a server, start with [Wire rules](../reference/wire-rules.md), then read [Connecting and drawing](../reference/formats/sequences.md), and implement routines in the order your client asks for them. If you want to write a client, read the same pages from the other side; most of the rules there are written for servers. To look up a routine by its number, go to [Routines by id](../reference/routines-by-id.md). To help fill in the gaps or check a guess, see [Contributing](../appendix/contributing.md).

At the start, your server sat on a port and waited for an app that said nothing. Now Apple's own programs connect to it, ask for what they need, and put a desktop on the screen.

## What really happened

Apple's SkyLight first connected to Sugarplum's server on December 21, 2026, and by December 25 all six programs ran on it. That week built on earlier work: a compositor, and a SkyLight of our own that Apple's has since replaced. The repository's first commit is from December 10, 2026.

## In the specification

- [Overview](../reference/overview.md)
- [Wire rules](../reference/wire-rules.md)
- [Connecting and drawing](../reference/formats/sequences.md)
- [Routines by id](../reference/routines-by-id.md)
- [Known unknowns](../appendix/unknowns.md)
- [Contributing](../appendix/contributing.md)
