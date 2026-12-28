#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
# A launchctl submit job otherwise restarts on completion or quota errors.
if [[ ${XPC_SERVICE_NAME:-} == local.aniterial.material ]] && launchctl print "gui/$UID/local.aniterial.material" | grep -Eq "runs = ([2-9]|[1-9][0-9]+)$"; then
  launchctl remove local.aniterial.material
  exit 0
fi
uu-mkdir -p .work/fonts
for file in MaterialIconsRound-Regular.otf MaterialIcons-Regular.ttf MaterialIconsOutlined-Regular.otf MaterialIconsSharp-Regular.otf MaterialIconsTwoTone-Regular.otf; do
  if [[ ! -s .work/fonts/$file ]]; then
    curl --retry 2 -fsSL "https://raw.githubusercontent.com/google/material-design-icons/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/font/$file" -o ".work/fonts/$file.part"
    uu-mv ".work/fonts/$file.part" ".work/fonts/$file"
  fi
done
exec uv run --with pillow --with playwright python -u material_batch.py
