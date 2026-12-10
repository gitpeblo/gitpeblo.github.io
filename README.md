# Paolo Bonfini’s personal website

This repository contains the source for my personal website, published on GitHub Pages. [Visit the website](https://gitpeblo.github.io/).

## Edit and preview

Edit the homepage text and project cards in [content/_index.md](content/_index.md). Its layout is in [layouts/index.html](layouts/index.html) and its styles are in [assets/css/deep-slate.css](assets/css/deep-slate.css). Site settings and navigation are in `config/_default/`.

Use Hugo Extended 0.136.5, the version used by GitHub Actions, and Go 1.19 or later for Hugo Modules. To preview changes locally, run:

```sh
hugo server
```

Open the local address printed by Hugo. Pushes to `main` trigger the GitHub Pages deployment workflow.

## Engraved portraits

The original photos and hand-maintained portrait artwork live in [assets/media/portraits/](assets/media/portraits/). Treat them as read-only inputs. Write reproducible renders to [assets/generated/portraits/](assets/generated/portraits/). The [line-screen renderer](scripts/line_screen.py) requires Python 3.10 or later, Pillow, and NumPy. Run these commands from this repository's root.

The longer suit photo can be rendered with diagonal hatching at 60° from horizontal, or 30° from vertical.

```sh
python3 scripts/line_screen.py \
  assets/media/portraits/avatar-suit-long.png \
  assets/generated/portraits/avatar-suit-long-engraved.png \
  --engraved --width 960 --angle 60 --spacing 8 \
  --bend 2 --bend-smooth 2.4 --smooth 0.14 --gamma 1.15 \
  --ink '#3d4f69' --paper '#f4f6f7'
```

The right-hand sideways portrait uses horizontal strokes with automatic spacing and contrast.

```sh
python3 scripts/line_screen.py \
  assets/media/portraits/avatar-sideways.jpg \
  assets/generated/portraits/avatar-sideways-engraved.png \
  --engraved --width 960 --ink '#172431' --paper '#dce7ed'
```

Use a smaller `--spacing` at the same output width for finer lines and a smaller `--bend` for less curvature. Increase `--bend-smooth` for broader curves or reduce `--smooth` to retain more detail. Increase `--gamma` to lighten midtones, or use `--tone-range BLACK WHITE` to set the source black and white points between 0 and 255. Run `python3 scripts/line_screen.py --help` for the full options.

The homepage uses the animated portrait in the original assets folder and the generated still for reduced motion. The standalone mockup embeds the sideways engraving. Hugo reads the canonical site avatar from `content/authors/admin/avatar.jpg`.

## Credits

The site uses the [Hugo Blox Academic CV theme](https://github.com/HugoBlox/hugo-theme-academic-cv). Images from the original template are credited to [Unsplash](https://unsplash.com).
