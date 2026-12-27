# Every keyboard is American

Your server is far from complete, but TextEdit runs on it and takes keys. Chapter 10 passed quickly over one repair: the German keyboard in TextEdit. Go back to when it was still broken. An automated test has just reported success, because it never looks at the text that appears in the window. This time you look. You type the German keys for `qwertz y"`, and TextEdit prints `qwerty z@`. Every key lands in its American position instead.

The setting says German, so why does the app type American?

## The server only uses what the app sends

Your first instinct is to check the keyboard code in your server. Back in chapter 10, [The é nobody sent](the-e-nobody-sent.md), you saw that the server does not choose a keyboard layout on its own. Each app sends its own key translation table to the server, and the server maps keys through whatever table the app sent.

You open your server log to see which layout TextEdit sent when it started. The log reads `letters=qwertyuiop`. TextEdit itself sent the American table. Your server translated every key with that table. This time, the fault is outside your server.

That points to HIToolbox, the framework inside the app that loads the active keyboard layout. HIToolbox reads its settings from a file for the domain `com.apple.HIToolbox`. Settings stored this way are **preferences**: an app's or a framework's stored settings, one file for each domain. Inside `com.apple.HIToolbox`, the layout appears as the only enabled input source, or as the first entry in `AppleInputSourceHistory`, with keys for its input source kind, its numeric layout ID, and its layout name. You write the German layout into `com.apple.HIToolbox` and start TextEdit again under Darling.

You type the same keys. TextEdit still prints `qwerty z@`.

## A refusal nobody reports

In earlier chapters, a broken path often showed up in your server log as a refusal or an error. Here, your server log is clean, and TextEdit prints no warning and does not crash. It simply ignores the file you wrote and uses the American layout.

You open HIToolbox's binary and read the code that fetches `com.apple.HIToolbox`. Before HIToolbox reads anything, it asks the system whether this process is allowed to read user preferences for that domain. That question is a **sandbox check**: a question to the system asking whether this process may do that. Specifically, HIToolbox calls `sandbox_check` for `user-preference-read` on `com.apple.HIToolbox`. When that call is refused, HIToolbox skips reading the preference file itself and tries an XPC service instead.

You trace `sandbox_check` under Darling. Darling refuses the call. That refusal is Darling's behavior, not a rule of macOS.

One refusal looks like one fix. You allow `sandbox_check` for `user-preference-read` on `com.apple.HIToolbox`, launch TextEdit again under Darling, and check your server log to see which layout arrives.

The log still shows `letters=qwertyuiop`, where you expected `qwertzuiop`. Nothing changed.

```quiz
question = "You allowed the question that was refused, and nothing changed. What now?"

[[choice]]
text = "The preferences file is wrong."
why = "It is the same file that works at the end."

[[choice]]
text = "Somebody asks a second time."
correct = true
why = "The framework that opens the file asks for itself."

[[choice]]
text = "The server uses its own layout."
why = "The server only uses what the app sends, and the app sent the American one."
```

## The second gate inside CoreFoundation

You trace further past HIToolbox's own check. Once `sandbox_check` lets HIToolbox continue, HIToolbox hands the lookup to CoreFoundation. Under Darling, access to the preferences daemon `cfprefsd` is also refused, and when that happens CoreFoundation switches to reading preference files directly inside the app process.

Before CoreFoundation opens the file on disk, it asks the system the same question for itself: may this process perform `user-preference-read`? This time it calls `sandbox_check_by_audit_token` instead of `sandbox_check`. You watch what Darling returns for that second call. Darling refuses it too. HIToolbox stepped through the first gate you opened, only for CoreFoundation to meet a second locked door right behind it. HIToolbox gets no setting, and falls back to the US layout without a word.

Darling refuses `user-preference-read` for the other domains TextEdit asks about as well, including its own. Even so, you do not open the gate for every domain at once. You allow both `sandbox_check` and `sandbox_check_by_audit_token` for `user-preference-read`, and only for `com.apple.HIToolbox`. Keeping the yes this narrow matters. CoreFoundation reads preference files directly only because another question, whether the app may reach `cfprefsd`, is still refused. A yes to every question would end that.

You launch TextEdit again under Darling and type the German keys. TextEdit prints `qwertz y"`.

**An app can be refused without anybody telling you. When a setting has no effect, look for who was asked before it was read, and do not stop at the first one.**

That much is macOS and not Darling: the layout is a setting, the frameworks inside the app read it, and both of them ask the sandbox first. Only the refusals are Darling's.

German keys now print German letters in TextEdit, and your server did not change a line. Typing into TextEdit assumes a document window is there to take the keys, though, and on the next run that window never appears.

## What really happened

- Debugged on December 24, 2026, under Darling (issue 142), after an earlier keyboard test had passed without inspecting the text in TextEdit.
- The real order differed from this chapter: the first trial allowed both sandbox checks and worked, and its log was cut short, so we thought only one call had mattered. When we wrote the permanent fix with only `sandbox_check`, it failed (`letters=qwertyuiop expected=qwertzuiop`) and exposed `sandbox_check_by_audit_token`.
- Darling's refusal of `user-preference-read` is Darling's behavior (`sandbox_check` can return `ENOSYS` and Apple's profiles do not apply); we have not checked these two calls on a Mac.
- Our library says yes to this one question, for `com.apple.HIToolbox` only, and passes every other question on. Darling also refuses `user-preference-read` for `com.apple.TextEdit` and `kCFPreferencesAnyApplication`, and we do not yet know what else apps miss because of that.
- Our server's log did not show the letters of the layout until the fix. We added that line with it.

## In the reference

- [Preferences](../desktop/preferences.md)
- [Darling](../appendix/darling.md)
