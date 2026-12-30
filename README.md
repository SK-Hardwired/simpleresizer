# simpleresizer

> **Status: archived.** This repository is read-only and no longer maintained.
> Kept as-is for reference. For a drop-in replacement use ImageMagick
> (`magick mogrify -path Resized -resize 50% -quality 85 *.jpg`), libvips
> (`vipsthumbnail`), XnConvert or Caesium — all preserve EXIF by default.
> Prepared for archival with Hermes Agent.

Simple cmd tool to resize JPEG images rapidly with Pillow.

## Requirements

- Python 3.9+
- `Pillow` (required), `psutil` (optional — used to lower the process priority
  on Windows; the script works without it)
- `Pillow-SIMD` is no longer needed: modern Pillow is fast enough (libjpeg-turbo),
  the SIMD fork is unmaintained.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```
python resizer.py <image_folder> <scale_percent> [--quality 85]
```

Example: `python resizer.py D:\Pictures 50`

- All `*.jpg` / `*.jpeg` files directly inside `<image_folder>` are resized,
  aspect ratio is kept, result is written to `<image_folder>/Resized/`.
- Scale < 100 uses bicubic resampling (downscale), >= 100 uses Lanczos (upscale).
- EXIF is copied from the source image when present.
- `--quality` sets JPEG quality (1–95, default 85).
- Files that fail (corrupt, not a JPEG, …) are reported at the end and make the
  exit code non-zero; they are never dropped silently.

## Notes

- The `dist/resizer.exe` binary that used to live in this repository was removed:
  it was a 2019 PyInstaller build, unusable on modern Windows and ~19 MB of repo weight.
  Build your own with PyInstaller if really needed: `pyinstaller --onefile resizer.py`.

## License

This is free and unencumbered software released into the public domain — see [LICENSE](LICENSE) (Unlicense).
