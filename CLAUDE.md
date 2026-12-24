# Notes for working on this repository

- Kolibri dark theme is a plugin for Kolibri, separate from Edugame Hub. README.md says how it works.
- **Never change Kolibri's own files,** or send anything to Learning Equality's repositories without the owner's permission.
- **Light with tidy channel cards off must look the same as Kolibri without the plugin,** and if a future Kolibri works
  differently, the plugin does nothing. The Checks workflow compares the two. Tidy channel cards are on by default, so
  Library's and Home's cards do differ in Light: the owner chose that. Nothing else may.
- Tidy channel cards are in `kolibri_dark_theme/cards.py`. The Checks workflow measures them from a small phone to a wide
  screen (`tests/channel_cards.py`). Leave the Device page's Channels tab and Coach as Kolibri has them.
- Colours are in `kolibri_dark_theme/colours.py`: text at least 4.5:1 against what's behind it, and the edges of things to
  press at least 3:1. `python -m pytest tests` measures them.
- The scripts are written by hand, with no build step.
- **This project's `status` issue has only its version, what's next, and what's done**, in under 2,000 characters.
  Anything still to do gets its own issue, and reference goes in `docs/` (togetherings-org/plans' README, "Current
  progress").
- **New issues** get the labels in togetherings-org/plans' README: `planned` or `idea`, `from-owner` or `from-claude`,
  and a kind when one fits (`bug`, `accessibility`, `translation`, `documentation`, `help wanted`).
- **Test pictures never go in the repository** (`screenshots/`, `kolibri-screenshots/`,
  `games-page-screenshots/`).
- Words people see: plain words, sentence case, active voice, and the Oxford comma in English lists.
- Every change: add to the CHANGELOG. **The version (`__version__`) changes only in the first pull request after a release
  is published** (check the latest release first), never again before the next one.
- Changes reach `main` through pull requests only; the owner merges and publishes releases (tag `vX.Y.Z`).
