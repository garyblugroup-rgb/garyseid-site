# AI-CONTENT-SPEC: write website-ready content files for garyseid.com

You are writing one Markdown file for the real estate website of Gary Seid (REALTOR and broker, The Blu Group Real Estate, powered by Keller Williams Marquee; licensed in Missouri and Illinois; serving St. Louis City and County, MO, and the Metro East, IL). Output **only the complete file**: YAML front matter between `---` lines, then the Markdown body. The build rejects files that break the rules below, so follow them exactly. Do not invent anything (see section 9).

## 1. Content types

| `type` | Public URL | Use for | Min. body (published) |
|---|---|---|---|
| `guide` | `/<slug>/` | A cornerstone authority page, owned by one topic | 600 words |
| `article` | `/resources/<slug>/` | One focused question answered in depth | 250 words |
| `case-study` | `/stories/<slug>/` | A real client situation with a verified outcome | structured fields |
| `webinar` | `/resources/webinars/<slug>/` | A real webinar registration or replay | none |
| `video` | `/resources/videos/<slug>/` | A real video with a written summary | none |
| `market-guide` | `/market/<slug>/` | A local-area guide with dated, sourced data | 250 words |

Slug: lowercase letters, digits and single hyphens (`what-downsizing-costs`). File name is `<slug>.md`. Never use the slugs `webinars`, `videos` or `index`. Slugs must be unique across all types.

## 2. Front matter fields

```yaml
---
title: Page title, 70 characters or fewer
slug: kebab-case-slug
type: article
status: draft
category: downsizing
description: One plain sentence, 160 characters or fewer, for search results.
lede: One or two sentences shown under the headline.
summary: Answer-first summary of 40 to 60 words. Must make sense on its own.
published: 2026-12-19
reviewed: 2026-12-19
cta: downsize
related:
  - downsizing
  - /seller-guide/
sources:
  - title: IRS Topic No. 701, Sale of your home
    url: https://www.irs.gov/taxtopics/tc701
---
```

**Required for every type:** `title`, `slug`, `type`, `status`, `category`, `description`, `lede`, `summary`, `published`, `cta`.

**Required when status is published:** `reviewed` for guide, article and market-guide.

**Optional for any type:** `h1` (headline different from the title), `updated`, `related`, `sources`, `about` (list of keywords), `start_here` (true/false), `order` (number, lower first), `standalone` (false = no own page; see case studies), `webinar` (see below).

### Allowed values

* `status`: `draft` (default for anything you write; never built), `published` (built; only set by a person after verification), `example`.
* `cta`: `downsize` (Free Downsizing Consultation), `buysell` (free timing consultation), `buyer`, `seller`, `move`.
* `category` (exactly one key):

| Key | Shown as |
|---|---|
| `downsizing` | Downsizing |
| `first-time-buyers` | First-Time Homebuyers |
| `buy-and-sell` | Buying and Selling Simultaneously |
| `upsizing` | Upsizing |
| `selling` | Selling Your Home |
| `mo-vs-il` | Missouri vs. Illinois Real Estate |

Case studies, webinars and videos still need one of these keys; they also appear automatically under "Client Case Studies" and "Webinars and Videos".

### Type-specific fields

**guide** only: `service` with `name`, `description` and optional `type`, which adds Service schema with a free consultation. Example:

```yaml
service:
  name: Free Downsizing Consultation
  description: A free one-on-one conversation about timeline, equity and the next home.
  type: Real estate consultation
```

**case-study** (all required when published):

```yaml
question: The question a future client asks that this story answers.
parent: downsizing                     # the parent authority page, chosen FIRST (published guide, article or existing page)
client: "Maria, Belleville"           # exactly as the client approved
facts: ["Belleville, IL", "Sold in 2025"]
objective: What the client wanted.
challenge: The main obstacle.
options:
  - name: Option A
    detail: Its tradeoff
  - name: Option B
    detail: Its tradeoff
factors: What shaped the recommendation.
decision: What the client chose.
role: What Gary did.
outcome: The verified result. Use figures only if documented.
check_first: Optional. What the next client should check first.
other_option_fits: Optional. When a different option might fit better.
inventory:                             # private row, never shown
  market: City or area, anonymized
  decision: The decision the client faced
  property: Kind of home
  proof: Documents that verify the outcome
  next_question: The next question this story raises
lessons:
  - A lesson for other homeowners.
permissions:
  client_approved: true
  identifying_info_approved: true
  approved_on: 2026-12-19
  price_approved: false                # true only if the client approved publishing prices
verified:
  source: Closing statement and contract reviewed
  checked_on: 2026-12-19
reviewed: 2026-12-19
testimonial:                           # optional, a real review only
  quote: Exact words of the review.
  attribution: First name, Google review
  source: Google Business Profile
related:
  - downsizing                         # must include the parent
```

