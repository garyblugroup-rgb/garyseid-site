# CONTENT-GUIDE: adding content to garyseid.com

New articles, guides, case studies, webinar resources, videos and local market guides are Markdown files in `/content`. The build turns each into a page with the site layout, SEO tags, canonical URL, breadcrumbs, structured data, sitemap entry, Resource Center listing, related links and the right consultation call to action. No code changes are needed to add content.

## 1. Architecture

| Piece | Role |
|---|---|
| `content/*.md` | One file per page. YAML front matter plus a Markdown body. |
| `content/categories.yml` | Resource Center categories. A category shows on `/resources/` only when it has published content. |
| `content/existing.yml` | Hand-built pages (from `src/template.html`) that are listed in the Resource Center. |
| `content/_examples/` | Templates, all `status: example`. Never built. Copy one to start. |
| `src/content_engine.py` | Standard-library-only parser, validator, renderer, schema and sitemap logic. |
| `src/build_netlify.py` | The existing build. It calls the engine and adds the pages to its existing page loop. |
| `src/template.html` | Unchanged source for the hand-built pages. |
| `tests/` | `test_engine.py` (parser/renderer) and `validate_site.py` (built-site checks). |

Existing pages, URLs, forms (Netlify Forms with reCAPTCHA), the Microsoft Bookings link and the Follow Up Boss tracker are untouched by the engine.

## 2. Content types, URLs and naming

| `type` | URL | Use for |
|---|---|---|
| `guide` | `/<slug>/` | Cornerstone authority pages. Few, long, and maintained. |
| `article` | `/resources/<slug>/` | Focused educational answers. |
| `case-study` | `/stories/<slug>/` | A real client situation with a verified outcome. |
| `webinar` | `/resources/webinars/<slug>/` | A real webinar registration or replay. |
| `video` | `/resources/videos/<slug>/` | An educational video with a written summary. |
| `market-guide` | `/market/<slug>/` | A local area guide with dated, sourced data. |

Slugs are lowercase words joined by hyphens, short, and describe the question the page answers (`what-downsizing-costs`). Never change a slug after publication. If you must, add a redirect in `_redirects` via the build script. Slugs `webinars`, `videos` and `index` are reserved. File name = slug + `.md`.

## 3. Front matter reference

Required for every published item: `title` (70 characters or fewer), `slug`, `type`, `status`, `category` (a key in `categories.yml`), `description` (160 characters or fewer; becomes the meta description), `lede` (one or two sentences under the headline), `summary` (answer-first, 40 to 60 words, shown as "The short answer"), `published` (YYYY-MM-DD), `cta`.

| Field | Notes |
|---|---|
| `status` | `published` (built), `draft` (not built, may be incomplete), `example` (template). Only `published` appears anywhere on the site. |
| `cta` | `downsize` or `buysell` (consultation band, Bookings via `/go/downsizing`), `buyer`, `seller`, `move` (existing bands). |
| `h1` | Optional headline if different from `title`. |
| `reviewed` | Required for guides, articles and market guides. The date a person last checked the facts. Displayed on the page. |
| `updated` | Optional. Drives `dateModified` and the sitemap `lastmod`. If omitted or `auto`, the file's last git commit date is used. |
| `related` | List of slugs or paths. Shown on this page, and this page is shown on the target automatically (links are bidirectional). Targets must exist and be published. |
| `sources` | List of `title` and `url`. Rendered as a Sources list. Required in practice for any tax, legal or financial claim. |
| `about` | Keywords for Article schema. |
| `service` | Guides only: `name`, `description`, `type`. Adds Service schema with a free consultation offer. |
| `faqs` | Not a field. Use the `::: faq` directive in the body (see below). |
| `start_here`, `order` | Resource Center ordering. `start_here: true` highlights a guide. |
| `webinar` | Optional `title`, `when`, `url` block that places a webinar box on the page. `url` must be on `https://webinar.garyseid.com/`. Omit it unless a real session exists. |
| `standalone` | `false` keeps the item off its own URL (used for case studies embedded with `{{case:slug}}`). |

Type-specific required fields:

* **case-study**: `client`, `facts`, `objective`, `challenge`, `options` (list of `name`, `detail`), `factors`, `decision`, `role`, `outcome`, `lessons`, `permissions` (`client_approved: true`, `identifying_info_approved`, `approved_on`), `verified` (`source`, `checked_on`), `reviewed`. Optional `testimonial` (`quote`, `attribution`, `source`, only a real review).
* **webinar**: `registration_url` (needs `starts_at`) or `replay_url`, both on `webinar.garyseid.com`.
* **video**: `video_url`. `thumbnail_url` and `upload_date` add VideoObject schema.
* **market-guide**: `area`, `data_as_of`, `data_source`.

The build fails with a message naming the file and field if anything required is missing or invalid.

## 4. Body syntax

Standard Markdown subset: `##`/`###` headings (never `#`, the title is the H1), paragraphs, bullet and numbered lists, pipe tables, blockquotes, bold, italic, links. Raw HTML is escaped. Links must be `/internal-path/`, `https://`, `mailto:` or `tel:`.

* Write each `##` heading as the question a reader asks, and open the section with a **bold direct answer**. Detail follows.
* `::: faq` with `Q:` / `A:` pairs renders an accordion and FAQPage schema. Use only for questions not already answered as headings.
* `::: callout` highlights a short note. `::: steps` takes lines like `1. **Title.** text`. `::: cta` takes `Label | /path` lines.
* `{{case:slug}}` on its own line embeds a short example from a published case study.

## 5. Internal linking rules

