"""The dark theme's colours, in one place: the head script hands them to apply.js, and tests/test_contrast.py
measures them.

They follow Kolibri's own light theme (its blue for actions, its yellow for highlights), with their own dark
values rather than an inversion, and meet Edugame Kit's contrast rules (docs/ACCESSIBILITY.md there): text at
least 4.5:1 against what's behind it, and the edges of things to press, and highlights, at least 3:1.

Each name is one of Kolibri 0.19's own (kolibri-design-system's theme tokens, palette and brand colours), so the
dark theme changes exactly what Kolibri's light theme sets.
"""

PAGE = "#15181C"  # behind everything (Kolibri's light: grey v_100, #F5F5F5)
SURFACE = "#23272E"  # cards, menus, dialogs (light: white)
TEXT = "#ECEFF3"
APP_BAR = "#2B3038"  # light: yellow #FFD533
FIELD = "#2B3038"  # text fields and drop-down lists (light: #F5F5F5)

TOKENS = {
    "primary": "#8EA4F9",
    "primaryDark": "#B4C3FB",
    "secondary": "#FFCB00",
    "secondaryDark": "#FFD533",
    "appBar": APP_BAR,
    "appBarDark": "#111418",
    "link": "#8EA4F9",
    "loading": "#D5DAE1",
    "focusOutline": "#33ACF5",
    "text": TEXT,
    "textDisabled": "#6B7380",
    "annotation": "#AEB6C1",
    "textInverted": "#111418",
    "surface": SURFACE,
    "fineLine": "#3A4049",
    "error": "#FF7A66",
    "incorrect": "#FF7A66",
    "success": "#3CCF7A",
    "correct": "#3CCF7A",
    "progress": "#4FB3F7",
    "mastered": "#FFCB00",
    "warning": "#FFCB00",
    "incomplete": "#FFCB00",
    "coachContent": "#5DB8FF",
    "superAdmin": "#FFCB00",
    "practice": "#8EA4F9",
    "watch": "#4FB3F7",
    "listen": "#FF8C99",
    "read": "#FF6A50",
    "explore": "#FF9133",
    "create": "#3CCF7A",
    "reflect": "#FFCB00",
    "topic": "#D5DAE1",
}

# Colours that Kolibri's screens use directly. Greys go from the page (v_50, v_100) through lines and hovers to
# text (v_700 and up); the light tints of blue and yellow (v_50 to v_200), used as backgrounds, become dark tints.
PALETTE = {
    "black": TEXT,
    "white": SURFACE,
    "grey": {
        "v_50": "#1B1E23",
        "v_100": PAGE,
        "v_200": "#30353D",
        "v_300": "#4A515B",
        "v_400": "#7C8591",
        "v_700": "#AEB6C1",
        "v_800": "#D5DAE1",
        "v_900": "#F2F4F7",
    },
}

BRAND = {
    "primary": {
        "v_50": "#1A2033",
        "v_100": "#24305A",
        "v_200": "#33458A",
        "v_300": "#8EA4F9",
        "v_400": "#A3B5FA",
        "v_500": "#8EA4F9",
        "v_600": "#B4C3FB",
    },
    "secondary": {
        "v_50": "#2A2614",
        "v_100": "#3A3418",
        "v_200": "#5C501D",
        "v_300": "#FFE066",
        "v_400": "#FFD533",
        "v_500": "#FFCB00",
        # Kolibri uses this shade only behind app bar tabs under the pointer: on the dark app bar, a lighter grey.
        "v_600": "#3A4049",
    },
}

# Kolibri's theme config (kolibri/styles/themeConfig): the app bar's colours.
APP_BAR_CONFIG = {"background": APP_BAR, "textColor": TEXT}

# The yellow line under the open tab, and around Kolibri's points: Kolibri's own yellow.
HIGHLIGHT = "#FFCB00"

DARK = {
    "tokens": TOKENS,
    "palette": PALETTE,
    "brand": BRAND,
    "appBar": APP_BAR_CONFIG,
    "highlight": HIGHLIGHT,
    "page": PAGE,
}


def head_css():
    """Before Kolibri draws anything: a dark page and loading screen, and the parts of Kolibri's own stylesheet
    that it writes once with its light colours (the page and text colour, and text selection)."""
    # color-scheme: the browser's own parts (scroll bars, form controls) in the theme's colours. Chromium doesn't pass
    # it on to framed games, which still follow the device (tests/screenshots.py checks what a game sees).
    return (
        "html[data-kolibri-theme=light]{color-scheme:light}"
        "html[data-kolibri-theme=dark]{color-scheme:dark;background:%(page)s}"
        "html[data-kolibri-theme=dark] body{background-color:%(page)s!important;color:%(text)s!important}"
        "html[data-kolibri-theme=dark] ::selection{background:%(selection)s}"
        # Kolibri's yellow, under the open tab in the app bar
        "html[data-kolibri-theme=dark] .list-item-navigation .router-link-active{border-bottom-color:%(highlight)s}"
        # Parts of Kolibri's stylesheet with fixed light colours that people type in or choose from: text fields,
        # drop-down lists, menus and pop-ups (the rest are listed in the README)
        "html[data-kolibri-theme=dark] .ui-textbox-label,html[data-kolibri-theme=dark] .ui-select{background:%(field)s}"
        "html[data-kolibri-theme=dark] .ui-menu,html[data-kolibri-theme=dark] .ui-popover-theme,"
        "html[data-kolibri-theme=dark] .k-toolbar--type-default{background-color:%(surface)s;border-color:%(line)s}"
        "html[data-kolibri-theme=dark] .ui-menu-option:not(.is-divider):hover:not(.is-disabled),"
        "html[data-kolibri-theme=dark] .ui-menu-option:not(.is-divider):focus:not(.is-disabled){background-color:%(hover)s}"
    ) % {"page": PAGE, "text": TEXT, "selection": BRAND["secondary"]["v_200"], "highlight": HIGHLIGHT,
         "field": FIELD, "surface": SURFACE, "line": TOKENS["fineLine"], "hover": PALETTE["grey"]["v_200"]}
