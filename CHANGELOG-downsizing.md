# Change log: downsizing authority build (branch `dev/content-engine`)

Restore point: branch `restore/2026-12-19` (production at commit 02d81f3).

## 2026-12-19
* Added `src/content_engine.py`: Markdown plus front matter content collection, validation, renderer, schema, sitemap and Resource Center logic (standard library only).
* `src/build_netlify.py`: loads content, renders engine pages through the existing page shell, merges them into the sitemap, adds nav items (Downsizing, Resources, Buy and Sell Together), homepage pathways band, `/go/downsizing` short link, a Downsize option on the contact form's "I'm looking to" field, and a sticky consultation card for downsizing pages.
* Structured data: the single RealEstateAgent block on every page is replaced by a linked graph (Organization, RealEstateAgent, Person with stable `@id`s). Credential values (job title, alumni) are unchanged.
* New content (7 URLs): `/downsizing/`, `/buy-and-sell-at-the-same-time/`, `/resources/`, and four articles under `/resources/`.
* Added `CONTENT-GUIDE.md`, example templates in `content/_examples/`, and tests in `tests/`.
* Not changed: existing page URLs and copy, forms and reCAPTCHA, Bookings link, Follow Up Boss tracker, disputed credentials.

## 2026-12-19 (review round)
* Rewrote `/downsizing/` as a full guide with the 12 homeowner questions, bold direct answers, in-body links and a consultation section; revised `/buy-and-sell-at-the-same-time/` (new "if a closing falls through" and consultation sections) and the four articles; corrected the MO vs IL table to match sources.
* New `::: expect` directive, "Client examples" blocks, stories-index cards, reworked consultation CTA copy (educational, no obligation).
* Contextual links added to the seller guide FAQ, buyer guide and About page (`BODY_LINKS`).
* Added `VERIFICATION-CHECKLIST.md`, `AI-CONTENT-SPEC.md`; extended `tests/validate_site.py` (baseline preservation, placeholder and webinar text, heading order, alt text, redirect rule).
* Fixed a bug where `{{case:slug}}` embeds were wrapped in a paragraph.

## 2026-12-19 (final preparation)
* Final fact verification against official sources; revised wording on the MO vs IL page, downsizing guide and buy-and-sell page (see VERIFICATION-CHECKLIST.md). Removed generalized property tax rates, the "four to six weeks" claim and unverified Missouri radon and Illinois vehicle claims. Added Madison County to the mine subsidence statement.
* Patrick Ferry methodology alignment: case studies now require `question`, `parent` (validated, must be in `related`) and a private `inventory` row; optional `check_first`, `other_option_fits`; confidentiality checks for addresses and prices; local guides need `local_difference` and near-duplicates fail; `src/case_inventory.py`, `case-studies/INVENTORY.csv`, `case-studies/CASE-STUDY-INTAKE.md`.
* Added CREDENTIALS-FOR-CONFIRMATION.md.
