# soumya-leetcode — profile SVG service

Python WSGI + Vercel

- `vercel.json` maps public card URLs to [api/index.py](api/index.py). See [api/AGENTS.md](api/AGENTS.md).
- [portfolio/](portfolio/AGENTS.md) renders the seven live profile cards, including a separate mobile language layout. [assets/](assets/AGENTS.md) supplies the cat, studio, signature and Fraunces subset.
- `sync_portfolio.py` copies a fixed list of local profile modules and assets before deployment. The production function contains no bundled metric snapshots.
- `portfolio_sources.py` fetches public Linguist byte maps from the project links in the profile. The same ranking runs for live data and saved snapshots.
- [tests/](tests/AGENTS.md) verifies both sets of routes and their data sources.
- `profile_activity.py` draws GitHub activity and LeetCode streak cards from normalized snapshots.
- `profile_leetcode.py` draws difficulty statistics and individual earned medals.
- `profile_badge_icons.py` loads and validates official badge artwork; `profile_badge_art_cache.py` retains previously fetched thumbnails by canonical source URL.
- `profile_panels.py` combines profile facts with statistics in the dossier and highlights cards.
- `profile_theme.py` supplies SVG frames, colors and visitor-counter artwork.
- `requirements.txt` lists HTTP, HTML parsing and image dependencies. `README.md` documents routes and query parameters.
