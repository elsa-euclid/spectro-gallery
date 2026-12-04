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

## Publishing

The gallery is published at two addresses, from the same files:

| address | page from | tiles from |
|---|---|---|
| https://spectro.elsa-euclid.workers.dev | Cloudflare | Cloudflare (`hips/`) |
| https://elsa-euclid.github.io/spectro-gallery/ | GitHub Pages | Cloudflare |

- **Cloudflare** (a Worker with static assets) redeploys the whole repository
  on every push to `main`. `_headers` sets caching (tiles for a day, the library
  and versioned thumbnails for a year, `targets.json` always revalidated) and
  sends `Access-Control-Allow-Origin: *` for `/hips/*`, which lets the GitHub
  copy (and other HiPS clients) load the tiles.
- **GitHub Pages**: `.github/workflows/pages.yml` publishes everything except
  `hips/` (pages, `lib/`, `data/`, logo, licence) when those files change.
  Settings → Pages → Source must be **GitHub Actions**.
- **Tile location**: `TILE_SERVER` near the top of the script in `index.html`.
  The page uses its local `hips/` folder on the tile server's own site and on
  `localhost`, and `TILE_SERVER` everywhere else. `?hips=…` overrides both.
- **Moving the tiles to bucket storage** (e.g. Cloudflare R2): upload `hips/`,
  allow cross-origin GET in the bucket's CORS settings, set `TILE_SERVER` to the
  bucket's public URL, and remove `hips/` from the repository.
- Leave Cloudflare Web Analytics switched off, or update the privacy notice in
  `credits.html`. Cloudflare free-plan limits: 20,000 files and 25 MiB per file.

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
