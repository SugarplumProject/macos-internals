# Exam

Twenty questions about the whole guide. The quizzes in the chapters were about the story itself. These put you in new situations, where you need what the story taught.

You have one try for each question. Your first answer counts, and then you see the right one and why. If you open the answer first, the question counts as wrong. At the end you get your score, and the chapters that are worth another look. Nothing is stored or sent, and you can start again at any time by loading the page again.

The bytes here are made up for the exam. They follow the same rules as the recorded ones.

```exam
chapter = "the-app-that-says-nothing.md"
question = "You start another app. Your server gets no message from it, but your small client still connects without trouble. What do you do first?"

[[choice]]
text = "Check the name your server is registered under."
why = "The small client found your server under that name, so the name is right."

[[choice]]
text = "Look at what the app's main thread is waiting for."
correct = true
why = "The app may be stuck on another service, before it ever looks for yours."

[[choice]]
text = "Send the app a message to wake it."
why = "You have no port to send it to. The app hands you one only when it connects."
```

```exam
chapter = "twenty-four-bytes.md"
question = "A message in a recording has the id `29900`. Apple's table has no routine with that number. Which message is it?"

[[choice]]
text = "The answer to request `29800`."
correct = true
why = "A reply has the request's id plus 100."

[[choice]]
text = "The answer to request `29900`."
why = "That answer would have the id `30000`."

[[choice]]
text = "A wakeup."
why = "A wakeup has the id `0`."
```

```exam
chapter = "twenty-four-bytes.md"
question = "Your log says the session port is `0x1103`. The client's log says it is `0x2407`. Both write down the number they really use, and the client's requests reach you. What is wrong?"

[[choice]]
text = "The client is talking to another server."
why = "Its requests reach you, so it has the right port. The numbers don't have to match."

[[choice]]
text = "Your reply had the wrong number in it."
why = "The kernel replaces your number with one of the client's own."

[[choice]]
text = "Nothing."
correct = true
why = "Each process has its own number for the same port."
```

```exam
chapter = "say-no-but-say-something.md"
question = "A message names a reply port. You don't know the routine, and the Mac recording never shows a reply to it. What do you send?"

[[choice]]
text = "Nothing, like Apple's server."
why = "The recording can miss a reply. The app is waiting for one."

[[choice]]
text = "A refusal."
correct = true
why = "The message names a reply port, so something has to go there. A refusal is often enough."

[[choice]]
text = "Nothing yet. First you find out what it does."
why = "Meanwhile the app waits. You can refuse now and find out later."
```

```exam
chapter = "asked-sixteen-times.md"
question = "Calculator has the display state with seed `8`. Now TextEdit starts and asks with seed `0`. Nothing has changed since. What does it get?"

[[choice]]
text = "The full display state."
correct = true
why = "The seed says what this client has, and `0` means that it has none."

[[choice]]
text = "An empty reply, because nothing has changed."
why = "TextEdit would keep what it has, and it has nothing."

[[choice]]
text = "A refusal, because `0` is not the current seed."
why = "`0` is no mistake. It is how a client without a state asks for one."
```

```exam
chapter = "a-request-that-should-not-have-come.md"
question = "You refuse a request, and the app quits. You search every Mac recording for that request and find none. What do you do next?"

[[choice]]
text = "Accept it, and send zeros."
why = "The app might go on, but with an answer that means nothing."

[[choice]]
text = "Refuse it with another error code."
why = "The app would still not get what it asked for."

[[choice]]
text = "Find out what went differently before it."
correct = true
why = "No recorded app ever asked. Something earlier probably went another way on your server."
```

```exam
chapter = "a-window-nobody-can-see.md"
question = "A window is at `(300, 200)`. Then `ShapeWindow` arrives with one rectangle: 400 by 300, starting at `(0, 0)`. Where on the desktop is the window's bottom right corner?"

[[choice]]
text = "At `(400, 300)`."
why = "That is the corner in window coordinates."

[[choice]]
text = "At `(700, 500)`."
correct = true
why = "The shape changes the size. The window stays at `(300, 200)`."

[[choice]]
text = "Nowhere yet. The window needs a new place."
why = "It keeps the place it had."
```

