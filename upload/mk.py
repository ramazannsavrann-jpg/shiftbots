import re, json, sys
L = {"terrain_vol2": "models/terrain/LISTING_VOL2.md", "bases": "models/bases/LISTING.md", "deckbox": "models/deckbox/LISTING.md",
     "medieval": "models/fantasy/LISTING.md", "graveyard": "models/fantasy/LISTING_GRAVEYARD.md", "dungeon": "models/fantasy/LISTING_DUNGEON.md",
     "camp": "models/fantasy/LISTING_CAMP.md", "markers": "models/markers/LISTING.md", "scifi_tower": "models/dicetower/LISTING.md",
     "fantasy_tower": "models/dicetower/LISTING_FANTASY.md", "crypt_tower": "models/dicetower/LISTING_CRYPT.md"}
def sec(s, name):
    m = re.search(r"\*\*" + re.escape(name) + r"\*\*[^\n]*\n(.*?)(?=\n\*\*[A-Z][^*]{2,40}\*\*\s*\n|\n# |\Z)", s, re.S)
    return m.group(1).strip() if m else ""
k = sys.argv[1]; s = open(L[k]).read()
if k == "terrain_vol2":   # file has two listings; keep the first
    s = s.split("\n# ", 2)[0] if s.count("\n# ") else s
title = sec(s, "Title").splitlines()[0]
price = re.search(r"(\d+\.\d\d) EUR", s).group(1)
tags = sec(s, "Tags").splitlines()[0]
i = s.find("**Description**"); desc = s[i + len("**Description**"):].strip()
desc = re.split(r"\n\*\*Print settings field\*\*", desc)[0].strip()
det = sec(s, "Print settings").split("\n\n")[0] or "PLA, 0.2 mm layers, 2-3 walls, 10-15% infill, no supports."
print(json.dumps({"title": title[:180], "price": price, "tags": tags, "desc": desc, "det": det}))
