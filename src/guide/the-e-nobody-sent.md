# The é nobody sent

Calculator is on the screen under Darling with its menu bar across the top. The mouse works, and clicking its buttons updates the display. Now you leave the mouse alone and press a key on your keyboard. Nothing moves. Linux tells your server which physical key went down, yet nothing in your server turns that press into an event Calculator can read.

You know which key went down, so who decides which letter that is?

## The table the app already sent

A keyboard event needs a **key code**: the number of a key's place on the keyboard, regardless of what is printed on the cap. The event format also has fields for the typed character. Filling them takes a **keyboard layout**: a table from key codes to characters.

Before writing a table of your own, you check what Calculator has already sent. While it was starting, it sent [`SetKeyTranslationTable`](../reference/events/keyboard.md#setkeytranslationtable), a one-way request carrying a keyboard layout in out-of-line memory (5,032 bytes in the Mac recordings). Your server had stored it without using it.

You wire your server to translate each press and release with that stored table, fill in the character fields, and push key-down and key-up events onto the event stream with a wakeup. You run Calculator under Darling and type `4 + 5 =`. The display shows `9`.

Digits prove little, because they sit in the same places on many keyboards, so you try letters. You start TextEdit under Darling instead of Calculator, tell your server that the keyboard is German, and type `qwertz y"`.

TextEdit shows `qwerty z@`.

Y and Z are swapped, and `"` turned into `@`. That is a US keyboard. Since your server translates the keys, your translation code looks like the obvious place to blame. You check it offline on a Mac against macOS's own translation function, across all 262 layouts installed there. Every single layout matches with no difference.

If the translation code is right, you look at the table instead. What does TextEdit's table hold for the ten keys from Q to P? It holds `qwertyuiop`. TextEdit itself gave you the US layout. Your server knew the keyboard was German, and the app did not.

```quiz
question = "Your server is set to German. TextEdit types US letters. Where is the mistake?"

[[choice]]
text = "In the server's translation."
why = "It did what the table says, and the table is a US one."

[[choice]]
text = "In the app's layout."
correct = true
why = "The app chooses its layout, uses it, and sends you a copy."

[[choice]]
text = "In the key numbers."
why = "They name places on the keyboard. They are the same in every country."
```

## The letter nobody put in the event

One shortcut looks tempting: ignore TextEdit's table, put the German characters straight into the key events from your own table, and be done.

A test on a Mac rules that out. There, a small program sent two keys to TextEdit: Option-E, then E. Option-E is a **dead key**: a key that types nothing yet and changes the next one. The Option-E event carried a string of one character, and the E event carried an empty string. Nobody had sent an `é`, yet TextEdit displayed `é`.

Watching TextEdit's own translation function on the Mac shows how it happened. When each event arrives, TextEdit translates the key code again with its own layout, and remembers the pending dead key itself. Changing the characters in the event cannot fix an app whose own layout is wrong.

The layout has to be right inside the app. On macOS, an app reads its layout from its preferences, so you write German there under Darling and run TextEdit again. It still shows `qwerty z@`.

You trace the read. Before reading that preference, the app asks the system twice whether it may read it. Darling says no both times, and the app quietly falls back to the US layout. That problem is Darling's, not the protocol's. You change those two answers to yes for this one preference.

You start TextEdit once more under Darling. Now the table it sends in `SetKeyTranslationTable` has `qwertzuiop`. You type `qwertz y"`, and TextEdit shows `qwertz y"`.

**The app decides which letter a key types. The server sends the key code, and characters too, but it takes those from a table the app gave it, and the app works out the text again for itself.**

You can type now, on the keyboard you have. Keys go to the app in front, and so far there was only one. You start Calculator next to TextEdit.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `SetKeyTranslationTable` | Keeps (one-way) | Keeps the table for the whole session and fills the character fields of key events from it. |

## What really happened

- Calculator showed `9` from typed keys on December 22, 2026, on Darling.
- The German text was wrong from December 24, when TextEdit first ran on Apple's SkyLight, and was fixed that night. Our own test for the German layout had passed on the wrong text, because it typed the keys and never checked the output; it checks now.
- The offline comparison with macOS's function across 262 layouts was done two days before the bug, so we never really suspected our translation; the chapter uses it as a plausible wrong turn.
- The cause was in Darling's sandbox answers, not in the protocol.
- What the characters in the event are used for when the app translates again is only partly known (AppKit does read some of them), and dead keys were not tried on our server.

## In the specification

- [`SetKeyTranslationTable`](../reference/events/keyboard.md#setkeytranslationtable)
- [Key characters](../appendix/evidence.md#key-characters)
- [Event stream](../reference/formats/events.md#event-stream)