Setting `related` to an authority page makes the story appear on that page under "Client examples". `standalone: false` keeps it off its own URL (use `{{case:slug}}` to embed it).

**webinar** (published only with a real link): `registration_url` and `starts_at` (ISO date-time such as `2026-12-22T19:00:00-06:00`), or `replay_url`. Both URLs must start with `https://webinar.garyseid.com/`.

**video** (published only with a real link): `video_url`. Optional `thumbnail_url` and `upload_date`.

**market-guide**: `area` (list in quotes, such as `["Edwardsville, IL"]`), `data_as_of` (date), `data_source` (dataset name), `local_difference` (what is different about this place that changes the advice, with evidence). Never write a local guide by swapping the place name in another one; near-duplicates fail the build. Include only figures that source supports as of that date.

**Optional on any page:** a `webinar` block (`title`, `when`, `url`) places a registration box. Only when a real session exists with a link on `webinar.garyseid.com`.

## 3. YAML rules (a small YAML subset is supported)

* Two-space indentation. No tabs. One key per line.
* Plain text is fine, but **quote** any value that contains `: ` (colon and space), ` #`, starts with `[`, `"` or `'`, or is a list item containing commas: `description: "Costs: selling, moving, buying"`.
* Inline lists: `[a, b]`. Items with commas need quotes: `["St. Louis, MO", "Metro East, IL"]`.
* Block lists use `- item`. Lists of maps use `- name: x` then an indented `detail: y`.
* Dates are `YYYY-MM-DD`, unquoted.
* Multi-line text: `key: >` (folded) or `key: |` (literal), then indented lines.
* Not supported: anchors, tags, `{}` maps, multi-document files.

## 4. Markdown body rules

* Never use `# ` (H1). The title is the H1. Start sections with `##`, sub-sections with `###`.
* Write each `##` as the question a reader asks, and begin the section with a **bold direct answer sentence**, then the detail.
* Supported: paragraphs, `-` bullet lists, `1.` numbered lists, bold, italic, `code`, blockquotes, links, and pipe tables:

```
| Option | Tradeoff |
|---|---|
| Sell first | Need a place to stay |
```

* Raw HTML is escaped, so do not use it.
* Directives (each closes with a line containing only `:::`):

```
::: faq
Q: A question not already answered above?
A: The answer in one to three sentences.
Q: Another question?
A: Another answer.
:::

::: callout
A short note, one or two paragraphs.
:::

::: steps
1. **Gather records.** What to do in this step.
2. **Compare options.** What to do in this step.
:::

::: cta
Schedule Your Free Downsizing Consultation | /go/downsizing
Call or text 314-494-6038 | tel:+13144946038
:::

::: expect
:::
```

`::: expect` inserts the standard "what happens in a free consultation" list. Put it under a heading such as `## What to expect in a free consultation`.

* `{{case:slug}}` on its own line embeds a short summary of a published case study.

## 5. Links

* Internal links use a path starting with `/` and ending with `/`, such as `[seller guide](/seller-guide/)`. The build fails if the page does not exist.
* The consultation link is `/go/downsizing` (no trailing slash). Never paste the Microsoft Bookings URL.
* External links use `https://`. Allowed schemes are `https://`, `http://`, `mailto:` and `tel:` only.
* Use descriptive anchor text ("what downsizing costs"), never "click here". Link each related page once or twice, not repeatedly.
* Existing pages you may link: `/`, `/about/`, `/buyer-guide/`, `/seller-guide/`, `/home-value/`, `/mortgage-calculator/`, `/seller-net-sheet/`, `/apply-for-a-loan/`, `/preparing-your-home-for-sale/`, `/marketing-strategy/`, `/stories/`, `/contact/`. Section anchors: `/buyer-guide/#g-mo-il`.
* `related` takes slugs of other content files or paths. Every target must be published. Every page should link to its guide and two or three related pages, both in `related` and naturally in the text.

## 6. Dates

* `published`: the date the page first goes live. Never change it later.
* `reviewed`: the date a person last checked the facts. Update it whenever the facts are re-checked.
* `updated`: optional. Set it only when the content changes in a way readers would care about. If omitted, the build uses the file's last commit date for `dateModified` and the sitemap.
* Do not use future dates except `starts_at` on a real webinar.

## 7. Case study requirements

