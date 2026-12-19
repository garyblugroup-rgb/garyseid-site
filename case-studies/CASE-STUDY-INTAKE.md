# Case study intake (follows Patrick Ferry's Digital Authority Case Study Guide)

Draft only. Nothing here publishes. Work in this order and stop when evidence runs out.

## 1. Get the story (anonymized notes or a voice memo)
Where was the property and what kind was it? What did the client want? What made that hard? What were the options? What did you notice that changed your advice? Which option did the client choose and why? What did you do? What happened (documented)? Which details are cleared for public use?

## 2. Choose the parent page FIRST
Write the question the next client asks before hiring you. Then ask:

| Test | If yes | Parent |
|---|---|---|
| Place: would my advice change a few miles away? | Strengthen the local page | existing local page |
| Situation: would another seller in that house need a different plan? | Strengthen the situation guide | /downsizing/ or /buy-and-sell-at-the-same-time/ |
| Property: would a different kind of home change the work? | Start with the property guide | existing guide or article |
| Combination: do I need both place and situation to explain it? | Only then consider a new page, and only if you can show what changes locally and clients keep asking | decide with Gary |

Record the answer in the draft's `parent:`. It must be an existing published page.

## 3. Decide how much to build
1. Improve a matching existing page first.
2. Add a section or question to it for a narrower question.
3. A standalone case study only for a distinct decision, action and documented outcome.
4. Otherwise embed a short example (`standalone: false` and `{{case:slug}}` in the parent).
5. If even that lacks evidence, stop and ask the most important missing question.
Never create city-name swap pages. A local guide needs `local_difference` evidence.

## 4. Permissions and privacy (private checklist)
- [ ] Written client approval and date (`permissions.client_approved`, `approved_on`)
- [ ] Identifying details approved? (`identifying_info_approved`) Otherwise no name, address, photo, or identifying combination
- [ ] Prices approved? (`price_approved`) Otherwise no dollar amounts
- [ ] Quote is exact and from a real review (`testimonial`)
- [ ] Outcome checked against a document (`verified.source`, `checked_on`)

## 5. Write the link sentences
Source page, placement, linked words, destination. Example: in the downsizing guide under timing, link "See how one seller made room for a weekend move" to the case URL. On the case page, link back to the parent guide and to the consultation.

## 6. Track qualified inquiries
In the new Bookings meeting type, add a required question: "Which page or story brought you here?" When someone books, add one to the "Qualified inquiries" column of `case-studies/INVENTORY.csv` for that case's row (or the parent page). Review monthly. Never promise rankings or AI citations.

## 7. Add the inventory row
Fill the `inventory:` block in the front matter, then run `python3 src/case_inventory.py` to regenerate the row: Market | Decision | Property | Parent | Case URL or placement | Proof | Next question.
