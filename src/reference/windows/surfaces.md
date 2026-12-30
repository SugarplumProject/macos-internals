# Surfaces

A surface is a layer of a window that shows something of its own, such as what CoreAnimation draws in a context. Dock draws all of its windows with one. [mac] A context can also fill a whole window, without a surface, as in most apps. [Layers and drawing](../../desktop/layers.md#layer-contexts-and-surfaces) has the client's side.

## SetWindowLayerContext

{{routine SetWindowLayerContext}}

> **Our server:** stored with the window, whatever its type. It tells our render server what the window shows, its size and its scale, and shows the frames that come back. The render server is a program of its own, which `--render-server PROGRAM` names. Without it no window with layers has a picture, and if it stops, our server ends the session.

## AddSurface

{{routine AddSurface}}

> **Our server:** stored. Its numbers start at 1 and are never used twice. A window has at most 64 surfaces, and one more gets 1000. Our render server draws the surfaces that are ordered in and bound to a context, over the window's own context. It draws no surface that shows a window or a display.

## RemoveSurface

{{routine RemoveSurface}}

> **Our server:** stored.

## RemoveAllSurfaces

{{routine RemoveAllSurfaces}}

> **Our server:** stored.

## BindSurface

{{routine BindSurface}}

> **Our server:** stored, with the statuses above, except that it takes any display, any context and a window of any type.

## OrderSurface

{{routine OrderSurface}}

> **Our server:** stored.

## ShapeSurfaceInline

{{routine ShapeSurfaceInline}}

> **Our server:** stored, without the shape: the surface fills its bounds.

## SetSurfaceOpacity

{{routine SetSurfaceOpacity}}

> **Our server:** stored. No effect: a surface is always blended with what is below it.

## SetSurfaceResolution

{{routine SetSurfaceResolution}}

> **Apps:** Dock sends it to our server on a display with a scale of 2. [run]

> **Our server:** stored. No effect: a surface is drawn at its window's resolution.
