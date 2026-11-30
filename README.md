# The Grown-Up Egg Hunt

A one-page guide to throwing an Easter egg hunt for adults: the rules, 26 prize baskets, and what to put in the eggs.

Live at https://weprintmoney.github.io/adult-egg-hunt/

## Changing it

- `data/copy.json` holds the words.
- `data/items.json` holds the baskets, the egg fillers and their links. An item with an `asin` links to that Amazon listing, one with `search` links to an Amazon search, one with `url` links wherever you say, and one with only a `label` shows as something to pick up locally. `price` is only used to work out the rough "about $50 to $100" line; exact prices are never shown.
- `python scripts/check.py` checks the data, `python scripts/render.py` builds `site/index.html`.

Pushing to `main` checks, builds and publishes the page.
