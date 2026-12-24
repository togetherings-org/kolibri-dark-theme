"""The dark theme's colours meet Edugame Kit's contrast rules (its docs/ACCESSIBILITY.md, from WCAG 2.2 1.4.3 and
1.4.11): text at least 4.5:1 against what's behind it, and the edges of things to press and highlights at least 3:1.
Each pair is a place where Kolibri's screens put one colour on another. Plain Python, no Kolibri needed."""
import pytest

from kolibri_dark_theme import colours as c

T, P, B = c.TOKENS, c.PALETTE, c.BRAND
GREY = P["grey"]


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


BACKGROUNDS = {"page": c.PAGE, "surface": c.SURFACE, "hover": GREY["v_200"]}
TEXT_TOKENS = ["text", "annotation", "primary", "primaryDark", "link", "error", "incorrect", "success", "correct",
               "coachContent", "progress", "loading", "topic"]

TEXT_PAIRS = [(t, T[t], name, bg) for t in TEXT_TOKENS for name, bg in BACKGROUNDS.items()] + [
    ("app bar text", c.APP_BAR_CONFIG["textColor"], "app bar", c.APP_BAR),
    ("a channel's top bar: title and button", c.TOP_BAR["text"], "the bar", c.TOP_BAR["background"]),
    ("a channel's top bar: button under the pointer", c.TOP_BAR["text"], "its hover", c.TOP_BAR["hover"]),
    ("button text", T["textInverted"], "primary button", T["primary"]),
    ("active menu item", T["primaryDark"], "its highlight", GREY["v_200"]),
    ("text", T["text"], "blue tint (selected rows)", B["primary"]["v_100"]),
    ("text", T["text"], "yellow tint", B["secondary"]["v_100"]),
    ("snackbar text", T["textInverted"], "snackbar (text colour)", T["text"]),
    ("app bar tab under the pointer", c.APP_BAR_CONFIG["textColor"], "its hover", B["secondary"]["v_600"]),
    ("grey text v_700", GREY["v_700"], "surface", c.SURFACE),
    ("typed text", T["text"], "text field", c.FIELD),
    ("text field label", T["annotation"], "text field", c.FIELD),
    ("grey text v_800", GREY["v_800"], "surface", c.SURFACE),
]

def over(rgb, alpha, base):
    """A tint of rgb at alpha laid over the base colour, as the browser draws it."""
    b = [int(base.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join("%02X" % round(alpha * c + (1 - alpha) * d) for c, d in zip(rgb, b))


# The parts of Kolibri's stylesheets with fixed light colours that the dark theme changes (colours._rules).
TEXT_PAIRS += [
    ("tooltip and tour text", c.TEXT, "tooltip", c.RAISED),
    ("date picker text", c.TEXT, "date picker", c.SURFACE),
    ("help text under a field", T["annotation"], "surface", c.SURFACE),
    ("a field's error", T["error"], "text field", c.FIELD),
    ("a field's label under the pointer", c.TEXT, "text field", c.FIELD),
    ("menu icon", T["annotation"], "menu", c.SURFACE),
    ("round icon button", T["annotation"], "its background", GREY["v_200"]),
    ("Device page's warning", c.TEXT, "its background", c.WARNING_SOLID),
    ("Android bottom bar text", c.TEXT, "the bar", c.APP_BAR),
    ("a drop-down list's chosen value", c.TEXT, "text field", c.FIELD),
    ("a field's placeholder", T["annotation"], "text field", c.FIELD),
    ("user-type badge", T["textInverted"], "the badge", T["annotation"]),
    ("menu item", c.TEXT, "menu item under the pointer", GREY["v_200"]),
] + [
    ("%s alert text" % kind, c.TEXT, "%s tint" % kind, over(a["tint"], 0.12, c.SURFACE)) for kind, a in c.ALERT.items()
] + [
    ("%s alert's link" % kind, a["colour"], "%s tint" % kind, over(a["tint"], 0.12, c.SURFACE)) for kind, a in c.ALERT.items()
]

EDGE_PAIRS = [
    ("open tab's line", c.HIGHLIGHT, "app bar", c.APP_BAR),
    ("focus outline", T["focusOutline"], "page", c.PAGE),
    ("focus outline", T["focusOutline"], "surface", c.SURFACE),
    ("focus outline", T["focusOutline"], "a channel's top bar", c.TOP_BAR["background"]),
    ("primary button", T["primary"], "surface", c.SURFACE),
    ("yellow highlight", T["secondary"], "surface", c.SURFACE),
    ("progress, mastered", T["mastered"], "surface", c.SURFACE),
    ("table's sort arrow", GREY["v_800"], "surface", c.SURFACE),
    ("switch knob, off", c.SWITCH["thumb"], "surface", c.SURFACE),
    ("switch knob, off", c.SWITCH["thumb"], "its track", c.SWITCH["track"]),
    ("switch knob, on", c.SWITCH["thumb_on"], "surface", c.SURFACE),
    ("switch knob, on", c.SWITCH["thumb_on"], "its track", c.SWITCH["track_on"]),
    ("Android bottom bar's icons", T["text"], "the bar", c.APP_BAR),
    ("white icon on a primary button, as changed", T["textInverted"], "primary button", T["primary"]),
]


@pytest.mark.parametrize("what,fg,on,bg", TEXT_PAIRS)
def test_text_contrast(what, fg, on, bg):
    assert ratio(fg, bg) >= 4.5, "%s %s on %s %s is %.2f:1" % (what, fg, on, bg, ratio(fg, bg))


@pytest.mark.parametrize("what,fg,on,bg", EDGE_PAIRS)
def test_edge_contrast(what, fg, on, bg):
    assert ratio(fg, bg) >= 3.0, "%s %s on %s %s is %.2f:1" % (what, fg, on, bg, ratio(fg, bg))


def test_every_token_is_kolibris():
    """The dark theme sets exactly Kolibri 0.19's tokens, so none is left light by mistake."""
    kolibri_tokens = {"primary", "primaryDark", "secondary", "secondaryDark", "appBar", "appBarDark", "link",
                      "loading", "focusOutline", "text", "textDisabled", "annotation", "textInverted", "surface",
                      "fineLine", "error", "incorrect", "success", "correct", "progress", "mastered", "warning",
                      "incomplete", "coachContent", "superAdmin", "practice", "watch", "listen", "read", "explore",
                      "create", "reflect", "topic"}
    assert set(T) == kolibri_tokens