```exam
chapter = "a-window-nobody-can-see.md"
question = "These are the last 16 bytes of a `MoveWindowOnMatchingDisplayChangedSeed`. A moment ago a display was added, and that seed in your display state went from `4` to `5`. What do you do?"
code = """
6c 00 00 00  96 00 00 00  28 00 00 00  04 00 00 00
"""

[[choice]]
text = "Move window `108` to `(150, 40)`."
why = "You read the numbers right, but not the last one: the app still thinks of the old displays."

[[choice]]
text = "Move the window, then send the app the new seed."
why = "The place was worked out for displays that have changed."

[[choice]]
text = "Leave the window where it is."
correct = true
why = "The last number is `4`, so the move was meant for the old arrangement."
```

```exam
chapter = "a-knock-with-no-message.md"
question = "You have answered every request so far. The user clicks. You put the event in the app's queue, and the app never fetches it. What did you forget?"

[[choice]]
text = "The wakeup."
correct = true
why = "The app doesn't look by itself. It comes when you knock on its event port."

[[choice]]
text = "A reply to the app's last request."
why = "You have answered them all, so the app isn't waiting for one."

[[choice]]
text = "The place of the click."
why = "The app would have to fetch the event before it could miss anything in it."
```

```exam
chapter = "a-knock-with-no-message.md"
question = "Two fields of a click: field 56 is the pointer on the desktop, and field 57 is the pointer in the window. Where on the desktop is the window's top left corner?"
code = """
38 c0 02 00  43 96 00 00  43 48 00 00
39 c0 02 00  42 c8 00 00  42 48 00 00
"""

[[choice]]
text = "At `(200, 150)`."
correct = true
why = "The floats are big-endian: `(300, 200)` on the desktop and `(100, 50)` in the window. The rest is subtraction."

[[choice]]
text = "At `(300, 200)`."
why = "That is the pointer, not the window."

[[choice]]
text = "Close to `(0, 0)`. All four numbers are almost zero."
why = "They are if you read them as little-endian. The floats in an event are big-endian."
```

```exam
chapter = "the-missing-second.md"
question = "You signal the semaphore of every `ReenableUpdateForConnectionSync`, and Calculator is quick. But the longer it runs, the more rights your server holds. Why?"

[[choice]]
text = "You signal too early."
why = "That changes when the app goes on, not what you hold."

[[choice]]
text = "The app never takes its semaphore back."
why = "It can't take your rights back. A right that came with a message belongs to you."

[[choice]]
text = "You don't release the rights."
correct = true
why = "Signaling doesn't use a right up. You have to release it as well."
```

```exam
chapter = "the-bar-that-wasnt-there.md"
question = "The app in front has drawn six menu bar windows, `101` to `106`. Then it sends `SetMenuBars`, and its entry for the bar starts with these 16 bytes. Which window do you draw into the bar?"
code = """
69 00 00 00  00 00 00 00  00 00 00 00  66 00 00 00
"""

[[choice]]
text = "Window `102`."
why = "It is named fourth. That is the picture for a bar that is not active."

[[choice]]
text = "Window `106`, the last one it drew."
why = "The message doesn't name it, and the order of drawing says nothing."

[[choice]]
text = "Window `105`."
correct = true
why = "It is named first, `0x69`, so it holds the titles for the active bar."
```

```exam
chapter = "the-e-nobody-sent.md"
question = "A key types the wrong letter. You put the right character into the event yourself, and TextEdit still shows the wrong one. Why?"

[[choice]]
text = "Your server still uses the table that TextEdit sent."
why = "It uses the table only to fill in the character, and this time you did that yourself."

[[choice]]
text = "TextEdit works out the letter again by itself."
correct = true
why = "It uses the key code and its own keyboard layout. If the layout is wrong, so is the letter."

[[choice]]
text = "TextEdit reads the character as big-endian."
why = "Only the floats in an event are big-endian. The characters are not."
```

