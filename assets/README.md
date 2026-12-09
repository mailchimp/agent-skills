# Assets

`app-icon.svg` is the source for the app icon. The PNGs in this folder are
generated from it.

## Converting the SVG to PNG

You need [librsvg](https://gitlab.gnome.org/GNOME/librsvg) (`rsvg-convert`),
[ImageMagick](https://imagemagick.org/) 7 (`magick`), and
[oxipng](https://github.com/oxipng/oxipng). With Homebrew:

```bash
brew install librsvg imagemagick oxipng
```

Run the commands below from this folder. Each one renders the icon at about
88% of the target size, centers it on a transparent canvas of the full size,
and then losslessly optimizes the PNG.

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
