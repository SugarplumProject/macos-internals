# The window that never came back

You start TextEdit under Darling for a fresh test. It connects to your server, creates the windows for its menu bar, and draws its titles across the top of the screen. Then everything stops. No document window appears on the desktop. You check your server log and find nothing that explains it. You inspect the TextEdit process itself: it has not crashed, and it is not stuck waiting on a lock or a daemon. It sits quietly in its run loop, waiting for input that has no window to land in.

TextEdit starts, draws its menu bar, and waits, so where is its document?

## The event nobody sent

Something is different about how you started TextEdit compared with how a Mac starts it. On a Mac, when LaunchServices starts an app, the launching side sends the new process a first Apple event, `aevt/oapp`. That message is the **launch event**: the first Apple event an app gets.

You inspect LaunchServices and AppKit to see what depends on that message. LaunchServices has a routine that sends the initial `aevt/oapp` event when it launches an app. Inside AppKit, the code that opens an untitled document runs from that open event. When you start TextEdit directly from a shell under Darling, there is no launching side to send it one.

That looks like a solid suspect, and earlier runs back it up. Earlier under Darling, an app started from a shell had not even run its finish-launching callback until it received its own `aevt/oapp` event. Here is a real missing piece of macOS startup, and AppKit's untitled-document code really runs from it. If TextEdit is simply sitting in its run loop waiting for that event, delivering `aevt/oapp` should make the document appear at once.

You send the `aevt/oapp` event to TextEdit yourself and launch it again under Darling. TextEdit connects, draws its menu bar, receives your event, and settles back into its run loop. There is still no document window.

```quiz
question = "The event arrives, and there is still no window. What is different from a first start?"

[[choice]]
text = "The event is broken."
why = "The document will open later without any event at all."

[[choice]]
text = "This app has been started before."
correct = true
why = "An earlier run left window state on disk, and AppKit tries to reopen it before making a new document."

[[choice]]
text = "The server refused the window."
why = "Your server was never asked for one."
```

## Waiting for yesterday's windows

You return to AppKit's binary and read past the start of the open event. Opening an untitled document is not the first step. Before creating a new document, AppKit checks for windows left over from an earlier run, recorded in **saved state**: what AppKit writes down about an app's windows, to open them again. AppKit begins restoring those saved windows first, and opens a fresh untitled document only from the completion of that restore step.

If that restore step goes wrong, AppKit never reaches the code that asks your server for a document window. TextEdit does not crash and prints no error. It simply keeps its menu bar on screen and waits in its run loop.

You check the user's home folder under Darling. Sitting there from an earlier run is a directory named `com.apple.TextEdit.savedState`. On a clean first launch that folder does not exist, so AppKit has nothing to restore. On a second launch, the folder from the earlier run is waiting on disk.

You move `com.apple.TextEdit.savedState` out of the way and start TextEdit again. An untitled document window opens on the desktop. One good launch can be luck, so you test it across repeated runs. With the saved state folder in place, TextEdit opened a document 0 times out of 2. With the folder moved away, it opens its document 5 times out of 5.

That leaves one check to make. Earlier, you added code to send TextEdit its own `aevt/oapp` launch event, and now you do not know whether that event is still doing any work. You take your launch event back out and launch TextEdit directly again, still without the saved state folder. The untitled document still opens. Running on Apple's SkyLight, TextEdit opens its document both with and without the launch event from you. The missing launch event was real, yet it was not what kept the window away. What goes wrong with the old state is not known yet: the restore step may never finish, or it may finish and leave TextEdit with no windows. Moving the folder away avoids it without touching the event path at all.

**An app does not start from nothing. It starts from what its last run left behind.**

That order is macOS: AppKit turns to the old windows first, and to a new document after them. That something goes wrong on the way, we have seen only under Darling.

TextEdit now opens a fresh document every time you start it, ready for typing and saving. Once you save a file and try to pick it back out of the open panel, though, another quiet failure waits.

## What really happened

- Debugged on December 24, 2026, under Darling some hours before the keyboard problem of the last chapter: `explore1` (no window), `explore2` (still no window, with `aevt/oapp` sent), `explore3` (a window, with the folder moved away and the event still sent), and `explore4` to `explore7` (a window, without the folder and without the event).
- We did not look inside the restore step, so what the old state does to it is not known. Neither is how the new document opens when nobody outside the app sends the event. Our runner now removes `com.apple.TextEdit.savedState` before each start.
- The figures 0 of 2 and 5 of 5 are these seven runs. The logs of six are saved, and `explore4` is known only from our session notes. Only the first of the five good runs had the event, so it was taken out earlier than in the story.
- Earlier under Darling, before switching to Apple's SkyLight, sending `aevt/oapp` really had been needed to trigger `applicationDidFinishLaunching:` when starting from a shell, which made the missing launch event a plausible first suspect.

## In the reference

- [Launch events](../desktop/starting-an-app.md#launch-events)
- [Darling](../appendix/darling.md)
