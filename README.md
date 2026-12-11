# Soumya’s profile image API

Vercel routes these images to the Python WSGI entry point in `api/index.py`. The four `profile_*.py` modules in the project root draw the artwork from the fetched data.

| Image | Contents |
| --- | --- |
| `/card.svg` | LeetCode solved counts, difficulty bars, rank and longest streak |
| `/badges.svg` | Featured earned medal and dated badge ledger |
| `/streak.svg` | LeetCode calendar with active days, longest streak and solved count |
| `/github-heatmap.svg` | Daily contributions and weekly totals |
| `/github-streak.svg` | Current and longest GitHub streaks and total contributions |
| `/info-card.svg` | Engineering dossier and GitHub activity |
| `/highlights.svg` | Selected projects, recognition and profile statistics |
| `/visitor.svg` | Profile view counter |

Use `user` for the LeetCode username and `gh_user` for the GitHub username. Use `static=1` to disable motion. Cards use a 60-second cache. The visitor response disables caching.

## Telemetry motion

All eight profile images use one-time reveals when embedded as SVG images; the numbers are part of the rendered SVG, not animated counters. They remain readable with animations disabled. Use `static=1` for the still variant; the animated version also respects the viewer's reduced-motion setting.

Install `requirements.txt`, then run the offline renderer and route contract checks with `python -m unittest discover -s tests`. The GitHub profile at [soumyachk101/soumyachk101](https://github.com/soumyachk101/soumyachk101) embeds the eight public SVG routes at `soumya-leetcode.vercel.app`. This service fetches the live account data, or uses the existing snapshot fallback from that repository. The profile repository owns the layout and static SVGs; this service owns the live SVGs. A visual refresh does not create a GitHub commit for an accepted LeetCode solution.
