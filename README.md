# Spectroscopic Gallery

An interactive browser viewer for Euclid direct images and NISP slitless
spectra, served as [HiPS](https://www.ivoa.net/documents/HiPS/) tiles and
displayed with [Aladin Lite](https://aladin.cds.unistra.fr/AladinLite/)
(v3.9.3, bundled in `lib/`, LGPL-3.0).

Choose a target from the menu and the view centres on it, with the spectrum
shifted so the chosen emission line sits on the target. Hover to read the
wavelength, drag the wavelength ruler to slide the spectrum, and click for
coordinates (copy, set as target, or open in ESASky).

To go anywhere else, use **Go to coordinates** at the top of the target menu:
RA and Dec in decimal degrees or sexagesimal (`10:00:22.5`, `+02:30:14`,
`10h00m22.5s`, `2d30m14s`), and optionally the wavelength (nm) to centre on.

## Keyboard

Click the image (or Tab to it), then: `+`/`-` zoom, arrows pan (unlocked),
`[`/`]` shift the wavelength by 1 nm (`Shift` for 10 nm), `L` lock/unlock,
`Esc` close menus. Animations are skipped when the system asks for reduced motion.

## Credits, funding, privacy, accessibility

`credits.html` holds the image and software credits, the EU funding
acknowledgement (ELSA, grant agreement 101135203; Innovate UK 10093177),
the privacy notice, the accessibility statement and the legal notice.
The viewer links to it from the "Funded by the European Union" badge.

The viewer sets no cookies, uses no browser storage and contacts no other
server (Aladin Lite's usage logging to CDS is switched off with `log: false`).
If you add analytics, web fonts or other external resources, update the
privacy notice.

**Before publishing:** fill in the operator and contact details in the
"Legal notice" section of `credits.html` (marked in yellow).

## Run locally

The tiles can't be loaded from a page opened as a file, so serve the folder:

```sh
python3 -m http.server
# then open http://localhost:8000/
```

## Layout

```
index.html                   the viewer
credits.html                 credits, funding, privacy, accessibility, legal notice
lib/aladin-3.9.3.js          Aladin Lite (CDS), bundled
hips/direct_rgb/             HiPS: direct image (VIS+NISP RGB)
hips/spectral/               HiPS: slitless spectral composite
hips/spectral_contsub/       HiPS: continuum-subtracted spectral composite
data/wavelength_model.json   wavelength solution (two points + valid range)
data/targets.json            the target list
data/thumbs/                 target thumbnails
tools/make_target_thumbnails.py
```

## Targets

Edit `data/targets.json`. Each target:

| field | meaning |
|---|---|
| `name` | id; thumbnail is `data/thumbs/<name>.jpg`, URL `?target=<name>` |
| `title` | name shown in the menu (optional) |
| `kind` | short description shown under the title (optional) |
| `ra`, `dec` | position, degrees (ICRS) |
| `z` | redshift |
| `line` | line to centre on, default `Halpha` (vacuum rest wavelengths; see the list in the file) |
| `wavelength_nm` | centre on this wavelength instead (optional) |
| `default` | `true` for the target shown on load |
| `thumb_size_arcsec` | thumbnail field of view (optional, default 12) |

Then make the thumbnails (needs `pip install astropy-healpix pillow numpy`):

```sh
python3 tools/make_target_thumbnails.py          # new targets only
python3 tools/make_target_thumbnails.py --force  # remake all
```

Targets outside the HiPS footprint get a "no data" placeholder.

## URL parameters

The address bar is kept up to date, so any view can be shared as a link.

| parameter | meaning |
|---|---|
| `target=` | a target name (or title) from `targets.json` |
| `ra=`, `dec=` | centre / locked target position, degrees |
| `lam=` | wavelength at the target, nm |
| `mix=` | Image (0) – Spectra (100) slider |
| `zoom=` | zoom factor as shown in the header (1 = whole field) |
| `lock=0` | start unlocked (free panning) |
| `ruler=0`, `cross=0`, `scalebar=0` | hide the wavelength ruler / cross-hair / angular scale |
| `hips=` | load the tiles from another folder or server |

## Publishing on Cloudflare

The site is served by Cloudflare as a Worker with static assets:
**https://spectro.elsa-euclid.workers.dev**

Cloudflare serves static files without request limits, which suits HiPS
(every pan or zoom loads dozens of tiles). Every push to `main` redeploys
the site from this repository.

- The repository root is published as it is. `_headers` sets caching (tiles
  for a day, the library and versioned thumbnails for a year, `targets.json`
  always revalidated) and is applied by Cloudflare, not served.
- `tools/cloudflare-build.sh` can build a `dist/` folder with only the website,
  if the deploy is ever switched to publish `dist/` instead of the root.
- Leave Cloudflare Web Analytics switched off (project → Metrics), or update
  the privacy notice in `credits.html` if you turn it on.
- Free-plan limits: 20,000 files per deployment and 25 MiB per file
  (currently about 2,100 files, largest under 1 MB). If the tiles outgrow that,
  serve them from Cloudflare R2 and point the viewer at them with
  `?hips=https://…/`.

The old GitHub Pages address (https://elsa-euclid.github.io/spectro-gallery/)
now only forwards visitors there, keeping any `?target=…` settings and paths:
`.github/workflows/pages.yml` publishes just the small `github-pages/` folder.

## License

The code in this repository — `index.html`, `credits.html` and
`tools/make_target_thumbnails.py` — is released under the [MIT License](LICENSE).

Not covered by the MIT License:

- `lib/aladin-3.9.3.js`: Aladin Lite, © CDS, Université de Strasbourg/CNRS,
  distributed unmodified under the GNU LGPL v3 (`lib/ALADIN-LICENSE-LGPL3.txt`).
- The images and HiPS tiles (`hips/`, `data/thumbs/`): ESA/Euclid/Euclid
  Consortium/NASA, image processing by B.R. Granett. Reuse with this credit.
- The ELSA logo (`Elsa-BW-Transparent-reverse.png`) and the EU emblem, which
  are used for identification and funding acknowledgement only.
