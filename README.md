# adamsville-native

Native rewrite of Surviving Adamsville. One repo, four environments, each
with its own entry point. The shared resources live in the separate
`adamsville-resources` repo, mounted here as a git submodule at `resources/`
(see `.gitmodules`) so every environment reads the same single copy.

## Layout

- `android/` — Android app. Entry point:
  `app/src/main/java/com/arnoldata/adamsville/android/MainActivity.*`
  (native APK, never a WebView wrapper).
- `windows/` — Windows desktop build. Entry point: `windows` `Main.*` under `src/`.
- `linux/` — Linux dev/desktop build. Entry point: `linux` `Main.*` under `src/`.
- `web/` — web portal. Entry point: the portal `index` / main under `portal/`.
- `shared/` — engine-agnostic code every environment uses. Nothing
  engine-specific is allowed in here. Empty until the engine/language call.
- `tools/` — conversion pipeline and the inventory gate.
- `resources/` — submodule mount point for `adamsville-resources` (read-only here).

## What waits on the engine decision

The language/extension of each entry point (Java vs Kotlin vs C#) and
everything under `shared/` and each environment's `src/`. The tree itself
does not change with the engine — libGDX and jMonkeyEngine both fit this layout.

## Resources

At build time each environment reads from `../resources/` (the submodule).
A build pins the resource versions it ships with, from
`resources/resources-manifest.json`.
