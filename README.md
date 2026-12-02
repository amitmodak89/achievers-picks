# Achievers Picks

Amazon Associates site for Achievers Technology — https://picks.achieverstechnology.com (GitHub Pages).

All content lives in `build.py` (PICKS and GUIDES). Every Amazon link is built from the single `TAG`
tracking ID; the build refuses to write pages if any link is missing it.

    python3 build.py      # regenerate HTML, sitemap.xml, robots.txt
    python3 -m http.server 5191   # preview at http://localhost:5191

To link a specific product, copy its ASIN from Amazon SiteStripe and set `"asin": "B0..."` on the item.