```exam
chapter = "two-apps.md"
question = "The user clicks another app's window. You tell that app at once that it is active, and your report to LaunchServices is still on its way. What can go wrong?"

[[choice]]
text = "Nothing. Your server decides who is in front."
why = "It does, but the app doesn't ask your server."

[[choice]]
text = "The app refuses the event."
why = "An event comes in a reply, and an app doesn't answer a reply."

[[choice]]
text = "The app's menu may stay shut when you click it."
correct = true
why = "It asks LaunchServices whether it is in front. If it still hears no, it takes the click for one on somebody else's window."
```

```exam
chapter = "the-menu-that-closed-itself.md"
question = "An app acts as if the pointer were in the top left corner of the screen. Your log shows no request about the pointer, and you refused nothing. Where do you look?"

[[choice]]
text = "In the shared pages."
correct = true
why = "The app can read the pointer's position there, and that sends no message."

[[choice]]
text = "In the app. Your server did nothing wrong."
why = "A page you left full of zeros says `(0, 0)`. That is an answer too."

[[choice]]
text = "In the recording, for a request you missed."
why = "There is none to miss. Reading memory leaves no trace in the messages."
```

```exam
chapter = "the-dock-gives-up.md"
question = "The Dock is the universal owner. Now another program asks for the same right. What does Apple's server do?"

[[choice]]
text = "It takes the right away from the Dock."
why = "The one who has it keeps it."

[[choice]]
text = "It refuses."
correct = true
why = "There is one universal owner in a session."

[[choice]]
text = "It lets both have it."
why = "Only one connection can have it at a time."
```

```exam
chapter = "every-keyboard-is-american.md"
question = "Under Darling, you are tired of refused settings, so you answer yes to every sandbox question an app asks. What can go wrong?"

[[choice]]
text = "Nothing. More is allowed than before."
why = "One of the refusals was useful."

[[choice]]
text = "CoreFoundation may stop reading the settings from their files."
correct = true
why = "It reads them directly only because the way to `cfprefsd` is refused."

[[choice]]
text = "HIToolbox falls back to the US layout, because it was refused."
why = "With a yes to everything, nobody refuses it."
```

```exam
chapter = "the-window-that-never-came-back.md"
question = "An app shows its menu bar and no window, and your log has no request for one. You started it the same way yesterday, in a new home folder, and the window came. Where do you look first?"

[[choice]]
text = "In the code of your server that makes windows."
why = "Nobody asked it for a window."

[[choice]]
text = "At the launch event."
why = "You started the app the same way both times, so that is not the difference."

[[choice]]
text = "At what yesterday's run left in the home folder."
correct = true
why = "That is what changed. AppKit turns to the old windows before it opens a new document."
```

```exam
chapter = "only-the-last-letter-counts.md"
question = "The key repeat delay is a quarter of a second. In an open panel, you type two letters 0.4 seconds apart. What does the panel do?"

[[choice]]
text = "It searches for both letters together."
correct = true
why = "The limit is twice the delay, so half a second, and you were faster."

[[choice]]
text = "It starts a new search with the second letter."
why = "It would if the limit were the delay itself. It is twice as long."

[[choice]]
text = "It ignores the second letter."
why = "Even a letter that comes too late is not lost. It starts a new search."
```

```exam
chapter = "the-white-button.md"
question = "A default button has no color while its app is in front. When the app is behind another, the button is a normal grey. Where do you look first?"

[[choice]]
text = "In how your server puts the window on the screen."
why = "It shows the grey button in the same way."

[[choice]]
text = "In what computes the color inside the app."
correct = true
why = "The grey button is a finished picture. The active one needs a kernel, and something that compiles and runs it."

[[choice]]
text = "In whether the app knows that it is in front."
why = "It does. That is when the button loses its color."
```
