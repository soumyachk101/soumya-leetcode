# api/

L2 | Parent: [../AGENTS.md](../AGENTS.md)

- `index.py` exports the WSGI application. It fetches profile records, selects a usable snapshot on upstream failures, calls the root renderers and sets response cache headers. The visitor counter uses the count from the upstream hit response.

- The badge route uses [profile_badge_icons.py](../profile_badge_icons.py) to fetch official badge assets and embed validated PNG artwork.

[PROTOCOL]: Update this header on change, then check AGENTS.md
