# Only the last letter counts

TextEdit now types in German and opens a fresh document on every launch. You save a file from TextEdit, then open its open panel to load that file back. The panel shows the folder, and your newly saved file sits right there in the list. Instead of scrolling to click it, you type the file's name on the keyboard to jump to it, as you can in an open panel on a Mac. You finish typing the name and wait for the selection to land on your file. It is not selected.

You type a file's name in the open panel, so why is it never found?

## The grey filename

Your first guess is about the letters themselves: perhaps every key you press is starting a brand-new search instead of adding to the letters already typed, leaving only the last letter to count. That would match what you see, yet you have no proof of it.

Before you test that idea, you look more closely at the picture of the open panel. Your saved file is in the list, and its name is drawn in pale grey instead of black. In an open panel, a grey name usually means that the app will not open the file. A grey file surely cannot be selected. You drop your guess about the typing and follow the grey name instead.

You read the code in AppKit and FinderKit that decides which rows look grey. AppKit checks each file against the app's allowed formats using its type identifier, or UTI. TextEdit's list of allowed formats holds only type identifiers, so any file whose type is not known yet counts as not allowed. When FinderKit draws a row in the file list, it asks only for a type identifier that is already cached. That first question starts the lookup in the background and gets nothing right away, so FinderKit draws the row grey. The row then keeps that grey state until something configures it again, such as a change message for the file; redrawing the row is not enough.

That looks like a complete explanation, until you try the same steps on a Mac. You save a file in a folder the app has already listed, and open the open panel right after. On a Mac too, a file saved a moment ago can show up grey in the list. Yet on a Mac, typing the name still selects that grey file, and the Open button turns on, even while the name stays pale.

```quiz
question = "On a Mac the grey file can be selected. What does that say about yours?"

[[choice]]
text = "Grey is not what stops it."
correct = true
why = "A grey row can still be selected, so the pale text is not blocking the search."

[[choice]]
text = "Your panel is a different one."
why = "It is Apple's own panel, from the same system."

[[choice]]
text = "The file is damaged."
why = "It opens once it is found."
```

## Zero seconds for the next letter

That sends you back to your first guess about the letters. When you type a filename in the open panel, FinderKit has to decide whether the next keystroke continues the same search or starts a new one. You read FinderKit and HIToolbox to find how long the gap between two letters may be.

Letters typed within twice a single system timing belong to one search. That timing is the **key repeat delay**: how long a key is held before it repeats. FinderKit gets the key repeat delay from HIToolbox, and HIToolbox asks the keyboard's HID driver once in each process.

You check what that driver call returns under Darling. Darling has no HID event driver. Instead of returning an error, the query returns `0`. On a Mac, the driver's default key repeat delay is `0.5` seconds, which gives you a full second between letters before the panel resets its search. Under Darling, twice `0` is still `0`. Every letter arrives after the allowed gap has already run out, so every single letter starts a new search from scratch. Only a file whose name begins with the last letter you pressed can ever match.

The missing driver is Darling's gap, not your server's. You answer the driver query with a Mac's default of half a second (`0.5` seconds) and run TextEdit again under Darling. You save the file, open the open panel, and type its name. This time the panel finds the file, selects it, and TextEdit opens it.

**Zero is an answer too. A missing device did not fail; it said there was no time at all.**

The rule is macOS: how long you may pause between two letters depends on the key repeat delay. Only the zero is Darling's.

TextEdit can now save a file and find it again by typing its name in the open panel. Look closely at the save panel's Save button, though, or at an alert in Finder: the one button that ought to be blue has no color at all.

## What really happened

- Debugged on December 27, 2026, under Darling. Run `c5` did not find the file. Run `k1` did, with the delay set to half a second, and so did the final `textedit-windows` run.
- A second person spotted the grey filename in the picture one minute after the initial guess about per-letter searches, which sent the investigation down the UTI caching path.
- On real macOS Big Sur, one of two newly saved files stayed grey for the 5 seconds we watched, and typing its name still selected it and turned the Open button on. We did not go on to open it there. Under Darling the newly saved file was grey every time, and it opened.
- The missing HID event driver is Darling's gap: `NXOpenEventStatus` returns `0`, making the key repeat delay, repeat interval, and double-click time all `0` (on a Mac their defaults are `0.5` s, `0.083` s, and `0.5` s).

## In the reference

- [Which files the open panel greys out](../desktop/save-and-open-panels.md#which-files-the-open-panel-greys-out)
- [Selecting a file by typing its name](../desktop/save-and-open-panels.md#selecting-a-file-by-typing-its-name)
- [Darling](../appendix/darling.md)
