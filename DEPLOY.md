# Robbins Loft Fitness — static site deploy notes

`robbins-fitness-static-site.zip` is the production site (the contents of `dist/`). Upload the **contents** of the zip to the web root.

## Option A: GoDaddy cPanel / Web Hosting (Apache)
1. cPanel → File Manager → `public_html/` (back up or remove the WordPress files first).
2. Upload the zip, then Extract it so that `index.html`, `.htaccess`, `assets/`, `tell-a-friend/` sit directly in `public_html/`.
3. `.htaccess` forces HTTPS, sends `robbinsfitnesscenter.com` to `www.`, and 301-redirects the retired WordPress URLs.

## Option B: Netlify or Cloudflare Pages (free)
1. Drag the unzipped folder into Netlify Drop, or create a Cloudflare Pages project and upload it.
2. `_redirects` handles the retired WordPress URLs.
3. In GoDaddy DNS: point `www` (CNAME) to the host's address and set the root domain to forward to `https://www.robbinsfitnesscenter.com`.

## After go-live
- Google Search Console: submit `https://www.robbinsfitnesscenter.com/sitemap.xml`.
- Check the YouTube video, Google Map, ManyChat chat widget and "Sign Up!" links on the live domain.

## Tell-a-friend form
The form is built and validates, but sends nowhere yet (by request: no Resend yet). Until it's connected, a visitor who submits sees "Online sending is not available yet. Please call 989.720.2348…".
To connect it later, set `FORM_ENDPOINT` at the top of `assets/js/site.js` to the endpoint URL. It POSTs JSON: `{first, last, email, phone, form: "tell-a-friend"}`, then shows "Thanks for contacting us" and returns to the home page like the original.

## Retired WordPress URLs (301 → home page)
/about/, /contact/, /blog/, /create-your-website-with-blocks/, /sample-page/, /2021/03/hello-world/, /category/uncategorized/, /author/robbinswebaccess/, /feed/, /comments/feed/.
These were unused WordPress starter pages ("Hello world!", "You might be an artist…", demo block page with broken images). To keep any of them as pages, remove its line from `src/redirects.json` and add a page to `src/content/`.

## Rebuilding
Edit `src/content/*.body.html`, `src/content/*.json`, or `src/assets/`, then run `python3 build.py`. That regenerates `dist/` (production) and `preview/` (local preview only, never deploy it).
