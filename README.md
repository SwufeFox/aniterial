# Aniterial

Aniterial is a collection of colorful animated icons for the web. Each icon comes as a self-contained SVG and a transparent 512 × 512 PNG.

Select an icon below to see it in motion. Try the bell to see how the clapper follows the swing and settles in 800 ms.

<p>
  <a href="https://aniterial.kfcv50.today/?icon=home"><img src="icons/Home/icon.svg" width="60" height="60" alt="Home"></a>
  <a href="https://aniterial.kfcv50.today/?icon=notifications"><img src="icons/Bell/icon.svg" width="60" height="60" alt="Notifications"></a>
  <a href="https://aniterial.kfcv50.today/?icon=favorite"><img src="icons/Like/icon.svg" width="60" height="60" alt="Favorite"></a>
  <a href="https://aniterial.kfcv50.today/?icon=photo_camera"><img src="icons/Camera/icon.svg" width="60" height="60" alt="Camera"></a>
  <a href="https://aniterial.kfcv50.today/?icon=network_check"><img src="icons/mi_network_check/icon.svg" width="60" height="60" alt="Network speed"></a>
  <a href="https://aniterial.kfcv50.today/?icon=mail"><img src="icons/Mail/icon.svg" width="60" height="60" alt="Mail"></a>
  <a href="https://aniterial.kfcv50.today/?icon=celebration"><img src="icons/PartyPopper/icon.svg" width="60" height="60" alt="Celebration"></a>
  <a href="https://aniterial.kfcv50.today/?icon=cloud_download"><img src="icons/mi_cloud_download/icon.svg" width="60" height="60" alt="Cloud download"></a>
</p>

**[Browse the gallery](https://aniterial.kfcv50.today/)** · [Latest icons](https://aniterial.kfcv50.today/?sort=recent) · [Credits and license](#credits-and-license)

## Get an icon

Search the gallery by a Material Icons name such as [`notifications`](https://aniterial.kfcv50.today/?icon=notifications) or [`cloud_download`](https://aniterial.kfcv50.today/?icon=cloud_download). Select an icon to replay it and download the SVG or PNG. The gallery also accepts Chinese search terms.

To try the bell from your terminal, run this in the same directory as your HTML file.

```sh
curl -fsSL https://raw.githubusercontent.com/mizorewww/aniterial/main/icons/Bell/icon.svg -o bell.svg
```

## Usage

Add the file to your page like any other image. The animation runs once on load. All paths and CSS live inside the SVG, so it works without JavaScript or a framework.

```html
<img src="bell.svg" width="32" height="32" alt="Notifications">
```

- **Hover replay** — Paste the contents of `bell.svg` directly into your HTML so the SVG can respond to `:hover`.
- **Reduced motion** — The SVG shows its resting pose when the viewer enables `prefers-reduced-motion`.
- **Static images** — Use the PNG in documents, email, or any context where you want a still image.

## Explore the collection

Aniterial is growing toward coverage of 2,276 Material Icons names. Some names are aliases for the same drawing. The [catalog](material/catalog.csv) maps each supported name to its folder under [`icons/`](icons/). An empty `icon` field means the drawing is still pending.

Each folder includes the finished `icon.svg` and `icon.png` alongside two AI-generated design studies, `concept.png` and `parts.png`. A dedicated Codex agent writes the SVG paths, groups, and CSS keyframes for each icon directly from those studies.

## Contributing

[Open an issue](https://github.com/mizorewww/aniterial/issues/new) to request an icon or report a problem. For animation bugs, include the icon name, browser, and a short recording if possible.

To preview a change, run the following command from the repository root and open [the local gallery](http://localhost:8000/). Use this server to test downloads. Opening `index.html` directly in Chrome displays each file in a new tab.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Check the icon at 24 px, replay it on hover, and verify its resting pose with reduced motion enabled. Keep each icon in a separate commit. See the [maintenance guide](docs/maintenance.md) for the full review process.

## Credits and license

Aniterial is an independent project by [mizorewww](https://github.com/mizorewww). Its original code, artwork, and animations are available under the [MIT License](LICENSE).

[@Magixyne](https://github.com/Magixyne) contributed the gallery's [animated controls](https://github.com/mizorewww/aniterial/pull/2), [search bar and sorting menu](https://github.com/mizorewww/aniterial/pull/3), and [Studio layout](https://github.com/mizorewww/aniterial/pull/4).

- **[Material Icons](https://github.com/google/material-design-icons)** by Google provided the names, meanings, and rounded silhouettes. The [Google Fonts icon browser](https://fonts.google.com/icons) inspired the gallery. The upstream catalog data and glyph references retain their [Apache 2.0 license](material/LICENSE).
- **[madeofjelly](https://github.com/minwookshin/madeofjelly)** by Minwook Shin inspired the colors, layered construction, and spring motion. The reference images and layer sheets rendered from its SVGs retain the [original MIT license](refs/LICENSE).

[NOTICE](NOTICE) documents the source materials and how they were adapted.
