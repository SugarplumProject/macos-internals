# The white button

An alert opens in Finder under Darling. The window border is right, the text is crisp, and the secondary buttons look normal. Only the default button is wrong. While Finder is the front app, that primary button has no color fill at all, leaving only its white text where the blue button belongs. Click another app so Finder moves behind it, and the button turns a normal inactive grey. Click Finder back to the front, and the color disappears again.

Every button is right except the one that matters, so why has it no color?

## A picture for grey, a program for blue

Drawing works across the rest of the desktop, and even this button draws fine the moment Finder moves to the background. Your server receives the alert's layer either way, so something inside the app draws the active default button through a different path from the controls that look right.

You inspect CoreUI, the framework that supplies standard controls, to see how the two forms differ. An inactive button is already a finished picture, ready to paint straight onto the layer. The active default button is not a finished picture. Instead, CoreUI hands CoreImage a grey mask and a list of effects to tint it with the **accent color**: the highlight color macOS uses for active controls such as the default button. When CoreImage has no device to render on, it produces no fill at all, and only the button's white text is left, while the inactive picture still draws without touching CoreImage.

CoreImage does not run those effects through fixed drawing code. It turns the list of effects into a **kernel**: a small program that computes pixels. On a Mac with a graphics card, CoreImage runs that kernel on the GPU. Under Darling, there is no graphics card for CoreImage to use, so it looks for OpenCL's CPU engine to run the kernel on the processor instead. That engine was missing from your setup. You add OpenCL's CPU engine and start Finder again.

The alert opens. The default button is still not blue. This time, though, a line appears in the log: `clBuildProgram failed`. Having the OpenCL CPU engine is not enough, because CoreImage compiles its kernels at run time before the processor can run them.

You trace who compiles OpenCL kernels on macOS. The client library does not compile them inside the app. It sends them to a daemon named `CVMServer`, which compiles them with Apple's own copy of LLVM. Under this Darling, `CVMServer` cannot run: it requires memory shared over XPC, and Darling lacks XPC shared memory. Without a graphics card you need OpenCL on the CPU, OpenCL on the CPU needs a compiler, and the compiler daemon cannot run.

```quiz
question = "The compiler's daemon cannot run. Where does macOS itself compile kernels for the processor without it?"

[[choice]]
text = "In the installer."
correct = true
why = "During installation the daemon is not running, and Apple's client compiles inside the app instead."

[[choice]]
text = "On a Mac with a graphics card."
why = "There the kernels run on the card, not on the processor, and you have no card here."

[[choice]]
text = "Nowhere."
why = "Apple's own client library can do it, in one place."
```

## Compiling inside the app

You read Apple's OpenCL client library to see what it does when running inside the macOS installer, without `CVMServer`. Instead of sending kernels to a daemon, the client loads a different variant of its library that runs Apple's LLVM compiler directly inside the app process, with no daemon and no XPC shared memory required. It switches to that in-process compiler when two environment variables are set.

The easy move would be to set both environment variables for the entire Finder process and be done with it. Before doing that, you check what else knows them. About 50 frameworks contain the name of the first variable, which marks the installer environment. Setting it for the whole process would tell all of them that Finder runs in the installer.

You take a narrower route instead. Rather than setting the two variables in Finder's environment, you hide them from the rest of the process and expose them only to the libraries that take part in compiling OpenCL kernels.

You start Finder again under Darling and open the alert. While Finder is in front, the default button is blue. Click another app, and the button turns grey.

**A color can be a program. What looks like drawing can depend on a compiler, and that compiler on a service nobody has started.**

That the blue has to be computed is macOS. That the compiler's daemon could not run was Darling's.

Finder's alerts now paint their active buttons in blue, and TextEdit's Save button gets its color back the same way. Your server needed no change for it. In all four of these chapters, you saw the problem in a window, and the cause was somewhere else: in a question the app's frameworks asked, in a folder from the last run, in a missing driver, and in a missing compiler.

Time to look at what all of this has shown, and at what is still missing.

## What really happened

- Debugged on December 27, 2026, under Darling, on TextEdit's Save button, which was missing its color for the same reason. The Finder alert (issue 144) was only checked at the end, in `final-dock-launch`.
- In our trials both variables were set for all of TextEdit, and its Save button turned blue. Only then did we count who else reads them, and narrow it.
- Missing XPC shared memory is Darling's gap. That `CVMServer` cannot run without it is what we read in the daemon. We did not try to run it then. Darling has had it since December 2026, and in January 2027 the daemon ran, once two more calls that Darling lacks were answered for it. It replaced the compiling in the app.
- The two environment variables are `__OSINSTALL_ENVIRONMENT` and `__FORCE_BASESYSTEM_MONO`, which make the client load `libCoreVMClient.mono.dylib` and compile with Apple's LLVM 3.2 (`libLLVMContainer.dylib`). About 50 frameworks contain the name `__OSINSTALL_ENVIRONMENT`, so our library (`software_opencl.c`, since removed) exposed them only to the participating libraries.
- Once OpenCL's CPU engine was present, `iconservicesagent` found it too and needed a compiler too, or its document icons came out blank.

## In the reference

- [Accent-colored controls](../desktop/layers.md#accent-colored-controls)
- [Darling](../appendix/darling.md)
