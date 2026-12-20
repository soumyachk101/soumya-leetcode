# Soumya’s profile image API

Vercel routes these images to the Python WSGI entry point in `api/index.py`. The GitHub profile uses the following paths. These always use GitHub account `soumyachk101` and LeetCode account `soumya-chk101`.

| Portfolio route | Data source |
| --- | --- |
| `/portfolio/hero-sc.svg` | GitHub and LeetCode fetched concurrently |
| `/portfolio/contrib-heatmap.svg` | GitHub calendar and weekly totals |
| `/portfolio/streak-card.svg` | GitHub streaks and recent daily counts |
| `/portfolio/leetcode-card.svg` | LeetCode solved counts and ranking |
| `/portfolio/leetcode-streak.svg` | LeetCode calendar |
| `/portfolio/leetcode-badges.svg` | Earned badges and validated official icons |
| `/portfolio/languages-card.svg` | Language record and byte counts for the linked public projects |
| `/portfolio/languages-mobile.svg` | The same record and list stacked for narrow screens |

The GitHub cards display the yearly total reported by GitHub. Streaks, daily means and weekly totals use the visible calendar cells. Their sum can differ from the yearly headline.

Each language share uses all bytes reported by GitHub Linguist for the selected public repositories. The chart lists the five largest languages and groups the rest under Other. The colors on the record match the list. Both layouts use the same data.

The function refreshes on demand. Responses advertise a 60-second cache. Warm instances reuse activity records for 60 seconds and public language records for five minutes. GitHub's image proxy can cache the pictures independently. Set `static=1` for a motion-free rendering.

When the upstream is unavailable, the function tries recent cached data or the public profile's last successful snapshot. Language snapshots expire after 24 hours. The renderer shows an unavailable response if it cannot obtain a valid record.

To update the artwork, check out the profile next to this service as `../soumyachk101`, then run `python sync_portfolio.py`. Review the package and asset changes before deploying. Rendering never downloads executable code.

## Classic routes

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

Install `requirements.txt`, then run the offline renderer and route contract checks with `python -m unittest discover -s tests`. The GitHub profile at [soumyachk101/soumyachk101](https://github.com/soumyachk101/soumyachk101) embeds seven portfolio cards with a mobile language variant and links to the classic cards separately. This service fetches the live account data, or uses the existing snapshot fallback from that repository. The profile repository owns the layout and static SVGs; this service owns the live SVGs. A visual refresh does not create a GitHub commit for an accepted LeetCode solution.
