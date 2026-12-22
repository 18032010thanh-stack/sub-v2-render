#!/usr/bin/env bash
set -euo pipefail

version=4.3.2
package="blender-${version}-linux-x64.tar.xz"
archive="$RUNNER_TEMP/$package"
checksum=4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6

verify() {
  printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check --status
}

if ! verify 2>/dev/null; then
  for base_url in https://mirrors.ocf.berkeley.edu/blender https://download.blender.org; do
    if curl --fail --silent --show-error --location --retry 1 --retry-max-time 90 --connect-timeout 15 \
      --max-time 90 "$base_url/release/Blender4.3/$package" -o "$archive" && verify; then
      break
    fi
  done
  verify
fi

tar -xJf "$archive" -C "$RUNNER_TEMP"
printf '%s\n' "$RUNNER_TEMP/blender-${version}-linux-x64" >> "$GITHUB_PATH"
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  sudo apt-get update -qq
  sudo apt-get install -y ffmpeg
fi
