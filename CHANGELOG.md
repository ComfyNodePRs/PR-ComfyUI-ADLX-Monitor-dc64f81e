# Changelog

### v1.2.1 — 2026-10-04

#### 🔧 Improvements

- **Platform-aware dependency bootstrap**: Automatic dependency installation now follows the active platform instead of assuming a Windows runtime.
- **Windows auto-install path**: The plugin now auto-installs `psutil` and `ADLXPybind` only when running on Windows.
- **Linux manual backend policy**: Linux AMD telemetry backends such as `amdsmi` and `rocm_smi_lib` are now explicitly treated as manual environment dependencies instead of being auto-installed.
- **ADLX import consistency**: Unified the ADLX module import checks so dependency validation and provider startup use the same `ADLXPybind` module name.

### v1.2.0 — 2026-09-16

#### ✨ New Features

- **Drag-to-dock chip**: The chip is now always draggable via its handle (`⋮⋮`) — no more `UI Mode` setting. Drag it out of the top bar to float it anywhere on the canvas, drag it back near the top bar to re-dock. Docked/floating state and position are persisted and restored on reload.
- **Bottom-bar avoidance**: While floating, the chip tracks the ComfyUI bottom status bar and nudges itself upward so it's never hidden behind it.
- **Drag and drop demo**: Added `Screenshot.gif` showing the new dock/undock interaction.

#### 🔧 Improvements

- Removed the old `UI Mode` settings toggle (`Top Bar` / `Floating Overlay`) in favor of direct drag interaction — one less setting, more discoverable behavior.

#### 🐛 Bug Fixes

- **Panel positioning**: Improved floating panel positioning relative to the monitoring chip and viewport boundaries.
- **Docking behavior**: Improved chip drag, docking and undocking behavior across different ComfyUI layouts.
- **UI state handling**: Fixed several issues related to chip positioning and UI lifecycle during mounting and remounting.

### v1.1.0 — 2026-05-09

#### ✨ Fork Release

- **ADLX fork identity**: Renamed the runtime asset/server prefixes from `xpu_*` to `adlx_*` so the fork's file and UI surface match its AMD-first scope.
- **AMD-only provider selection**: Removed Intel/NVIDIA provider modes from the active runtime path and made unsupported environments surface an explicit AMD configuration error.
- **Metadata cleanup**: Updated package metadata and frontend versioning for the first AMD-focused fork release.

#### ✨ New Features

- **Floating Overlay mode**: Added a new `UI Mode` setting (`Top Bar (new menu)` / `Floating Overlay`). In overlay mode the chip detaches from the top bar and becomes a draggable pill that floats over the canvas — works with both old and new ComfyUI menu systems. Position is persisted in `localStorage` and restored on reload.
- **Anchor-aware panel positioning**: When the panel is opened from the floating chip, it automatically appears above or below the chip depending on its position on screen.

#### 🔧 Improvements

- **Frontend naming cleanup**: Migrated active CSS/DOM class prefixes away from the legacy `xpu` / `xpusys` naming in the shipped fork assets.
- **Packaging updates**: Release packaging now includes `adlx_server.py`, `adlx_monitor.js`, and `adlx_monitor.css`.

#### 🐛 Bug Fixes

- **Overlay chip position persistence**: Fixed a bug where the chip position was always saved as `{left: 8, top: 8}` on every reload. Position is now saved only after a real drag interaction, never during initial layout.
