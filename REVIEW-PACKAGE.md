# Review package: dev/content-engine (not merged, not deployed)

Branch head 765ba95 (plus this file). `main` is unchanged at 02d81f3.

## 1. What improved in this round
* `/downsizing/` rewritten around the 12 questions a long-time homeowner asks; each section opens with a direct answer, then detail, then a next step. Added emotional framing, an actionable "start this week" step, an honest "why plan this with me" section using only site-verified facts.
* `/buy-and-sell-at-the-same-time/` now covers the real fear (what if a closing falls through) and what to expect in a consultation.
* Four articles tightened; MO vs IL table corrected to match sources.
* Consultation is described as educational and no-obligation, with the five topics it covers.
* New in-body links from the seller guide FAQ, buyer guide and About page; the Resource Center and guides link to each other.
* Verification checklist, AI content spec and extended QA added.

## 2. Per-page assessment
| Page | Primary question | Intent | Unique value | Geography / evidence | Authority links | CTA | Assessment |
|---|---|---|---|---|---|---|---|
| /downsizing/ | How do I downsize my home in Greater St. Louis? | Plan | Whole decision in one place, MO and IL | City, County, Metro East; IRS and CFPB sources | all four articles, buy-and-sell, seller and buyer guides | Free downsizing consultation | Strong. Needs Gary's real stories to move from good to distinctive. |
| /buy-and-sell-at-the-same-time/ | Should I buy before I sell? | Decide | Timing options and the failed-closing risk | MO/IL contract timing, partly Gary-only knowledge | downsizing, buyer guide, net sheet | Free timing consultation | Strong; contract-timing claims need Gary's confirmation. |
| /resources/find-a-single-level-home/ | How do I find a single-level home? | Search | Search criteria beyond "ranch" | Local housing types | downsizing, buy-and-sell | Consultation | Good; would gain from local neighborhood examples Gary supplies. |
| /resources/using-home-equity-when-you-downsize/ | How can I use my equity? | Learn | Bridge-financing and net-proceeds framing | Sources: CFPB, IRS | downsizing, net sheet | Consultation | Good; no financing advice given, by design. |
| /resources/what-downsizing-costs/ | What does downsizing cost? | Budget | Both-sides cost list | MO/IL transfer tax differences | downsizing, net sheet | Consultation | Good; tax wording verified against IL sources. |
| /resources/downsizing-in-missouri-vs-illinois/ | MO or IL for my next home? | Compare | Direct comparison | Metro East vs City/County | downsizing, buyer guide MO/IL table | Consultation | Good; rates need a dated official source. |
| /resources/ | What guides are available? | Navigate | Hub, built from published content only | all | all | Consultation | Fine; no empty categories. |

No page competes with another: the guide owns the decision, each article owns one sub-question, and the articles link up to the guide. No search volume, rankings or AI recommendation data is claimed.

## 3. Case-study scenarios Gary should look for in past transactions
Each is a question or scenario; only real, approved files become case studies.
* **/downsizing/:** a seller who moved to a single-level home; one who rented back from the buyer; one who used equity from the old home for the next down payment; one who avoided moving twice.
* **/buy-and-sell-at-the-same-time/:** bought before selling; closed both on the same day or within days; negotiated extra possession time; a closing that moved and how it was handled; used a home-sale contingency.
* **find-a-single-level-home:** a buyer who needed a first-floor bedroom and bath; a villa or condo versus a ranch decision.
* **using-home-equity:** equity used toward the next purchase; a bridge or HELOC approach the lender confirmed.
* **what-downsizing-costs:** a closing statement comparing old and new costs (with permission).
* **MO vs IL:** a client who compared a Missouri and an Illinois home and what decided it.
* Also useful: first-time buyer and upsizer stories for the other authority pages.

Patrick Ferry's Digital Authority methodology: the engine follows what Gary's notes describe (authority pages, a key expertise page, per-client case studies linked to them). I have not seen the framework itself; sharing it would let me align the templates exactly.

## 4. Facts needing Gary's confirmation
See VERIFICATION-CHECKLIST.md. Most important: Metro East property tax rates (need a dated official source), Missouri transfer tax and disclosure statements, lead paint, mine subsidence outside the 34 counties, occupancy permit and county timing statements, and contract-form details only Gary knows. Disputed credentials are unchanged and absent from the new pages. Property tax relief programs are intentionally not published.

## 5. Validation
**Verified locally:** 24 original URLs preserved; 7 new pages; 22 sitemap URLs resolve; canonicals; internal links and anchors; JSON-LD valid and matches visible content; Netlify forms, reCAPTCHA and the Follow Up Boss tracker on every page; `/go/downsizing` rule present in `_redirects`; example files excluded; no webinar or placeholder text; no empty categories; heading order, alt text and unique ids; contrast of new colors (all above 5:1); engine tests pass; a throwaway case study published correctly and was then removed.
**Only confirmable after deployment:** the real 302 on `/go/downsizing`; form submissions, reCAPTCHA and email delivery; Follow Up Boss capture; Google Rich Results Test; Search Console sitemap submission; Netlify branch preview (not confirmed enabled).

## 6. Remaining issues
* The consultation link uses the existing Bookings meeting type until Gary creates the new one (change `SHORTLINKS['downsizing']`).
* `/terms/` and `/privacy/` are indexable but not in the sitemap (existing behavior).
* No real client stories or webinar yet, so those sections are absent by design.
* Open questions: University of Oregon graduation, Angelina's story, case-study clients and permission, whether to name property-tax-relief programs.

## 7. Pre-deployment checklist
1. Gary reads the seven pages and VERIFICATION-CHECKLIST.md and confirms or corrects each item.
2. Create the new Bookings meeting type and update the one setting.
3. Decide on `/terms/` and `/privacy/` in the sitemap.
4. Open a pull request; check the Netlify preview if enabled.
5. After approval, merge (one production deploy), then test the 302, form, reCAPTCHA, FUB tracking and sitemap submission.
6. Rollback: redeploy branch `restore/2026-12-19` or revert the merge.

## 8. Recommendation
Technically ready for a pull request and review; not yet ready for production. The blocking items are Gary's confirmation of the checklist claims and the Bookings meeting type. Content is publishable as soon as those are cleared.
