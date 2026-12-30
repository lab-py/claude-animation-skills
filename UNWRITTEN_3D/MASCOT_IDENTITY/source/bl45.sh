#!/usr/bin/env bash
# UNWRITTEN 3D runner. Uses Blender 4.5.3 LTS restored in /tmp (outside the repo):
#   /tmp/bl/blender-4.5.3-linux-x64/blender  + X11/GL libraries in /tmp/xlibs
# Override with BLENDER_BIN / BLENDER_XLIBS if Blender lives somewhere else.
set -e
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BL="${BLENDER_BIN:-/tmp/bl/blender-4.5.3-linux-x64/blender}"
XL="${BLENDER_XLIBS:-/tmp/xlibs}"
export LD_LIBRARY_PATH="$XL/usr/lib/x86_64-linux-gnu:$XL/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export BLENDER_USER_RESOURCES="${BLENDER_USER_RESOURCES:-/tmp/bl_user}"
mkdir -p "$BLENDER_USER_RESOURCES"
exec "$BL" "$@"