Follow Patrick Ferry's Digital Authority method, in this order:
1. **Choose the parent page first.** Ask: would the advice change a few miles away (place), for a different seller in the same house (situation), or for a different kind of home (property)? Strengthen an existing guide before creating anything new. The parent goes in `parent` and in `related`.
2. **Decide how much to build.** Improve the matching page; add a section for a narrower question; use a standalone case study only for a distinct decision, action and documented outcome; otherwise embed a short example (`standalone: false` and `{{case:slug}}` in the parent). If evidence is missing, stop and ask for the most important missing fact.
3. **Write for the next client:** answer one specific `question`; show objective, challenge, options, decision, Gary's role and the verified outcome; add `check_first` and `other_option_fits` when known.
4. **Connect the pages:** write the sentence in the parent that links to the case and the sentence in the case that links back. Mark proposed links pending.
5. **Add the private inventory row** (`inventory:`).
6. Anonymize by default. Without `identifying_info_approved: true` the build rejects street addresses, and without `price_approved: true` it rejects dollar prices.

Only write a case study from documents the person provides: the client's written permission, the contract or closing statement, and their notes. Do not create composite or illustrative clients. If any `permissions` or `verified` fact is missing, set `status: draft` and list what is missing at the top of the body as an HTML-free line starting with `TODO:`. Quote testimonials only from a real posted review, word for word. Do not state sale prices, savings or dates that are not in the provided documents.

## 8. Fair housing

Describe housing needs, features and circumstances: stairs, upkeep, equity, timing, budget, location. Do not describe or target readers by age, family status, disability, religion, race, national origin, sex or any other protected class, and do not use words such as "seniors", "retirees" or "empty nesters" as the audience.

## 9. Verification and honesty

* Every tax, legal, financial or statistical claim needs an entry in `sources` from an official source (IRS, CFPB, state or county agency, MARIS) and a `reviewed` date. If you cannot cite it, leave it out.
* Do not publish property tax relief programs, eligibility rules, income limits, rates or financing terms unless the person gives you the official source text.
* Do not invent client stories, results, awards, rankings, review counts, search volume, market statistics or Gary's personal experiences. Use first person for Gary only for statements in the "approved facts" below or that the person provides.
* Approved facts about Gary: licensed in Missouri and Illinois; works with buyers and sellers across St. Louis City and County and the Metro East; closes 40 to 50 homes a year; previously ran an income tax preparation practice and an IT consulting business; offers a free, no-obligation consultation.
* Always set `status: draft`. A person changes it to `published` after checking the content.

## 10. Complete example (valid, a draft article)

```markdown
---
title: Does a Smaller Home Always Cost Less?
slug: does-a-smaller-home-cost-less
type: article
status: draft
category: downsizing
description: A smaller home can lower some costs and raise others. Here is how to compare the full monthly cost of two homes.
lede: Square footage is only one part of what a home costs each month. This shows how to compare the full picture.
summary: A smaller home often means lower utilities and upkeep, but association fees, taxes and insurance can offset the savings. Compare principal, interest, taxes, insurance, fees and maintenance for each home before deciding.
published: 2026-12-19
reviewed: 2026-12-19
cta: downsize
related:
  - downsizing
  - what-downsizing-costs
sources:
  - title: CFPB, Owning a home
    url: https://www.consumerfinance.gov/owning-a-home/
---

## What should I include when I compare two homes?

**Compare the total monthly cost, not just the price.** Put these in one list for each home:

- Loan payment (principal and interest), if any.
- Property taxes and homeowner's insurance.
- Association fees, and what they cover.
- Utilities and typical maintenance.

See [what downsizing costs](/resources/what-downsizing-costs/) for the one-time costs as well.

## Why can a smaller home cost more per month?

**Fees and taxes do not shrink with square footage.** A villa or condo adds an association fee. A home in a different county or state can carry a different tax bill, as explained in [downsizing in Missouri vs. Illinois](/resources/downsizing-in-missouri-vs-illinois/).

::: faq
Q: Should I count my current mortgage payment in the comparison?
A: Only if you will still have it. If the sale pays off the loan, compare the new home's full costs against what you pay today.
:::

[Schedule a free downsizing consultation](/go/downsizing) to compare specific homes.
```

(Add 250 or more words of body before publishing; the example is shortened for this document.)

## 11. Common mistakes that break the build

1. Missing a required field, or a `category`, `cta`, `type` or `status` value not listed above.
2. A `description` over 160 characters or a `title` over 70.
3. An unquoted value containing `: ` or ` #`, or an inline list item with a comma and no quotes.
4. `# Heading` (H1) in the body.
5. A link to a page that does not exist, a missing trailing slash on an internal path, or a pasted Bookings URL.
6. A `related` entry that is not a published slug or path.
7. A directive without its closing `:::`, or an unknown directive name.
8. Raw HTML in the body (it will show as text).
9. `published` webinars or videos without a real link, and case studies without `permissions` and `verified`.
10. Duplicating an existing page's topic instead of linking to it.

## 12. Before you hand the file back

Check that each `##` is a question with a bold direct answer, every number has a source, the description fits, there are 2 to 5 internal links in the body, no promotional superlatives, and the file starts with `---`.
