# Maintaining Aniterial

[Gallery](https://aniterial.kfcv50.today/) · [Project overview](../README.md) · [Chinese production notes](maintenance.zh-CN.md)

## Preview and audit

Serve the gallery over HTTP from the repository root to test downloads and replay. Search by official name and check the 32, 48, and 64 px previews in both themes. Hover over a card to reveal its replay and copy buttons. Select the card to open the download dialog.

Play all starts each icon when it enters the viewport. Stop cancels playback for the remaining icons. With reduced motion enabled, the gallery displays static PNGs and keeps both download formats available.

The read-only audit needs Git, Python, and [uv](https://docs.astral.sh/uv/). It checks the committed exports, design studies, reference layers, aliases, inline SVG identifiers, and gallery index.

```sh
uv run --with pillow python audit_material.py
```

For a single icon, the following command checks autoplay, hover replay, and reduced motion in Chrome, then refreshes the PNG. It needs Google Chrome and ImageMagick in addition to uv.

```sh
uv run --with playwright python verify.py Bell
```

## Add an icon

1. Find a pending primary name in the [catalog](../material/catalog.csv). Check the [reference plan](../material/plan.csv) and [aliases](../material/aliases.txt). Different directions, states, counts, and signal levels need separate drawings.
2. Stage the references with `stage_material.py`. It expects the [upstream Material Icons fonts](https://github.com/google/material-design-icons/tree/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/font) under `.work/fonts/`. The official render establishes the meaning of the symbol. The color and layer references come from the selected madeofjelly SVG.
3. Follow the [artwork brief](../WORK.md) in a fresh context for each icon. Generate the concept from the color example. Generate the parts study from that concept and the actual layer sheet. Write the paths and motion in SVG text, keeping the 24 × 24 viewBox, scoped animation names, and reduced-motion styles. Prefix group classes with the icon name so a selector like `.folder .paper` in one inline SVG cannot animate another icon.
4. Use the staged folder name, including the `mi_` prefix, with `review_art.py`. Inspect `.work/inspect.png` and `.work/frames.png`. Check that the silhouette reads at 24 px, nothing clips, and the final frame matches the PNG.
5. After review, run `accept_material.py` with the official name and category from the plan. This updates the catalog and gallery index and commits one icon. If you edit the mappings separately, rebuild the index with `python3 gallery_index.py`.

Use a pending name, its assigned Jelly reference, and its category in the following commands. Finish the artwork between staging and review.

```sh
uv run --with pillow --with playwright python stage_material.py "$name=$reference"
uv run --with pillow --with playwright python review_art.py "mi_$name"
python3 accept_material.py "$name=$category"
```

## Brand icons

The [Simple Icons guide](../simple/README.md) covers upstream metadata, reference staging, and artwork review for the separate brand collection. Use `uv run --with pillow python audit_simple.py` to check its files and verify that its SVG identifiers remain independent of the Material library.

## Publishing

The project site uses the Cloudflare CLI and the local post-commit hook in [`.githooks/`](../.githooks/post-commit). A new clone can preview and test the icons without configuring deployment. The publisher reads the committed files and includes only the gallery, exports, license notices, and version information.

Compare [version.json](https://aniterial.kfcv50.today/version.json) with the deployed commit. The `icons` field counts drawings in the Material view. The `materialNames` field includes supported aliases. The `simpleIcons` and `simpleTotal` fields report accepted brand drawings and upstream catalog size. Deployment logs live in `.work/deploy.log`.
