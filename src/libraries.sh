#!/usr/bin/env bash
set -euo pipefail
dest="${XDG_DATA_HOME:-$HOME/.local/share}/OpenSCAD/libraries"
mkdir -p "$dest"
stage=$(mktemp -d "$dest/.setup.XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
install_lib() {
  local owner=$1 name=$2 sha=$3 hash=$4
  if [[ -e "$dest/$name" || -L "$dest/$name" ]]; then
    echo "$dest/$name 已存在，跳过，不覆盖。"; return
  fi
  curl -fsSL --retry 2 --max-time 120 "https://codeload.github.com/$owner/$name/tar.gz/$sha" -o "$stage/$name.tar.gz"
  echo "$hash  $stage/$name.tar.gz" | sha256sum --check
  mkdir "$stage/$name"
  tar --no-same-owner --no-same-permissions -xzf "$stage/$name.tar.gz" --strip-components=1 -C "$stage/$name"
  mv -Tn "$stage/$name" "$dest/$name"
}
install_lib BelfrySCAD BOSL2 5bde1b65a6d3650df7b2b8ba068186c4b7d604a4 9a1a87abe3096f4b75fa33d2c31f6b0c9b122fd6cf8b5f0788e3d15a53c37b1c
install_lib nophead NopSCADlib 7db2734fb6e4298f5840863b628861991e7d6c84 51dcba44d148c09cc9a5fe0c79ba8a693c389da17ae546add0b8884851363fef
