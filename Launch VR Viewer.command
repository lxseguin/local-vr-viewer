#!/bin/bash
# Double-click this file in Finder to open the VR viewer launcher.
# First time only: right-click → Open → Open (macOS security prompt).

cd "$(dirname "$0")"
clear

echo "╔══════════════════════════════════════╗"
echo "║         VR Model Viewer              ║"
echo "╚══════════════════════════════════════╝"
echo ""
echo "  Drag your 3D model file into this"
echo "  window, then press Enter."
echo ""
echo "  (or type / paste the full path)"
echo ""
echo "  Supported: .glb  .gltf  .obj  .stl"
echo ""
read -e -p "  Model: " MODEL
echo ""

# macOS drag-drop can add single quotes or backslash-escape spaces — handle both
MODEL="${MODEL# }"              # strip leading space
MODEL=$(eval echo "$MODEL" 2>/dev/null || echo "$MODEL")

if [ -z "$MODEL" ]; then
  echo "  No file specified. Exiting."
  read -p "  Press Enter to close..."
  exit 0
fi

if [ ! -f "$MODEL" ]; then
  echo "  File not found: $MODEL"
  read -p "  Press Enter to close..."
  exit 1
fi

# Kill any previous instance of this server on port 8080
OLDPID=$(lsof -ti :8080 2>/dev/null)
if [ -n "$OLDPID" ]; then
  echo "  Stopping previous server (pid $OLDPID)..."
  kill "$OLDPID" 2>/dev/null
  sleep 0.5
fi

echo "  Starting server..."
echo ""
python3 "$(dirname "$0")/server.py" "$MODEL"

echo ""
read -p "  Server stopped. Press Enter to close..."
