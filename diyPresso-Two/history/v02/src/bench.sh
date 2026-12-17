#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
( cd refs && sha256sum -c SHA256SUMS >&2 )
# Compile only the five reviewed upstream sources, with peripherals mocked in bench.cpp.
for f in dp_fsm.h dp_brew.h dp_brew.cpp dp_steam_process.cpp dp_steam_process.h; do
  src="diyp-controller/$f"
  tar xOf refs/firmware-v2.0.0.tar.gz "diyPresso-One-52460ba698388fbe8d7b2630c6c66943ee0a5d5a/$src" > "$work/$f"
  cmp "$work/$f" "refs/firmware-v2.0.0/$src"
done
for f in Arduino Timer dp dp_time dp_reservoir dp_boiler dp_pump dp_brew_switch dp_display dp_led dp_settings dp_steam_thermoblock dp_steam_pump dp_steam_switch; do touch "$work/$f.h"; done
if command -v g++ >/dev/null; then cxx=g++; else cxx="$(nix-build '<nixpkgs>' -A gcc --no-out-link)/bin/g++"; fi
"$cxx" -std=c++17 -I"$work" src/bench.cpp -o "$work/bench"
"$work/bench" > "$work/trace.csv"
cp "$work/trace.csv" out/trace.csv
