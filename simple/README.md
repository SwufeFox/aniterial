# Simple Icons in Aniterial

[Browse the animated collection](https://aniterial.kfcv50.today/?library=simple) or open the project’s index.html locally and select Simple Icons. Use the upstream slug for a direct link, e.g. [Figma](https://aniterial.kfcv50.today/?library=simple&icon=figma).

[Simple Icons v16.42.0](https://github.com/simple-icons/simple-icons/tree/16.42.0) provides the catalog of 3,480 brands in [brands.json](brands.json). [gallery.js](gallery.js) lists only finished, reviewed icons, in acceptance order. Colors in the filters refer to the upstream brand color. The artwork uses a Jelly-inspired palette.

Each entry has two generated studies and a hand-authored, self-contained SVG with an 800 ms animation, hover replay and reduced-motion support. Each icon folder also includes a 512 px transparent PNG. The corresponding reference folder identifies the [madeofjelly](https://github.com/minwookshin/madeofjelly) example and its rendered layers. The original brand glyphs are local visual references only.

These studies are unofficial. Check the source, guidelines and any specific license linked in the brand entry before use. The [Simple Icons license](LICENSE.md) and [disclaimer](DISCLAIMER.md) apply to the upstream catalog. See the project [NOTICE](../NOTICE) for credits.

## Review an addition

From the project root, unpack the [upstream package](https://www.npmjs.com/package/simple-icons/v/16.42.0) into the ignored workspace once. Staging uses `rsvg-convert` from librsvg and checks that the release matches the catalog.

```sh
mkdir -p .work/simple/upstream
npm pack simple-icons@16.42.0 --ignore-scripts --pack-destination .work/simple/upstream
tar -xzf .work/simple/upstream/simple-icons-16.42.0.tgz -C .work/simple/upstream
python3 stage_simple.py "$slug=$reference"
```

Choose an unlisted slug from the catalog and an original Jelly reference name. Give one new agent only that assignment in `.work/redo/`, following [WORK.md](../WORK.md) with the brand as the subject. Use the upstream render to understand the silhouette. The first generation uses the rendered color example. The second uses the concept and the Jelly layer sheet. The same agent then writes the SVG geometry and motion directly.

Run the Chrome review and inspect the reference, generated studies, final drawing and animation frames. Check the icon at 24 px in both themes. Resolve issues with the same artist before accepting. The acceptance command below makes one commit. The last command checks the committed collection without modifying it.

```sh
uv run --with pillow --with playwright python review_art.py "si_$slug"
python3 accept_simple.py "$slug"
uv run --with pillow python audit_simple.py
```
