# Two apps

TextEdit and Calculator are both open on the desktop under Darling. You click TextEdit, and its window rises to the front, the menu bar switches to TextEdit's titles, and typed text lands in its document. You click Calculator, and its window comes forward, the bar changes back to Calculator, and typing enters digits. Earlier, when Calculator ran alone, clicking View in its menu bar opened the View menu. Now, with Calculator in front and its bar across the top, you click View. Nothing happens.

What changes when there are two apps?

## Four questions in a tenth of a second

First you check your server log to make sure the click arrived. It did, and Calculator fetched it. More than that, Calculator sent a burst of queries across one tenth of a second, starting just before the button went down as the pointer reached the bar. Four requests came in, four times each: [`FindWindow`](../reference/events/hit-testing.md#findwindow) to ask which window sits at that point, `GetWindowOwner` to ask who owns it, `GetWindowLevel` to ask at what level it sits, and [`GetWindowTransform`](../reference/windows/geometry.md#getwindowtransform) to ask how desktop coordinates transform into that window.

You check how your server handled them. You answered the first three and refused the fourth, `GetWindowTransform`. A refused request right in the middle of a broken click looks like a clear suspect.

You add a handler for `GetWindowTransform` that returns the transform from desktop coordinates to window coordinates, and you run TextEdit and Calculator again under Darling. You click Calculator, watch its bar appear, and click View. Every one of the four requests gets an answer now. The menu still stays shut.

```quiz
question = "Every question has an answer now, and the menu stays shut. What do the questions tell you?"

[[choice]]
text = "One of the answers is wrong."
why = "Possible, but better answers would not help. Calculator should not be asking at all."

[[choice]]
text = "Calculator doesn't know that it is in front."
correct = true
why = "An app that knows opens its menu. This one is looking for the window that was clicked."

[[choice]]
text = "The click came too late."
why = "The click is in your log, and Calculator fetched it."
```

## Two places that track who is in front

Pause and read those four questions again. Calculator is asking which window lies at the top of the screen and who owns it. As chapter 9 showed, the menu bar on a Mac is WindowServer's own window `3`, not the app's window. An app that knows this is its menu bar would not go asking whose window sits there.

You open HIToolbox, the framework inside the app that runs menus, and read its code for a press in the bar. Before doing anything else, HIToolbox checks whether this process is the **front app**: the single running app that gets keyboard input and owns the menu bar. Only if the answer is no does it fall back to asking WindowServer for the window under the pointer.

That seems backwards. Your server already made Calculator the front app when you clicked it (or when an app called [`SetFrontProcess`](../reference/connections/processes.md#setfrontprocess)), switched the menu bar to its titles, and sent the event for **activation**: an app becoming the front app. Your server decides who is in front, so you naturally assumed the app would ask your server.

It does not. HIToolbox asks **LaunchServices**: the system's list of running apps, kept by `launchservicesd` from chapter 1. You check what `launchservicesd` had heard during the run. It had been told five times that TextEdit was in front (that was our own doing, as the end of this chapter explains), and it had never been told about Calculator at all.

On a Mac, who updates LaunchServices? You read Apple's WindowServer binary around `SetFrontProcess`. Whenever the front app changes, WindowServer itself reports the new front app to LaunchServices. The app does nothing.

That also explains why Calculator's View menu worked when it ran alone. When a lone app checks in with `launchservicesd`, LaunchServices makes it the front app automatically. Running one app at a time hid the missing report completely.

## Reporting before waking the app

Now you know what your server has to report, and the timing matters too. When a click or `SetFrontProcess` switches the front app, Calculator must not hear that it is active before LaunchServices knows. If the activation event arrives first, HIToolbox can still read the old front app and treat clicks in the bar as clicks on someone else's window.

So whenever the front app changes, your server reports it to LaunchServices and holds the activation event back, along with anything queued after it, until that report returns. To keep a slow report from stalling the desktop, you wait at most a quarter of a second.

```mermaid
sequenceDiagram
    participant Server as Your server
    participant LS as LaunchServices
    participant App as Calculator

    Note over Server: Click on Calculator
    Server->>LS: Calculator is in front
    LS-->>Server: Done
    Server->>App: Activation event
    Note over Server: Click on View
    Server->>App: Mouse click
    App->>LS: Am I the front app?
    LS-->>App: Yes
    Note over App: Menu opens
```

You run TextEdit and Calculator together again under Darling. The first report to LaunchServices takes 96 milliseconds, and later switches take between 9 and 19 milliseconds. You click Calculator, then click View.

The View menu opens.

**"In front" is known in two places. Your server knows it, and LaunchServices knows it, and an app believes LaunchServices. Your server has to tell it.**

Two apps now work side by side, each with its own keys and menus. Look at the right end of the bar, though: it is empty. On a Mac, small icons sit there, and none of them belongs to an app you have started.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `SetFrontProcess` | Answers | Changes the front app, reports it to LaunchServices, and holds the activation event until the report returns (at most 250 ms). |
| `FindWindow` | Answers | Returns the front window at the given desktop point, its owner, and the point inside the window. |
| `GetWindowOwner` | Answers | Returns the connection that owns the window. |
| `GetWindowLevel` | Answers | Returns the window's level. |
| `GetWindowTransform` | Answers | Returns the transform from desktop coordinates to window coordinates. |

## What really happened

- Debugged on December 23, 2026, on Darling: four runs in under an hour and a half with the menu shut, and the fifth with it open.
- In these runs only Calculator used Apple's SkyLight. TextEdit still ran on an older SkyLight we had written ourselves, and that side did report to LaunchServices, so the missing report showed only for Calculator.
- Because Sugarplum's server runs as a Linux process outside Darling, it cannot call LaunchServices directly; our helper program makes that call.
- Getting Calculator's View menu to open alone had taken work too: before opening a menu, the app asks for the current Space and its type, and refusing that kept it shut.
- Holding the activation event back for up to 250 ms is our own design, and which activation event Apple's server sends when remains open.

## In the specification

- [`SetFrontProcess`](../reference/connections/processes.md#setfrontprocess)
- [`FindWindow`](../reference/events/hit-testing.md#findwindow)
- [`GetWindowTransform`](../reference/windows/geometry.md#getwindowtransform)
