# <img src="icon.svg" alt="" width="32" height="32"> Kolibri dark theme

A dark theme for Kolibri, along with a setting to choose light, dark, or auto (matches device) per account. It also
tidies the channel cards on Library and Home, which can be turned off.

[What's next](https://faya.games/plans/#kolibri-dark-theme)

It's a Kolibri plugin. **Theme** appears in the account part of Kolibri's side menu, beside Profile and Change
language, with three choices:

- **Auto** (the default): light or dark, following the device's setting.
- **Light**: Kolibri's usual colours.
- **Dark**: light text on dark backgrounds, close to Kolibri's own look, with Kolibri's yellow highlights.

The same page has a checkbox, **Tidy channel cards**, on by default. On Library and Home, a channel's card is then only as
tall as what's in it, and the text is centred on the logo, in Light and Dark. With it off, the cards are Kolibri's own.

Each person's choices are kept with their Kolibri account on that device. A guest's choices, and the sign-in page's, are
kept in their browser (Auto and tidy cards until they choose).

## Install

Download the `.whl` file from the [latest release](https://github.com/togetherings-org/kolibri-dark-theme/releases/latest),
then install it into the same Python as Kolibri (Kolibri 0.19):

```
pip install kolibri_dark_theme-*.whl
kolibri plugin enable kolibri_dark_theme
kolibri manage migrate
```

Then restart Kolibri. To turn it off: `kolibri plugin disable kolibri_dark_theme`, and Kolibri is light again.

## How it works

- **No flash of the wrong theme:** every page's head loads a small script from the plugin, which knows who is signed in
  and what they chose. It works out Light or Dark (Auto asks the device) and marks `<html data-kolibri-theme>`, so the
  page and Kolibri's loading screen are dark from the first frame.
- **Kolibri's own colours:** right after Kolibri's core script, `apply.js` changes the colours that Kolibri's screens
  read (its theme tokens, palette, brand colours and app bar) before any screen is drawn. Kolibri 0.19 reads them once
  per page, so choosing another theme reloads the page, and Auto reloads when the device changes.
- **Tidy channel cards** are only a stylesheet ([`cards.py`](kolibri_dark_theme/cards.py)) that the same small script turns
  on, so changing them needs no reload. Every card in a row shares its rows inside (CSS subgrid), so the logos line up
  even when one title takes two lines. In a browser without subgrid (before Chrome 117), they line up only when the
  titles take the same number of lines.
- **Colours:** [`colours.py`](kolibri_dark_theme/colours.py), measured by `tests/test_contrast.py` against
  [Edugame Kit's rules](https://github.com/togetherings-org/edugame-kit/blob/main/docs/ACCESSIBILITY.md): text at
  least 4.5:1 against what's behind it, and the edges of things to press and highlights at least 3:1. There's no
  separate high-contrast mode.
- **Edugame Hub** follows Kolibri's theme inside Kolibri. **Games** in their frames (and HTML5 apps) still follow the
  device's setting when they're on Auto: the screenshots check measures what a game sees.

The scripts are hand-written, with the build-info files Kolibri looks for, so there's no build step. If a future
Kolibri changes how any of this works, they do nothing and Kolibri stays light.

## Checks

`python -m pytest tests` measures the colours. The Checks workflow also runs a real Kolibri with a learner, a coach
and an administrator, takes screenshots of the main screens, a channel, and a folder in Dark and Light at computer and
phone widths, measures the dark top bars of pages with a close or back button, and checks that Light, with tidy channel
cards off, looks the same as Kolibri without the plugin. It measures the tidy cards from a small phone (320 px) to a wide
screen, with one to four cards in a row, and in Arabic. It also builds the file for releases and installs it.

Publishing a release attaches that file to it (`tools/build_release.sh`, run by the Release workflow).

## What stays as it is

- **Content** shown in frames keeps its own colours: PDFs' pages, EPUBs, videos' players, HTML5 apps and H5P. Games follow
  the device's setting when they're on Auto.
- **Parts of Kolibri the plugin can't reach:** colours written into Kolibri's own scripts rather than its theme or
  stylesheets. The plugin changes the ones it found in Kolibri 0.19.5 (fixed light colours in the stylesheets, black
  sort arrows in tables, white icons on blue buttons); the screenshots check lists anything large that's still light
  (`still-light.txt`).
- **Kolibri versions:** the stylesheet fixes name Kolibri 0.19.5's own parts. On another version the theme still
  works, but some of those parts may be light again, and where the channel cards changed, they're Kolibri's own.
- **Channels elsewhere:** the Device page's Channels tab and Coach.

## Licence

[MIT](LICENSE).

---

Not made or endorsed by Learning Equality. Kolibri is their registered trademark.

Made by [Togetherings](https://github.com/togetherings-org) for [Faya Spot](https://github.com/togetherings-org/faya-spot).
