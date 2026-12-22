# PuP Pack Layer Editor

A lightweight graphical editor for positioning and resizing PinUP Player (PuP) Pack layers by editing a `screens.pup` file.

Designed for **VPinOS/Linux**. The application uses Python 3 and Tkinter. FFmpeg is recommended for displaying video backgrounds in the preview.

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

On Debian-based systems:

```bash
sudo apt update
sudo apt install python3-tk ffmpeg
```

Optional Pillow fallback:

```bash
sudo apt install python3-pil
```

## Installation on VPinOS

The downloaded source file may be named `pup_layer_editor_english.py` to distinguish it from older versions. **On the VPinOS system, install it using the original application filename** so the existing Tools menu entry and launcher continue to work:

```bash
mkdir -p /home/vpinos/tools
cp pup_layer_editor_english.py /home/vpinos/tools/pup_layer_editor.py
chmod +x /home/vpinos/tools/pup_layer_editor.py
python3 -m py_compile /home/vpinos/tools/pup_layer_editor.py
```

The existing launcher should continue to point to:

```text
/home/vpinos/tools/pup_layer_editor.py
```

There is no need to add the word `english` to the installed program name or change the VPinOS menu entry.

## Run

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

This project was developed with AI assistance
from Anthropic Claude and OpenAI ChatGPT.

The project concept, feature requirements, testing,
feedback and development direction were provided by
the project creator.
