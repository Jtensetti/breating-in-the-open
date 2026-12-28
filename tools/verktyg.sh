#!/bin/bash
# Hittar Godot 4.8 och dess exportmallar, eller hämtar dem från Godots egen utgåva. Sätter $GODOT.
GODOT="${GODOT:-}"; V=4.8-stable; M="${XDG_DATA_HOME:-$HOME/.local/share}/godot/export_templates/4.8.stable"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/breathing"; U="https://github.com/godotengine/godot/releases/download/$V"
for g in "$GODOT" "$(command -v godot || true)" /opt/godot/godot "$CACHE/godot"; do
  if [ -x "$g" ] && "$g" --version 2>/dev/null | grep -q '^4\.8\.stable'; then GODOT="$g"; break; fi; GODOT=
done
if [ -z "$GODOT" ]; then
  mkdir -p "$CACHE"; curl -fsSL "$U/Godot_v${V}_linux.x86_64.zip" -o "$CACHE/g.zip" && unzip -qo "$CACHE/g.zip" -d "$CACHE" && mv "$CACHE/Godot_v${V}_linux.x86_64" "$CACHE/godot"; rm -f "$CACHE/g.zip"; GODOT="$CACHE/godot"
fi
if [ ! -f "$M/linux_release.x86_64" ] || [ ! -f "$M/windows_release_x86_64.exe" ]; then
  mkdir -p "$CACHE" "$M"; curl -fsSL "$U/Godot_v${V}_export_templates.tpz" -o "$CACHE/m.tpz" && unzip -qoj "$CACHE/m.tpz" 'templates/linux_*x86_64' 'templates/windows_*x86_64*' 'templates/version.txt' -d "$M"; rm -f "$CACHE/m.tpz"
fi
export GODOT
