# Color guide for garyseid.com

One idea: **navy is the foundation, gold is the spotlight.** Gold marks the one thing a visitor should look at first. If it is on everything, it marks nothing. This mirrors how the webinar slides use gold.

## The palette

| Color | Hex | Role |
|---|---|---|
| Navy | #1C2F3E | Foundation: header, home hero, guide headers, closing band |
| Gold | #EDAE32 | The spotlight. On navy only (or as a button fill with navy text) |
| Red | #CF1140 | Quiet label on light backgrounds only. Same red as the "kw" in the KW Marquee logo |
| Sky blue | #7EB8C9 / #2F6F84 | Supporting interface: menu pill, river line, links, callout rules |
| White / warm gray | #FFFFFF / #F5F4F0 | Reading surfaces |

## The rules

1. **Gold goes on navy.** Gold on white is about 2:1 contrast and is unreadable, so it is never used as text on a light background.
2. **Red goes on light.** Red on navy is about 2.5:1, so it is never used on a navy band.
3. **One spotlight per screen.** Use gold for one of the following, not all at once:
   - One key word or phrase in a headline (for example, "either side" in the home headline). The rest of the headline stays white. The one exception: two parallel names ("St. Louis, Missouri" and "Metro East, Illinois") may both be gold.
   - Headlines on light backgrounds (the About and Contact pages) stay plain. Red is only for small labels.
   - The small label above a headline on a navy band (for example, "GUIDE · DOWNSIZING").
   - The main call-to-action button on a navy band (navy text on gold).
4. **Red is a small label, nothing more.** The small uppercase label above a heading on a light section (for example, "WHERE WOULD YOU LIKE TO START?"). Never red body text, red buttons or red backgrounds.
5. **On a light background, the main button is navy.** Gold would not stand out there, so navy carries the call to action on light sections.
6. **Dark mode:** red steps aside and the labels become gold, because red does not hold contrast on dark backgrounds.
7. **No new colors.** Anything else (status, warnings) uses the existing muted tones.

## How it is built

Colors are CSS variables in `src/template.html`: `--gold`, `--red`, and `--label` (red in light mode, gold in dark mode). The `.eyebrow` class (the small label) uses `--label` by default and gold inside navy areas. `.hl` marks a headline key word in gold. `.btn.primary` is gold. Contrast ratios: gold on navy 7.0:1, navy text on gold 8.5:1, red on white 5.5:1.

## Adding something new

- A new label above a headline: use `.eyebrow`. It picks the right color automatically.
- A headline key word on a navy band: wrap it in `<span class="hl">`, one phrase only.
- A new button: `.btn.primary` on navy, `.btn.dark` on light.
- If you are tempted to use gold or red a second time on the same screen, don't.

## Highlighting headlines

On the hand-built pages, wrap the phrase in `<span class="hl">`. On guides and articles in `/content`, add `h1_highlight: "phrase"` (or a list of two) to the front matter. The build fails if the phrase is not in the headline. Choose the words that carry the message, such as a place, the benefit or the turning point, never a whole sentence.
