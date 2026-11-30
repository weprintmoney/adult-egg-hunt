"""Fail the build if the data would render a broken or misleading page."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
copy = json.loads((ROOT / "data" / "copy.json").read_text())
data = json.loads((ROOT / "data" / "items.json").read_text())
errors = []

ids = [b["id"] for b in data["baskets"]]
if len(ids) != 26 or len(set(ids)) != 26:
    errors.append(f"expected 26 distinct baskets, found {len(ids)} ({len(set(ids))} distinct)")
for missing in set(ids) ^ set(copy["baskets"]):
    errors.append(f"basket '{missing}' is in only one of copy.json / items.json")
sections = {s["id"] for s in data["sections"]}
for b in data["baskets"]:
    if b["section"] not in sections:
        errors.append(f"basket '{b['id']}' points at unknown section '{b['section']}'")
    if len(b["items"]) < 2:
        errors.append(f"basket '{b['id']}' has fewer than 2 items")
if len(data["rule_words"]) != len(copy["rules"]):
    errors.append("rule_words and rules have different lengths")
for key in data["egg_words"]:
    if key not in copy["egg_groups"]:
        errors.append(f"egg group '{key}' has no words in copy.json")

everything = [i for b in data["baskets"] for i in b["items"]] + [i for g in data["eggs"].values() for i in g]
for i in everything:
    if not i.get("label"):
        errors.append(f"item with no label: {i}")
    if i.get("asin") and not re.fullmatch(r"[A-Z0-9]{10}", i["asin"]):
        errors.append(f"bad ASIN on '{i.get('label')}': {i['asin']}")
    if i.get("url") and not i["url"].startswith("https://"):
        errors.append(f"non-https link on '{i.get('label')}'")
if not re.fullmatch(r"[a-z0-9]+-20", data["tag"]):
    errors.append("affiliate tag looks wrong")
if "affiliate" not in copy["disclosure"].lower():
    errors.append("the affiliate disclosure is missing")

if errors:
    print("\n".join("FAIL: " + e for e in errors))
    sys.exit(1)
print(f"ok: 26 baskets, {len(everything)} items, {sum(1 for i in everything if i.get('asin'))} direct Amazon links")
