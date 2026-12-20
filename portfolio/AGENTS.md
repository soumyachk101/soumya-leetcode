# portfolio/

L2 | Parent: [../AGENTS.md](../AGENTS.md)

Run `python sync_portfolio.py` in the service root to sync the modules below from the adjacent profile checkout. Edit the profile originals first.

- `__init__.py` identifies the self-contained renderer package.
- `theme.py` supplies the SVG envelope, motion rules and system fonts.
- `profile_plate.py` formats counts, escapes labels and draws white panels.
- `bengal_print.py` embeds Fraunces 500 and draws the blue chart backgrounds.
- `kolkata.py` provides heading and background marks for the language sheet.
- `portfolio_art.py` loads the local signature, studio image and cat JPEG.
- `make_hero.py` combines GitHub and LeetCode data with the portfolio studio.
- `fetch_languages.py` selects public project links and ranks the top five languages by bytes and includes all remaining bytes in Other.
- `make_languages_card.py` draws the language record and matching list in desktop and stacked mobile layouts.
- `render_heatmap_svg.py` separates the yearly headline from daily and weekly statistics derived from visible cells.
- `render_leetcode_svg.py` compares solved counts with the tier catalogs.
- `render_streak_cards.py` draws the two activity panels from their respective snapshots.
- `render_leetcode_badges_svg.py` places earned artwork in the badge ledger. Live routes pass only validated images.

[PROTOCOL]: Update this header on change, then check AGENTS.md
