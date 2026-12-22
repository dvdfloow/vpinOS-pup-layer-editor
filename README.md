# PuP Pack Layer Editor

A lightweight graphical editor for positioning and resizing PinUP Player (PuP) Pack layers by editing a `screens.pup` file.

Designed for **VPinOS/Linux**. The application uses Python 3 and Tkinter. FFmpeg is used for displaying video backgrounds in the preview.

## Features

- Open and edit a PuP `screens.pup` file.
- View layers grouped by screen.
- Change a layer's `Active` mode.
- Set the screen reference and position using percentage values.
- Add or remove a custom layer position.
- Drag layers with the mouse to move them.
- Resize a selected layer using the handle at its bottom-right corner.
- Fine-tune positions with the arrow keys.
- Preview a screen using its associated image or video, when available.
- Choose a custom preview background or clear it.
- Undo changes.
- Save with an automatic timestamped backup of the original file.

## Requirements

- Linux (intended for VPinOS).
- Python 3.
- Tkinter (`python3-tk` on Debian-based systems).
- FFmpeg for video previews and image scaling.
- Pillow is an optional fallback for image previews.

**VPinOS:** Required dependencies are checked and installed automatically by the installer.

**Manual installation on Debian-based systems:**

```bash
sudo apt update
sudo apt install python3-tk ffmpeg
```

Optional Pillow fallback:

```bash
sudo apt install python3-pil
```

## Installation on VPinOS

Open an SSH terminal on your VPinOS system and run:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/dvdfloow/vpinOS-pup-layer-editor/main/install.sh)
```

The installer automatically:

- Downloads the application from GitHub.
- Installs it in `/home/vpinos/tools/`.
- Checks the Python syntax.
- Checks and installs required dependencies.
- Creates the launcher script.
- Adds the application to the existing **VPinOS → Tools** menu.

After installation, start the editor from:

**VPinOS → Tools → PuP Layer Editor**

### Updating

To install the latest version, simply run the installation command again.

## Run

The recommended way to start the application is through:

**VPinOS → Tools → PuP Layer Editor**

For manual запуск or troubleshooting, run:

```bash
python3 /home/vpinos/tools/pup_layer_editor.py
```

## Basic usage

1. Start the editor.
2. Click **Open…** and select the PuP pack's `screens.pup` file.
3. Select a layer in the list on the left.
4. Choose the required `Active` mode.
5. If the layer has no custom position yet, click **Add Position**.
6. Set the screen reference and X/Y/Width/Height values, then click **Apply**.
7. You can also drag a layer in the preview to move it. Use the small handle at its bottom-right corner to resize it.
8. Click **Save** to write the changes.

Position values are percentages of the selected screen. For example, `X = 10`, `Y = 10`, `Width = 30`, and `Height = 20` place the layer 10% from the top-left and size it to 30% of the screen width and 20% of the screen height.

## Keyboard shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl + S` | Save |
| `Ctrl + Z` | Undo |
| `Ctrl + Q` | Exit |
| Arrow keys | Move selected layer by 0.1% |
| `Shift + Arrow keys` | Move selected layer by 1% |

## Backups and safety

When saving, the editor creates a timestamped backup next to the original `screens.pup` file:

```text
screens.pup.YYYYMMDD-HHMMSS.bak
```

Keep a separate copy of your PuP pack before making significant changes. The editor modifies the selected `screens.pup` file when you save.

## Notes

- The editor changes layout data in `screens.pup`. It does not install, extract, or modify the media files in the PuP pack.
- Video preview requires FFmpeg.
- The preview background is a visual reference for positioning layers.
- PuP modes such as `off`, `show`, `ForceBack`, `ForcePop`, `ForcePopBack`, `ForceOn`, and `MusicOnly` are preserved.

## Development

This project was developed with AI assistance from Anthropic Claude and OpenAI ChatGPT.

The project concept, feature requirements, testing, feedback and development direction were provided by the project creator.
