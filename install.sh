
#!/usr/bin/env bash
set -euo pipefail

REPO="https://raw.githubusercontent.com/dvdfloow/vpinOS-pup-layer-editor/main"
APP_DIR="/home/vpinos/tools"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/vpinos/menu.d"
APP="$APP_DIR/pup_layer_editor.py"

echo "=== PuP Layer Editor Installer ==="

# Check dependencies
if ! python3 -c "import tkinter" >/dev/null 2>&1 || ! command -v ffmpeg >/dev/null 2>&1; then
    echo "Installing required packages..."
    if command -v sudo >/dev/null 2>&1; then
        sudo apt-get update
        sudo apt-get install -y python3-tk ffmpeg
    else
        echo "ERROR: sudo is required to install dependencies."
        exit 1
    fi
fi

# Create directories
mkdir -p "$APP_DIR" "$CONFIG_DIR"

# Download application
echo "Downloading PuP Layer Editor..."
curl -fL "$REPO/pup_layer_editor.py" -o "$APP"

chmod 755 "$APP"

# Check Python syntax
echo "Checking Python syntax..."
python3 -m py_compile "$APP"

# Create launcher
cat > "$APP_DIR/start-pup-layer-editor.sh" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /home/vpinos/tools/pup_layer_editor.py
EOF

chmod 755 "$APP_DIR/start-pup-layer-editor.sh"

# Create VPinOS Tools menu entry
cat > "$CONFIG_DIR/pup-layer-editor.conf" <<'EOF'
NAME="PuP Layer Editor"
HELP="Edit and position PuP-Pack layers"
COMMAND="/home/vpinos/tools/start-pup-layer-editor.sh"
SECTION="tools"
LAUNCH="x11"
EOF

chmod 600 "$CONFIG_DIR/pup-layer-editor.conf"

# Validate menu entry
echo "Checking VPinOS menu entry..."
/usr/libexec/vpinos/vpinos-custom-menu check

echo
echo "Installation completed successfully!"
echo "Open VPinOS -> Tools -> PuP Layer Editor"
