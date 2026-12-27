# Introduction

This book is about how the desktop of macOS works below its public frameworks: windows, input, menus, the Dock, and how apps start. Most of it is about WindowServer, the system process that manages the windows of all apps, and about the messages that apps exchange with it.

On macOS, graphical apps do not draw straight to the display or read keyboard and mouse hardware themselves. Instead, an app shows windows and receives input by sending Mach messages (macOS's kernel-level inter-process messages) to WindowServer. Inside the app, Apple's private framework SkyLight builds and sends those messages. Apple does not document this protocol. This book does. Its guide is for any programmer who wants to understand how macOS windows and input work under the hood. Its reference also has the details that somebody needs to build a compatible server or client.

The facts in this book come from recording a real WindowServer, reading Apple's SkyLight binary, and running that SkyLight against a server of our own. That work was done to build a compatible server for [Sugarplum](https://github.com/SugarplumProject/sugarplum), which runs the macOS UI on Linux using [Darling](https://www.darlinghq.org/). Everything here targets one specific release: macOS Big Sur 11.7.11 (build `20G1443`) on Intel (`x86_64`). Most observations come from one main recorded scenario on a single virtual machine with a 1280 by 800 display and no GPU, along with three other recordings covering menus, the Dock, and status items. Behavior and constants may differ on other macOS versions, other hardware, or with a GPU enabled. SkyLight's binary defines 660 routines, and most of them never appeared in the recordings. For most of those we know little more than a name and a size.

WindowServer is not the whole desktop. An app also depends on LaunchServices, on its preferences, on the frameworks in the shared cache and on a number of small services. The book covers those as far as we had to understand them.

## The whole picture

A Mac app like Calculator never talks to WindowServer directly. Its windows, buttons and menus come from AppKit and other Apple frameworks loaded into the same process. For windows and input, those frameworks do not send the messages themselves either. They call into SkyLight, another Apple framework inside the app.

SkyLight handles the client side of the protocol. When the app asks for a window, moves one, or checks the screen, SkyLight turns that work into Mach messages and sends them to WindowServer. WindowServer is a separate process. It receives those messages, keeps the list of windows, and wakes the app when there are events for it to fetch.

```mermaid
flowchart LR
    subgraph app["App process"]
        AppKit --> SkyLight
    end
    subgraph server["The guide replaces this"]
        WindowServer
    end
    SkyLight -->|requests| WindowServer
    WindowServer -->|replies and wakeups| SkyLight
```

The guide follows an attempt to replace the right-hand side of that picture, running Big Sur's Calculator and Apple's SkyLight on Linux under [Darling](https://www.darlinghq.org/), a layer that runs macOS programs there. Each chapter starts with what the app does next, and explains only what it takes to answer. By the end, Calculator is drawn on the screen, takes clicks and keys, and has a menu bar, next to other apps and the Dock.

Readers who already know how Mach ports work can start at chapter 3.

## How the book is arranged

The book has three parts. The guide explains how Mac apps and WindowServer work together, by following what goes wrong when you try to replace WindowServer. It is not a tutorial: you won't have a server at the end, but you will know what one has to do and why. It is meant to be read in order. From [chapter 14](guide/every-keyboard-is-american.md) on, the problems still show up in a window, but they start outside the server: in the app's own frameworks, or in another service. [The desktop](desktop/overview.md) is for looking up how the rest works, page by page. The [reference](reference/overview.md) is for looking up wire rules, data formats, and individual routines, and the [evidence appendix](appendix/evidence.md) collects the raw observations behind them. All parts use the same words, and [Terms](terms.md) explains each of them.

The guide is told as a story. You are a programmer writing a WindowServer from scratch, with Big Sur's Calculator (and Apple's own SkyLight inside it) on one side and nothing on the other. That programmer is imagined, and the order of events is arranged for teaching. The protocol behavior and the failures along the way are real. The behavior comes from the sources described below, and the failures were seen by running Apple's SkyLight, mostly inside Calculator, on Darling against Sugarplum's own server.

## How we know what we know

Because Apple publishes no specification, every claim here has a specific kind of backing. In the reference and in the part about the desktop, facts carry one of five marks (see [Marks and conventions](reference/reading.md)):

- 🍎: observed directly on the Big Sur virtual machine.
- 🔍: read from Apple's compiled SkyLight binary.
- 🧪: observed in one of our own runs on Darling.
- 💭: our conclusion, not directly verified, including any meaning taken only from a routine's name.
- 📖: stated in Apple's public headers.

In the guide we leave out the marks and say in plain words whenever something is inferred, unknown, or known only from Darling.
