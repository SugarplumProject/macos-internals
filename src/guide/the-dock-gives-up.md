# The Dock gives up

Apps, menus, and status items are all running under Darling, and the bar at the top has its icons. The bottom of the screen is still empty. You start Apple's Dock, expecting another client like Calculator or SystemUIServer: a connection, some windows, and a steady stream of requests. It connects, but it does not get far. No window appears, and the Dock does not hang waiting for a reply. It ends at once, by its own decision, calling `abort`.

The Dock is just one more app, so why does it need more from you than the others?

## A desktop needs at least one Space

Back in chapter 5, a refused request ended an app soon after launch. An app that calls `abort` leaves a trace, so you check the last thing the Dock asked for before stopping. It sent [`CopyManagedDisplaySpaces`](../reference/displays-and-spaces/spaces.md#copymanageddisplayspaces), and it received nothing.

You read the Dock's binary around that call. If the list of Spaces comes back empty, the Dock leaves a message about its Spaces for the crash report and stops itself at once.

A **Space** is one of the desktops that you switch between in Mission Control. Your server has hardly needed them. Before it opens a menu, an app asks which Space is current, and a fixed answer was enough. Every window simply sat on the screen, and nobody had asked which Spaces each display has.

The Dock will not run without that list. You check the recorded reply to `CopyManagedDisplaySpaces` from a Mac. It sends a property list out of line with one entry per display, carrying keys for the display identifier, `Current Space`, and `Spaces`. The recording lists one display and one Space, numbered `1`, marked as the current Space.

You update your server to send that minimal reply: one display, with Space `1` as its current Space. Then you start the Dock again under Darling.

This time the Dock stays alive.

## Two connections, one window

Before moving on, you read further down the Mac recording to see what the Dock does once it is running. In the recording, Command-Tab is pressed, and the Dock's app switcher appears.

Something in the message trace catches your eye. So far you have treated every connection as an equal, and your server enforces a sensible rule: only the connection that owns a window may change it or order it in.

The Dock is different. On a Mac, it opens three connections to WindowServer, one of them for the app switcher. The switcher's window belongs to that connection. Yet when Command-Tab is pressed, the request to order that window in arrives from another of the Dock's connections, not the one that owns it.

```quiz
question = "The window belongs to one connection, and another one asks you to show it. What do you do?"

[[choice]]
text = "Refuse. Only the owner may."
why = "A good rule, and the switcher would never appear."

[[choice]]
text = "Allow it for everyone."
why = "Then any app could move the windows of any other."

[[choice]]
text = "Allow it for this one connection."
correct = true
why = "The Dock asks for that right soon after it connects."
```

## One connection above the rest

Keeping your owner rule untouched would stop the switcher from ever appearing, while dropping the rule for every client would let any app alter another app's windows. You spotted that conflict by reading the recording before it could fail in a run.

To see how Apple's server allows it, you look back at the start of the Dock's log. Soon after connecting, even before it asked for the Spaces, the Dock sent [`SetUniversalOwner`](../reference/connections/state.md#setuniversalowner).

You check `SetUniversalOwner` in Apple's binary. One connection in a session may become the **universal owner**: the one connection that may change every window. Apple's server grants that role only to a program with a special permission, and refuses a second connection if another already holds it. With that role, the Dock's main connection can order in and modify windows that belong to other connections.

You add `SetUniversalOwner` to your server so that connection may change every window. One other detail turns up when the Dock starts painting: unlike Calculator's layers and the menu bar's backing memory, the Dock draws through [surfaces](../reference/windows/surfaces.md), which your helper library inside the app also has to learn.

You run the Dock under Darling next to Finder. The Dock draws itself along the bottom of the screen, its labels appear when the pointer passes over its icons, and a click on Calculator's icon starts Calculator. Then you open TextEdit too.

![Calculator showing 6 in front of TextEdit and a Finder window, with the Dock at the bottom and a label over Calculator's icon](images/desktop-with-dock.png)

**The Dock is not only a client. It helps to run the desktop: it wants to know which Spaces there are, and one of its connections may change windows that belong to others.**

You have a desktop with a Dock now. Things still go wrong on it, but from here on the server is not the cause.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `CopyManagedDisplaySpaces` | Answers | Returns a property list naming one display with one current Space. |
| `SetUniversalOwner` | Answers | Marks that connection as the universal owner so it may change every window. |

## What really happened

- The `abort` happened on December 12, 2026, on Darling, when the Dock still ran on a SkyLight we had written ourselves whose Spaces function did nothing. When the Dock moved to Apple's SkyLight on December 25, Sugarplum's server already answered `CopyManagedDisplaySpaces`, and the Dock started on the first try; that refusing it there would also abort is a conclusion from the binary.
- The owner rule was caught while comparing our plan with the Mac recording on December 25.
- No run in our records shows the Command-Tab app switcher working on Sugarplum's server; the runs of December 25 show the Dock drawing itself, showing labels on hover, and starting Calculator on click.
- Sugarplum's server does not check for the special permission. Until January 1, 2027 it let the universal owner change only the windows of its own process, because the Dock did no more in that recording. A later one showed the Dock taking TextEdit's window off the screen to minimize it.
- The Dock draws through surfaces, so our helper library had to learn that path too.

## In the specification

- [`CopyManagedDisplaySpaces`](../reference/displays-and-spaces/spaces.md#copymanageddisplayspaces)
- [`SetUniversalOwner`](../reference/connections/state.md#setuniversalowner)
- [Surfaces](../reference/windows/surfaces.md)
