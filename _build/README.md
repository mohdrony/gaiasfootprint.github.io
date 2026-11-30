# Building gaiasfootprint.com

Every new Etsy map also goes on the site (rule from Rony, 1 Dec 2026).

1. On the Mac: `python3 ~/Gaiasfootprint/studio/src/site_export.py <site-slug> <media-folder>`
2. Copy `~/Gaiasfootprint/studio/site/img/<slug>/` to `assets/maps/<slug>/` and add the poster size to `_build/dims.json`.
3. Add a row to `_build/catalog.py` (slug, media folder, series, EN/DE title, subtitle, lat, lon, Etsy ids).
4. New Etsy sale? Add it to `_build/offers.py`.
5. `python3 _build/site.py`, then `node --check assets/site.js`, commit and push main.

`site.py` is the current design (atlas). Do not run `build.py` on its own.
