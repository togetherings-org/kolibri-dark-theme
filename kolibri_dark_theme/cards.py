"""Tidy channel cards: the channels on Learn's Library and Home pages, in Light and Dark.

Kolibri 0.19.5 gives these cards a fixed height (270 px on Library, 218 px on Home), and centres the logo in a box
taller than the text beside it, so the two don't line up. With this on, a card is as tall as what's in it: the title
on top, and the logo and the text below it, centred on each other. The count of coach resources, which only coaches
and administrators see, goes under the logo without moving anything.

It's only a stylesheet, for <html data-kolibri-cards="tidy">, which the head script (views.theme_script) sets, so
with the setting off the cards are exactly Kolibri's. The names in [data-v-...] are Kolibri's own for its components,
and change whenever a component does, so on a Kolibri where these cards are different, this changes nothing.
"""

ON = "[data-kolibri-cards=tidy]"

# Kolibri's components (kolibri/plugins/learn/frontend/views)
GRID = "[data-v-30388371]"  # ChannelCardGroupGrid.vue: Library's cards, and other libraries' cards
CARD = ".card-main-wrapper[data-v-3f8de5d6]"  # ChannelCard.vue
HOME = ".base-channel-card[data-v-67df9090]"  # cards/BaseChannelCard.vue

CELL = GRID + ">.pure-g>.grid-item"
SPACE = 14  # px above and below the title, and under the logo
LOGO_HEIGHT = 74  # px: as tall as Library's four lines of text


def _logo_width(quarter):
    """A quarter of the card, as in Kolibri (59 px on a computer), but no larger on wide cards than a square logo as
    tall as the text."""
    return "clamp(48px,%s,%dpx)" % (quarter, LOGO_HEIGHT)


# Three rows inside something that has the card's rows from its parent: the title, the logo and text, and the count.
# A browser without subgrid (before Chrome 117) ignores the second value: the cards are the same, but when one title
# takes two lines, only its own logo and text move down.
ROWS = ("display:grid;grid-row:span 3;grid-template-columns:minmax(0,1fr);"
        "grid-template-rows:auto auto 1fr;grid-template-rows:subgrid")

RULES = [
    # Library's rows of cards. Kolibri still says how many cards go in a row (its pure-u classes: 1, 2, 3 or 4). Every
    # card in a row shares the same three rows inside, so the logos line up also when only some titles take two lines
    # or only some cards have a count, and the cards are equally tall.
    (GRID + ">.pure-g", "display:grid;grid-template-columns:repeat(24,minmax(0,1fr))"),
    (".library-item>.pure-g>%s:not(.grid-item)" % GRID, "width:100%"),
    (CELL, "width:auto"),
    (CELL + ".pure-u-24-24", "grid-column:span 24"),
    (CELL + ".pure-u-12-24", "grid-column:span 12"),
    (CELL + ".pure-u-8-24", "grid-column:span 8"),
    (CELL + ".pure-u-6-24", "grid-column:span 6"),
    ("%s,%s>div,%s,%s>div:not(.explore)" % (CELL, CELL, CARD, CARD), ROWS),
    # Library's card: its height, title, and icon for a channel in another library (in the free corner by the title)
    (CARD, "min-height:0!important;max-height:none;padding-bottom:%dpx" % SPACE),
    (CARD + " .title", "margin:0 0 12px;padding-top:%dpx;padding-bottom:%dpx" % (SPACE, SPACE)),
    (CARD + " .title+div", "display:grid"),
    (CARD + " .card-thumbnail-wrapper", "width:100%%;height:%dpx;border-bottom:0" % LOGO_HEIGHT),
    (CARD + " .wifi-icon", "top:0;bottom:auto;padding:%dpx 16px" % SPACE),
    (CARD + " .explore", "min-height:0;grid-row:span 3"),
    # The count, centred under the logo
    (CARD + " .coach-content-label",
     "position:relative;left:auto;right:auto;bottom:auto;justify-self:start;width:max-content;margin-top:4px;"
     "margin-inline-start:calc(16px + %s/2);transform:translateX(-50%%)" % _logo_width("25% - 20px")),
    ("html[dir=rtl] %s .coach-content-label" % CARD, "transform:translateX(50%)"),
    # Home's card
    (HOME, "display:flex;flex-direction:column;height:auto;padding:%dpx 16px" % SPACE),
    (HOME + " .title", "margin:0 0 %dpx" % SPACE),
    (HOME + " .content", "display:grid;flex:1;padding:12px 16px 0"),
    (HOME + " .channel-thumbnail-wrapper", "height:%dpx" % LOGO_HEIGHT),
    # Both: the logo and the text, centred on each other
    ("%s .pure-g,%s .pure-g" % (CARD, HOME),
     "display:grid;grid-template-columns:%s minmax(0,1fr);column-gap:16px;align-items:center;"
     "align-content:stretch;min-height:%dpx;"
     "margin:0!important" % (_logo_width("(100% - 48px)/4"), LOGO_HEIGHT)),
    ("%s .pure-g>.grid-item,%s .pure-g>.grid-item" % (CARD, HOME), "width:auto;padding:0!important"),
    # Without this, a line of text keeps a few pixels under it, and sits too high
    ("%s .title span,%s .pure-g>.grid-item:last-child span,%s .title span,%s .pure-g>.grid-item:last-child span"
     % (CARD, CARD, HOME, HOME), "vertical-align:top"),
]


def _on(selector):
    return selector.replace("html", "html" + ON, 1) if selector.startswith("html") else "html%s %s" % (ON, selector)


def css():
    """Only for browsers that know clamp() (Chrome 79, Firefox 75, Safari 13.1); others keep Kolibri's cards."""
    return "@supports (width:clamp(1px,2px,3px)){%s}" % "".join(
        "%s{%s}" % (",".join(map(_on, selectors.split(","))), rules) for selectors, rules in RULES)
