# Surfaces

A surface is a layer of a window that shows something of its own, such as what CoreAnimation draws in a context. Dock draws all of its windows with one. [mac] The [internals note](https://github.com/SugarplumProject/macos-internals/blob/main/skylight-windows.md) has the client's side.

## AddSurface

{{routine AddSurface}}

> **Our server:** stored. Its numbers start at 1 and are never used twice. A window has at most 64 surfaces, and one more gets 1000. The server draws no surface.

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

> **Our server:** stored.

## SetSurfaceResolution

{{routine SetSurfaceResolution}}

> **Our server:** stored. No effect: the readback library draws a surface at its window's resolution.
