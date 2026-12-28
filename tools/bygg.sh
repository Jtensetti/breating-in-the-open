#!/bin/bash
# Bygger spelet och servern för Linux och Windows från källkoden.  tools/bygg.sh [linux] [windows]
# Allt hamnar i build/. Kräver Rust, och för Windows mingw-w64 och målet x86_64-pc-windows-gnu.
set -euo pipefail
cd "$(dirname "$0")/.."; source tools/verktyg.sh
[ $# -eq 0 ] && set -- linux windows
importera() { mkdir -p spel/.godot; echo res://klient.gdextension > spel/.godot/extension_list.cfg; "$GODOT" --headless --path spel --import >build/import.log 2>&1; }  # listan måste finnas före första importen
klar() { cp CREDITS.md LICENSE* "build/$1/" 2>/dev/null || true; cp -r licenser docs/SERVER.md docs/HJALP.md "build/$1/"; }
mkdir -p spel/bin build; cargo build --release --locked
cp --remove-destination target/release/libklient.so spel/bin/; importera
for p in "$@"; do
  rm -rf "build/$p"; mkdir -p "build/$p"
  if [ "$p" = linux ]; then
    "$GODOT" --headless --path spel --export-release Linux "$PWD/build/linux/breathing.x86_64" >build/export-linux.log 2>&1
    cp target/release/server build/linux/
  else
    rustup target list --installed 2>/dev/null | grep -q windows-gnu || rustup target add x86_64-pc-windows-gnu
    cargo build --release --locked --target x86_64-pc-windows-gnu
    cp --remove-destination target/x86_64-pc-windows-gnu/release/klient.dll spel/bin/
    "$GODOT" --headless --path spel --export-release Windows "$PWD/build/windows/breathing.exe" >build/export-windows.log 2>&1
    cp target/x86_64-pc-windows-gnu/release/server.exe build/windows/
  fi
  klar "$p"; echo "Klart: build/$p"; ls "build/$p"
done
