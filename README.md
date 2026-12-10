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
