# One Day, One World — news-image-20261127

One image that sums up the world news of **Friday 27 November 2026**:
a fresh front page with a big date band, a large world map with 16
numbered pins, a lead story, 15 further story cards and a ticker strip.

- `main.py` — the entrypoint (Python 3.13, standard library only). It
  copies `entry.png` to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR`).
- `build.py` — the drawing program (Pillow) that generated `entry.png`.
  The continent outlines in it are simplified polygons authored for
  this entry. Run it locally to regenerate the image.
- `entry.png` — the image itself: 1024×1024 PNG, under 1 MiB.

Every story was verified against dated reporting of 27 November 2026
before it was drawn; stories whose facts could not be verified, or
whose numbers conflicted between sources, were dropped.
