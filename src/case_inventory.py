#!/usr/bin/env python3
"""Print the reusable case study inventory (one row per published case study) as CSV.

Columns follow Patrick Ferry's row: Market | Decision | Property | Parent | Case URL or placement | Proof | Next question
plus Qualified inquiries (filled in by hand in case-studies/INVENTORY.csv, not here).
Usage: python3 src/case_inventory.py > case-studies/INVENTORY.csv   (then add inquiry counts by hand)
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import content_engine as ce

def main():
    site = ce.load_content()
    w = csv.writer(sys.stdout)
    w.writerow(['Market', 'Decision', 'Property', 'Parent', 'Case URL or placement', 'Proof', 'Next question', 'Qualified inquiries'])
    for p, it in sorted(site['items'].items()):
        if it.type != 'case-study' or it.preview_only:
            continue
        i = it.fm['inventory']
        placement = p if it.fm.get('standalone', True) is not False else 'embedded on ' + str(it.fm['parent'])
        w.writerow([i['market'], i['decision'], i['property'], ce.resolve_ref(site, it.fm['parent']), placement, i['proof'], i['next_question'], ''])

if __name__ == '__main__':
    main()
