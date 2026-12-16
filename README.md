# robbinsfitnesscenter.com

Static rebuild of the Robbins Loft 24hr Fitness Center website (formerly WordPress).

- `src/` — page content (`src/content/`), CSS, JS, fonts, images, redirects
- `build.py` — generates the site into `dist/`
- `dist/` — the deployed site (committed, so Cloudflare Pages needs no build step)

## Cloudflare Pages settings
- Framework preset: None
- Build command: *(leave empty)*
- Build output directory: `dist`

## Editing
Change files in `src/`, run `python3 build.py`, commit `src/` and `dist/` together, push. Cloudflare deploys on every push to `main`.

See `DEPLOY.md` for hosting, DNS and form notes.
