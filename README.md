# The Stoop — website

Marketing site for The Stoop, a Pittsburgh digital advertising and influencer
marketing agency: **[thestooppgh.com](https://thestooppgh.com)**.

Plain HTML, CSS and JavaScript. No build step, no framework.

## Deploy

Every push to `main` deploys to GitHub Pages through
`.github/workflows/deploy-pages.yml` (about a minute). GitHub Pages serves
`/contact` from `contact.html`, so extensionless links work. A finished
"Build Drive galleries" run also triggers a deploy, since the commits it
pushes don't count as pushes.

The deploy publishes a staged copy of the site, not the repo: every tracked
file except `scripts/`, `.github/`, `README.md` and `.gitignore`. Before it
uploads, `scripts/check_site.py` checks the staged copy and fails the deploy
if a page, the stylesheet, the sitemap or the web manifest points at a local
file that isn't in it. Run the same check locally with
`python3 scripts/check_site.py <dir>` on a staged copy.

After changing `assets/css/site.css` or `assets/js/site.js`, bump the `?v=`
on every page's `<link>`/`<script>` so browsers fetch the new file.

## Layout

| Path | What it is |
|---|---|
| `index.html` | Homepage |
| `contact.html` | The only contact page and inquiry form (`/contact`) |
| `services/*.html` | One page per service; buttons link to `/contact?service=<slug>` |
| `services/thank-you/*.html` | Post-submit pages, one per service (noindex) |
| `services/contact.html` | Forwards old links to `/contact` |
| `services/index.html` | Services page: all eight services with who each is for, price and an example. Prices repeat `pricing.html`; change both |
| `blog/15-fitness-creators-267k-views.html`, `services/creator-coaching.html`, `services/thank-you/creator-coaching.html` | Forward URLs renamed in April 2026 to their new pages. Like `services/contact.html` they carry no analytics and are noindex, so leave them out of site-wide tracking or lead-event edits |
| `work/` | Case study index and case studies |
| `blog/` | Blog index, posts, `feed.xml` |
| `founder`, `faq`, `pricing`, `process`, `reviews`, `policy` | Other pages |
| `404.html` | Served at any missing path. A missing root-level page that exists under `blog/`, `work/` or `services/` (e.g. `/cross-brand-partnerships-guide.html`) forwards there; all its local links are root-absolute |
| `assets/css/site.css`, `assets/js/site.js` | Shared styles and behavior |
| `assets/js/contact.js` | Contact form behavior |
| `assets/images/covers/` | Case study covers, JPEG + WebP, 800px and 1600px |
| `assets/images/drive/` | Photos copied from Google Drive, with WebP thumbnails in `thumbs/` |
| `sitemap.xml`, `robots.txt`, `llms.txt`, `llms-full.txt` | Search and AI crawlers |
| `scripts/` | Maintenance scripts (below); in the repo, not on the site |

## Contact form and leads

`/contact` is a native HTML form. GoHighLevel's External Tracking script
(on every page, loaded after `site.js`) captures the submit and creates
the contact in GHL; fields are mapped to GHL contact fields in GHL.

- Required: first name, last name, email, phone, service. Optional:
  motivation, how they found us, and "Other" details.
- **Dropdown values must match the GHL custom field options exactly**
  (e.g. "Website Design & Development"), or GHL drops the value.
- `?service=<slug>` pre-selects the service; after submitting, the visitor
  goes to `services/thank-you/<slug>.html` ("Other" uses `contact.html`).
- Each thank-you page fires the GA4 `generate_lead` event once per session.
- If GHL's script can't load (e.g. an ad blocker), the form shows the
  email/phone fallback instead of submitting.

## Analytics and tags

Each page's `<head>` sets the Google Consent Mode v2 defaults (storage denied
for EEA/UK/Swiss visitors, granted elsewhere). `assets/js/site.js` then loads
the tags listed in its `TAGS` setting:

- `ga4`: the GA4 measurement ID (`G-L3QFSMDD86`).
- `gtm`: a Google Tag Manager container ID. Empty, because the container the
  site used (`GTM-PWLD85D9`) has no tags in it and cost every page about
  118 KB. If you start using it, don't add a GA4 tag for the same ID in GTM:
  pageviews would count twice.
- `chat`: a GoHighLevel chat widget ID. Empty, because the old widget ID is no
  longer valid. Paste a new one here to put chat on every page.

They load at the visitor's first scroll, tap, key press or mouse move, or 3.5
seconds after the page has loaded, so they don't slow the page down. A visit
that ends sooner than that, with no scroll or tap, isn't counted. If someone
clicks through before GA4 is up, the next page also sends the first page's
view, so the visit keeps its landing page and source.

Thank-you pages and `404.html` carry the GA4 tag in their own `<head>`, so
`generate_lead` never waits. GoHighLevel's External Tracking script is on
every page and isn't delayed either.

## Scripts

| Script | When to run |
|---|---|
| `scripts/build_galleries.py` | Rebuilds case study galleries from Drive folders (the "Build Drive galleries" GitHub Action; manual trigger). See `scripts/README.md`. |
| `scripts/localize_drive_images.py` | Copies Drive-hosted images and video posters into the repo (runs in that Action). |
| `scripts/make_thumbs.py` | Builds WebP thumbnails for gallery tiles and fills in image sizes (runs in that Action). |
| `scripts/image_sizes.py --write` | After adding images to a page: gives each `<img>` its file's width and height, so nothing jumps while the page loads. |
| `scripts/gallery_alt.json` | Hand-written alt text for gallery photos, keyed by Drive file id. |
| `scripts/hero_loop.json` | The homepage background video's cut list (Drive file, start, length, crop anchors). Edit it on a branch and push: the "Build hero loop" Action downloads the clips, rebuilds `assets/video/` and commits it to that branch. Its `scout` list writes contact sheets to `_scout/` for picking shots; empty it before merging. |
| `scripts/sitemap_lastmod.py --write` | After content changes: sets each sitemap `<lastmod>` from the page's schema dates and lists its images. Update the page's `dateModified` and its visible "Updated" date first. |
| `scripts/drive_export.py` | Exports chosen Drive frames, images and trimmed clips (the "Export Drive stills" Action; manual trigger, runs on the dispatching branch). Its list is `scripts/drive_export.json`. |
| `scripts/check_site.py <dir>` | Run by the deploy on the staged site: fails if a development path was staged or a local link would 404. |

## Brand

True black, white and Tangerine Yellow (`#FFCC00`). Fonts are self-hosted:
Anton for headlines, Outfit for body text.