1. Every page links to its cornerstone guide and to two or three siblings (`related`).
2. Link to an existing hand-built page when it is the better answer (`/seller-net-sheet/`, `/preparing-your-home-for-sale/`) instead of duplicating it.
3. One page owns each topic. If a section would repeat another page, link to it.
4. Use descriptive link text, never "click here". The build checks that internal links resolve.

## 6. SEO, AEO and GEO standards

* One H1, a unique title and description, a canonical URL (generated).
* Lead with the direct answer, in the `summary` and again under each question heading. Assistants and search results quote these.
* Name the places (St. Louis City and County, Metro East, Missouri, Illinois) and the entities (the real organizations and agencies) plainly.
* Show who wrote it and when it was reviewed. Cite official sources for numbers.
* Structured data is generated from visible content only: Article, BreadcrumbList, FAQPage (when FAQs are visible), Service (guides), Event (only a real dated webinar), VideoObject (only with real thumbnail and date). Do not add review or rating markup by hand.

## 7. Verification requirements (before status: published)

1. Every statistic, tax rule, legal rule, program name and cost figure is checked against an official source (IRS, CFPB, state or county agencies, MARIS) and listed in `sources`. Set `reviewed` to the date you checked.
2. Claims about Gary's experience use only facts already on the site. No invented client counts, awards, results or testimonials.
3. Worked arithmetic examples are labeled hypothetical.
4. **Fair housing:** write about housing needs, property features and circumstances (stairs, upkeep, equity, timing). Do not target, describe or exclude by age, family status, disability or any other protected class.
5. Case studies need a real client, written permission, and an outcome checked against documents. No fictional or empty case studies.
6. Webinar dates and registration links come from the live webinar site. Never publish a placeholder date or a link that does not work.
7. Tax and legal sections end with a note to confirm with a professional (the Sources block adds one automatically).

## 8. How to add an article

1. Copy `content/_examples/example-article.md` to `content/<slug>.md`.
2. Fill in the front matter and write the body. Keep `status: draft` while working.
3. Preview with drafts: from `src/`, `python3 build_netlify.py --preview-drafts`. Draft and example pages are built with `noindex` for local review only.
4. Verify facts (section 7), set `status: published`, and set `reviewed`.
5. Build normally and run the checks (section 10).

## 9. How to add a case study

Process: `case-studies/CASE-STUDY-INTAKE.md` (interview, parent-page decision tree, permissions checklist, link sentences, tracking). Required in the front matter: `question`, `parent` (a published guide, article or existing page, also listed in `related`), `inventory` (private row), plus the existing fields. Optional: `check_first`, `other_option_fits`, `permissions.price_approved`. The build rejects a case study whose parent is missing, that has a street address or dollar price without approval, or that lacks the inventory row. Regenerate the reusable inventory with `python3 src/case_inventory.py` and keep qualified-inquiry counts in `case-studies/INVENTORY.csv`. Local market guides need `local_difference`, and near-duplicate local guides fail the build.

**The engine already supports case studies end to end; no template, navigation or code edits are needed.** Tested with a throwaway published file: a published case study gets its own page at `/stories/<slug>/`, a card on `/stories/`, an entry in the Resource Center "Client Case Studies" group, a sitemap entry, and a "Client examples" block on every page listed in its `related`. Case studies follow the Digital Authority approach: each one is tied to an authority page through `related`, answers a real question that page raises, and shows the situation, options, decision and verified outcome. `_examples/example-case-study.md` is a placeholder that is never built.

Copy `example-case-study.md`. Fill every field from real documents. Set `permissions.client_approved: true` only after written approval, and record the date. Keep real names out unless `identifying_info_approved: true`. Publish as a page or set `standalone: false` and embed with `{{case:slug}}`.

## 10. Build, preview and publish safely

```
cd src
python3 build.py                      # existing step (preview.html)
mkdir -p fnbuild && cp ../netlify/functions/links.mjs fnbuild/links.mjs
python3 build_netlify.py              # writes netlify/garyseid-site/
python3 ../tests/test_engine.py       # parser and renderer tests
python3 ../tests/validate_site.py netlify/garyseid-site   # links, canonicals, JSON-LD, sitemap, forms
cd netlify/garyseid-site && python3 -m http.server 8765   # preview at http://localhost:8765
```

Then copy the output to `/site` exactly as the README describes (`rm -rf ../site && cp -r netlify/garyseid-site ../site`, then remove `site/netlify` and `site/netlify.toml`). **Every push to `main` triggers a production deploy and costs Netlify credits.** Work on a branch, open a pull request, review, and merge to `main` only when you approve. To restore the previous production version, redeploy the `restore/2026-12-19` branch, or revert the merge commit.

### Directives added in the review round

* `::: expect` (empty body) renders the standard "what happens in a free consultation" list. It is used on `/downsizing/` and `/buy-and-sell-at-the-same-time/`.
* The consultation call to action goes through `/go/downsizing`.

### Where the dedicated consultation booking URL goes

When the new Microsoft Bookings meeting type exists, change **one value**: `SHORTLINKS['downsizing']` in `src/build_netlify.py`. Every call to action on the new pages, the sticky card and the in-body links point at `/go/downsizing`, which redirects to it. Until then it points at the existing working Bookings meeting type. Existing pages still use `/go/book` or the old URL directly and are unchanged.

### Related documents

* `AI-CONTENT-SPEC.md`: the brief to give an external AI assistant. Keep it in step with this guide.
* `VERIFICATION-CHECKLIST.md`: every legal, tax, financial, market and credential claim, with status.
* `tests/validate_site.py <site> --baseline <old build>` also checks that existing URLs survive, no placeholder or webinar text appears, heading order, alt text and duplicate ids.

## 11. Maintenance

Re-review each page at least yearly, or when rates, taxes or rules change. Update `reviewed`. Date-sensitive figures belong in `sources` with the date checked.
