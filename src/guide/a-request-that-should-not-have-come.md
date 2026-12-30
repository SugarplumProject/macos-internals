# A request that should not have come

Calculator knows the screen now, and it asks for a window with [`CreateWindow`](../reference/windows/attributes.md#createwindow). You add a window to your list, give it a number, and send back an answer. Two more messages arrive right after it. You note the first and do not recognize the second, so you send back a `MIG_BAD_ID` refusal, just as you have done for other unknown routines since the handshake. A quarter of a second later, your server receives a no-senders notification for Calculator's connection port. The app is gone.

You refused a request, as so often before, so why did this refusal end the app?

## One refusal too far

You trace the three messages in order. First came `CreateWindow`. You added an entry to your server's window list and gave it the number `100`. That number is a **window id**: an integer handle the server assigns to a window so later messages can refer to it. You sent `100` back in the reply. The new window had no size at all: its initial shape was empty, 0 by 0. That much is ordinary. In the Mac recording, many windows start empty and get their dimensions later.

Next came `SetWindowOpaqueShape`, a one-way request naming the opaque part of the window. You noted it and moved on.

Right after that came `CreateLayerContext`. You had not implemented it, and refusing unknown routines had worked so far. In this very run, you had already refused `AppShowHideOp` and two other start-up requests with `MIG_BAD_ID`, and Calculator had gone right on each time. So you refused `CreateLayerContext` with `MIG_BAD_ID` as well. A quarter of a second later, the no-senders notification arrived: Calculator's connection was gone.

You check the app's side to see why it exited. This time Calculator left a line in its own log. It begins:

```text
Assertion failed: (context != nil), function -[NSCGSWindow _updateLayer]
```

AppKit asked for something called a context, got none back after your refusal, and stopped the program itself.

Chapter 3 showed that a refusal is an answer, and often enough. "Often" is not "always." Calculator cannot go on without this reply. You turn to the Mac recordings to see what Apple's server returns for `CreateLayerContext`.

```quiz
question = "You want to copy Apple's answer to this request. What do you find in the recording?"

[[choice]]
text = "A port and a number."
why = "Its reply would hold those two, but no recording has one."

[[choice]]
text = "A refusal, like yours."
why = "Apple's server never had to refuse it."

[[choice]]
text = "Nothing. Nobody sent it."
correct = true
why = "In the recordings, no app ever asked."
```

You search every Mac recording, and `CreateLayerContext` is in none of them. No app we recorded ever sent it. That rules out a simple wrong reply. Your server did not merely answer badly; something before this request went differently on Linux than on a Mac.

## The missing service beside yours

To find out what diverged, you look at what AppKit is trying to set up. An app's picture is a tree of rectangles holding content, such as its buttons and labels. Each rectangle in that tree is a **layer**: a rectangular surface of drawing content arranged in a hierarchy that gets turned into pixels.

Someone has to draw that tree of layers into finished pixels. Reading Apple's binary shows what QuartzCore, the framework that manages layers, does once per process when setting up a `CAContext`. It first probes SkyLight locally, and then looks up a Mach service named `com.apple.CARenderServer`. That service is the **render server**: a service that takes layer trees from apps and draws them into pixels on the server side.

On a Mac, that service is already waiting. WindowServer itself registers `com.apple.CARenderServer` right beside the service name you know, `com.apple.windowserver.active`. When QuartzCore looks for the render server on a Mac, it finds it and sends its layers there.

On Linux, your server registered only one name. QuartzCore looked for `com.apple.CARenderServer`, found nobody listening, and fell back to asking your server on the connection port instead. `CreateLayerContext` arrived because it is the second choice.

```mermaid
flowchart TD
    A[App looks for render server] --> B{Found?}
    B -->|Yes, on a Mac| C[Sends its layers there]
    B -->|No, on your server| D[Sends CreateLayerContext to WindowServer]
```

## Two ways out, one outside the protocol

Knowing why the request came leaves you with two ways out.

The honest way is to have a render server too: a program that registers `com.apple.CARenderServer` and handles its messages. Those messages belong to a separate protocol of their own, not WindowServer's connection routines, and we have not built it. You don't have to either, if you have Apple's QuartzCore: the whole server is in there, and a small program can start it, draw each context into memory and hand the pixels to your server. Sugarplum does that today, for every app.

The second way leaves the SkyLight protocol altogether. You load a small library of your own into the app, sitting in front of two functions of SkyLight. When QuartzCore probes for a remote layer context, your library turns that path off, keeps the layers inside the app, draws them into pixels right there, and hands the finished pixels to your server over a channel of your own.

This part of the answer is not in the protocol, and it is worth stating plainly. If you build a server without a render server beside it, we know of only these two ways: either have something serve the render server's protocol, or draw layers inside the client.

You run Calculator again under Darling with your small library loaded. `CreateLayerContext` no longer reaches your server, and Calculator does not crash. Instead, it stays alive and sends dozens of messages about window `100`.

**A refusal is only safe if the app has another way. When a real server never gets a request, ask why the app sends it to you.**

Calculator now lives past creating its first window, and its picture is drawn inside the app and sent to your server.

The messages that follow say that window `100` is there, shaped, placed on the desktop, and in front. Yet the screen is empty.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `CreateWindow` | Answers | Adds a window, assigns a window id (`100` here), and replies with it. |
| `SetWindowOpaqueShape` | Ignores | One-way. Keeps the opaque shape, but does nothing with it. |
| `CreateLayerContext` | No longer arrives | Intercepted inside the app by your library, so it never reaches the server. |

## What really happened

- All runs were on December 21, 2026, on Darling. The refusal and crash came from one run; the run with the inserted library was 41 minutes later.
- In our notes at the time, we only saw that Calculator dropped its connection. The assertion line was sitting in the app's own log.
- That inserted library drew the windows of all apps in Sugarplum until December 2026. Then the honest way replaced it: a small program with Apple's render server.
- On Darling the apps ran with a setting asking AppKit not to host layers in WindowServer. One Mac recording was made with that setting and the others without it, and `CreateLayerContext` is in none of them.

## In the specification

- [`CreateWindow`](../reference/windows/attributes.md#createwindow)
- [Untyped routines](../appendix/not-typed.md)
- [Layer contexts without a render server](../appendix/evidence.md#layer-contexts-without-a-render-server)
