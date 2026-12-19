# Change log: downsizing authority build (branch `dev/content-engine`)

Restore point: branch `restore/2026-12-19` (production at commit 02d81f3).

## 2026-12-19
* Added `src/content_engine.py`: Markdown plus front matter content collection, validation, renderer, schema, sitemap and Resource Center logic (standard library only).
* `src/build_netlify.py`: loads content, renders engine pages through the existing page shell, merges them into the sitemap, adds nav items (Downsizing, Resources, Buy and Sell Together), homepage pathways band, `/go/downsizing` short link, a Downsize option on the contact form's "I'm looking to" field, and a sticky consultation card for downsizing pages.
* Structured data: the single RealEstateAgent block on every page is replaced by a linked graph (Organization, RealEstateAgent, Person with stable `@id`s). Credential values (job title, alumni) are unchanged.
* New content (7 URLs): `/downsizing/`, `/buy-and-sell-at-the-same-time/`, `/resources/`, and four articles under `/resources/`.
* Added `CONTENT-GUIDE.md`, example templates in `content/_examples/`, and tests in `tests/`.
* Not changed: existing page URLs and copy, forms and reCAPTCHA, Bookings link, Follow Up Boss tracker, disputed credentials.
