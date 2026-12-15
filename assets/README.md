# Assets

`app-icon.svg` is the source for the app icon: Freddie on a yellow rounded-square tile. `app-icon-dark.svg` is the dark-mode version: white Freddie, with the designer's outline, on a Peppercorn tile. The PNGs in this folder are generated from these two files. `freddie.svg` and `freddie-white.svg` are Freddie's head alone, with no tile, at the same scale and position as the icons.

The icon comes in three forms:

| Form | Files | Layout | Used by |
| --- | --- | --- | --- |
| Padded | `app-icon-<size>.png` | The tile at about 88% of the canvas, centered with a transparent margin | Antigravity, which asks for the margin |
| Unpadded | `app-icon-unpadded-<size>.png` | The tile fills the canvas | Claude, Codex, and Cursor, which don't ask for a margin |
| Dark, unpadded | `app-icon-dark-unpadded-<size>.png` | The dark tile fills the canvas | Codex in dark mode (`logoDark`) |

`logo`, `logoUnpadded`, and `logoDark` in `repo.config.json` name the PNG of each form that `sync_manifests.py` copies into every plugin.

You need [librsvg](https://gitlab.gnome.org/GNOME/librsvg) (`rsvg-convert`), [ImageMagick](https://imagemagick.org/) 7 (`magick`), and [oxipng](https://github.com/oxipng/oxipng). With Homebrew:

```bash
brew install librsvg imagemagick oxipng
```

Run the commands below from this folder. Each one renders the icon, then losslessly optimizes the PNG. After you change a PNG, run `python3 scripts/sync_manifests.py` from the repository root to update the plugins' copies.

## Padded

These commands render the icon at about 88% of the target size and center it on a transparent canvas of the full size.

### 512 x 512

```bash
rsvg-convert -w 450 -h 450 app-icon.svg | magick png:- -background none -gravity center -extent 512x512 app-icon-512x512.png
oxipng -o 4 --strip safe app-icon-512x512.png
```

### 1024 x 1024

```bash
rsvg-convert -w 900 -h 900 app-icon.svg | magick png:- -background none -gravity center -extent 1024x1024 app-icon-1024x1024.png
oxipng -o 4 --strip safe app-icon-1024x1024.png
```

## Unpadded

These commands render the icon at the full target size.

### 512 x 512

```bash
rsvg-convert -w 512 -h 512 app-icon.svg -o app-icon-unpadded-512x512.png
oxipng -o 4 --strip safe app-icon-unpadded-512x512.png
```

### 1024 x 1024

```bash
rsvg-convert -w 1024 -h 1024 app-icon.svg -o app-icon-unpadded-1024x1024.png
oxipng -o 4 --strip safe app-icon-unpadded-1024x1024.png
```

## Dark, Unpadded

These commands render the dark icon at the full target size.

### 512 x 512

```bash
rsvg-convert -w 512 -h 512 app-icon-dark.svg -o app-icon-dark-unpadded-512x512.png
oxipng -o 4 --strip safe app-icon-dark-unpadded-512x512.png
```

### 1024 x 1024

```bash
rsvg-convert -w 1024 -h 1024 app-icon-dark.svg -o app-icon-dark-unpadded-1024x1024.png
oxipng -o 4 --strip safe app-icon-dark-unpadded-1024x1024.png
```
