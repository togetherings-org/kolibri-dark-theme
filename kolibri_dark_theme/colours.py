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


# The top bar of pages that open over others, with a close or back button: channels, folders, Coach's passwords.
# Kolibri draws it in its black with white text, but its black is the dark theme's light text colour (PALETTE), so the
# bar gets the app bar's colours instead.
TOP_BAR = {"background": APP_BAR, "text": TEXT, "hover": PALETTE["grey"]["v_300"]}

# Raised parts over cards: tooltips and Kolibri's onboarding tours.
RAISED = "#2B3038"

# Kolibri's switches (KSwitch): off, on and turned off.
SWITCH = {
    "track": "#4A515B",
    "thumb": "#AEB6C1",
    "track_on": BRAND["primary"]["v_200"],
    "thumb_on": TOKENS["primary"],
    "thumb_disabled": "#3A4049",
}

# Kolibri's alerts (UiAlert): the icon and link colours on each kind's tint, and the tint itself, laid over the card
# (Kolibri's light: the tints are 12% of these colours, over white).
ALERT = {
    "info": {"colour": TOKENS["primary"], "tint": (37, 71, 243)},
    "success": {"colour": TOKENS["success"], "tint": (76, 175, 80)},
    "warning": {"colour": TOKENS["warning"], "tint": (255, 152, 0)},
    "error": {"colour": TOKENS["error"], "tint": (244, 67, 54)},
}
# The Device page's warning, which Kolibri draws in a solid pale yellow.
WARNING_SOLID = BRAND["secondary"]["v_100"]


def _rules():
    """(selectors, declarations) for the parts of Kolibri's stylesheets with fixed light colours, Kolibri 0.19.5.
    Each comment says where the part is. Selectors with [data-v-...] are Kolibri's own, for parts whose class name
    alone is too common."""
    t, g = TOKENS, PALETTE["grey"]
    rules = [
        # The yellow line under the open tab in the app bar
        (".list-item-navigation .router-link-active", "border-bottom-color:%s" % HIGHLIGHT),
        # Text fields and drop-down lists: the field, its label under the pointer, help text, and when it's wrong
        (".ui-textbox-label,.ui-select,[data-v-277c06ea] .ui-select-label", "background:%s" % FIELD),
        (".ui-textbox:hover:not(.is-disabled):not(.is-active) .ui-textbox-label-text,"
         ".ui-select:hover:not(.is-disabled):not(.is-active) .ui-select-label-text", "color:%s!important" % TEXT),
        (".ui-textbox-feedback,.ui-select-feedback,.ui-select-no-results", "color:%s" % t["annotation"]),
        ("[data-v-277c06ea] .ui-select-feedback", "background:%s!important" % SURFACE),
        (".ui-textbox.is-invalid:not(.is-disabled) .ui-textbox-counter,"
         ".ui-textbox.is-invalid:not(.is-disabled) .ui-textbox-feedback-text,"
         ".ui-select.is-invalid:not(.is-disabled) .ui-select-label-text", "color:%s" % t["error"]),
        (".ui-select-option.is-disabled", "color:%s" % g["v_400"]),
        # What's typed or chosen in them, and their placeholders, which Kolibri writes in translucent black
        (".ui-textbox-input,.ui-textbox-textarea,.ui-select-display,.ui-select-options", "color:%s" % TEXT),
        (".ui-textbox-input::placeholder,.ui-textbox-textarea::placeholder,.ui-select-display-value.is-placeholder,"
         ".ui-select-option-checkbox", "color:%s" % t["annotation"]),
        (".ui-textbox.is-disabled .ui-textbox-label,.ui-textbox.is-disabled .ui-textbox-textarea,"
         ".ui-select.is-disabled .ui-select-display,.ui-select.is-disabled .ui-select-display-value.is-placeholder,"
         ".ui-select.is-disabled .ui-select-dropdown-button", "color:%s" % t["textDisabled"]),
        (".ui-select:hover:not(.is-disabled):not(.is-active) .ui-select-dropdown-button", "color:%s!important" % TEXT),
        (".ui-select-disabled", "border-bottom-color:%s" % g["v_400"]),
        (".ui-select-option.is-highlighted:not(.is-disabled),.ui-select-option:hover:not(.is-disabled),"
         ".ui-autocomplete-suggestion.is-highlighted", "background-color:%s" % g["v_200"]),
        (".fieldset-label[data-v-1200d4f0]", "color:%s" % t["annotation"]),
        # The user-type badges in user lists (Super admin, Facility coach)
        (".role-badge", "background-color:%s!important;color:%s!important" % (t["annotation"], t["textInverted"])),
        # Menus and pop-ups
        (".ui-menu,.ui-popover-theme,.k-toolbar--type-default", "background-color:%s;border-color:%s" % (SURFACE, t["fineLine"])),
        (".ui-menu-option:not(.is-divider):hover:not(.is-disabled),"
         ".ui-menu-option:not(.is-divider):focus:not(.is-disabled)", "background-color:%s" % g["v_200"]),
        (".ui-menu-option:not(.is-divider).is-disabled,"
         ".ui-menu-option:not(.is-divider).is-disabled .ui-menu-option-secondary-text", "color:%s" % g["v_400"]),
        (".ui-menu-option-icon", "color:%s" % t["annotation"]),
        (".ui-menu-option:not(.is-divider)", "color:%s" % TEXT),
        (".ui-menu-option-secondary-text", "color:%s" % t["annotation"]),
        # The top bar of pages that open over others (ImmersiveToolbar): the only clear toolbar with white text. Its
        # colours are inline, so these need !important.
        (".k-toolbar--type-clear.k-toolbar--text-color-white",
         "background-color:%s!important;color:%s" % (TOP_BAR["background"], TOP_BAR["text"])),
        (".k-toolbar--type-clear.k-toolbar--text-color-white .k-toolbar-nav-icon .link",
         "background-color:%s!important" % TOP_BAR["background"]),
        (".k-toolbar--type-clear.k-toolbar--text-color-white .k-toolbar-nav-icon .link:hover",
         "background-color:%s!important" % TOP_BAR["hover"]),
        (".k-toolbar--type-clear.k-toolbar--text-color-white .k-toolbar-nav-icon svg", "fill:%s!important" % TOP_BAR["text"]),
        # The area around a PDF's pages, which Kolibri draws in its text colour (inline, so it needs !important)
        (".pdf-viewer", "background-color:%s!important" % PAGE),
        # Toolbars and close buttons
        (".k-toolbar:not(.is-raised).k-toolbar--type-default", "border-bottom-color:%s" % t["fineLine"]),
        (".k-toolbar--text-color-black", "color:%s" % TEXT),
        (".k-toolbar--text-color-black .k-toolbar__body", "border-left-color:%s" % t["fineLine"]),
        (".ui-close-button--color-black", "color:%s" % t["annotation"]),
        (".ui-close-button--color-black:hover:not(.is-disabled) .ui-close-button__icon", "color:%s" % TEXT),
        (".ui-close-button:hover:not(.is-disabled)", "background-color:rgba(255,255,255,.1)"),
        (".ui-close-button__focus-ring", "background-color:rgba(255,255,255,.16)"),
        # Round icon buttons
        (".ui-icon-button--color-black,.ui-icon-button--type-secondary.ui-icon-button--color-default",
         "color:%s" % t["annotation"]),
        (".ui-icon-button--type-primary.ui-icon-button--color-default", "background-color:%s;color:%s" % (g["v_200"], TEXT)),
        (".ui-icon-button--color-black.has-dropdown-open,.ui-icon-button--color-black:hover:not(.is-disabled),"
         ".ui-icon-button--type-secondary.ui-icon-button--color-default.has-dropdown-open,"
         ".ui-icon-button--type-secondary.ui-icon-button--color-default:hover:not(.is-disabled)",
         "background-color:rgba(255,255,255,.1)"),
        (".ui-icon-button--type-secondary.ui-icon-button--color-default.has-dropdown-open,"
         ".ui-icon-button--type-secondary.ui-icon-button--color-default:hover:not(.is-disabled)", "color:%s" % TEXT),
        (".ui-icon-button--color-black .ui-icon-button-focus-ring,"
         ".ui-icon-button--type-secondary.ui-icon-button--color-default .ui-icon-button-focus-ring",
         "background-color:rgba(255,255,255,.16)"),
        (".ui-icon-button--type-primary.ui-icon-button--color-default.has-dropdown-open,"
         ".ui-icon-button--type-primary.ui-icon-button--color-default.has-focus-ring:focus,"
         "body[modality=keyboard] .ui-icon-button--type-primary.ui-icon-button--color-default:focus",
         "background-color:%s" % t["fineLine"]),
        (".ui-icon-button--type-primary.ui-icon-button--color-default .ui-icon-button-focus-ring",
         "background-color:%s" % g["v_300"]),
        # Date picker (Coach's and Facility's date ranges)
        (".calendar[data-v-0e8b7c2e]", "background:%s;color:%s" % (SURFACE, TEXT)),
        # Tooltips, and the onboarding tours' bubbles
        (".popper", "background-color:%s;border-color:%s;color:%s" % (RAISED, t["fineLine"], TEXT)),
        ('.popper[x-placement^=top] .popper-arrow', "border-top-color:%s" % RAISED),
        ('.popper[x-placement^=bottom] .popper-arrow', "border-bottom-color:%s" % RAISED),
        ('.popper[x-placement^=right] .popper-arrow', "border-right-color:%s" % RAISED),
        ('.popper[x-placement^=left] .popper-arrow', "border-left-color:%s" % RAISED),
        (".tippy-tooltip.onboarding-theme,.tippy-tooltip.onboarding-theme .tippy-backdrop",
         "background-color:%s;color:%s" % (RAISED, TEXT)),
        (".tippy-tooltip.onboarding-theme", "border:1px solid %s" % t["fineLine"]),
        # Alerts: Kolibri's notices (.alert), and UiAlert's text, icons and links
        (".alert[data-v-7e4b18c9]", "background:%s" % SURFACE),
        (".ui-alert__body", "color:%s" % TEXT),
        ("[data-v-1200d4f0] .ui-alert--type-warning .ui-alert__body", "background-color:%s!important" % WARNING_SOLID),
        # Switches
        (".k-switch-track", "background-color:%s" % SWITCH["track"]),
        (".k-switch-thumb", "background-color:%s" % SWITCH["thumb"]),
        (".k-switch--color-primary.is-checked:not(.is-disabled) .k-switch-track", "background-color:%s" % SWITCH["track_on"]),
        (".k-switch--color-primary.is-checked:not(.is-disabled) .k-switch-thumb", "background-color:%s" % SWITCH["thumb_on"]),
        (".k-switch.is-disabled .k-switch-thumb", "background-color:%s" % SWITCH["thumb_disabled"]),
        (".k-switch.is-disabled .k-switch-track", "background-color:rgba(255,255,255,.08)"),
        (".k-switch.is-disabled .k-switch-input-wrapper,.k-switch.is-disabled .k-switch-label-text",
         "color:%s" % t["textDisabled"]),
        # Table headings' sort arrows: Kolibri's icon draws its arrows in a fixed black
        (".sort-icon svg path", "fill:inherit"),
        # The Android app's bottom bar, and the Device page's Android settings
        (".android-nav-bottom-bar[data-v-b5127c60]", "background-color:%s" % APP_BAR),
        (".android-bar[data-v-1200d4f0]", "border-top-color:%s" % t["fineLine"]),
        (".slider-min-max[data-v-1200d4f0],.description[data-v-b1ff2a8a]", "color:%s" % t["annotation"]),
        # White panels in Learn and Coach: side panels' bottom bars, the quiz maker, and pages that fade out at the end
        (".container[data-v-6a41dcda],.container[data-v-2aed50f2],.container[data-v-3832b1f5],"
         ".bottom-navigation[data-v-34b14eb4]", "background-color:%s" % SURFACE),
        (".bottom-buttons-style[data-v-764eae2a]", "background-color:%s;border-top-color:%s" % (SURFACE, t["fineLine"])),
        (".choose-question[data-v-2cca9626]", "background-color:%s;border-color:%s" % (g["v_50"], t["fineLine"])),
        (".item-border[data-v-05a2e664]", "border-color:%s" % t["fineLine"]),
        (".overlay[data-v-5f9587be]", "background:linear-gradient(rgba(35,39,46,0) 75%%,%s)" % SURFACE),
        # Lists that scroll inside a card: the fade at their top and bottom
        (".scroll-shadow[data-v-67973c16]",
         "background:linear-gradient(%(s)s 30%%,rgba(35,39,46,0)),linear-gradient(rgba(35,39,46,0) 10px,%(s)s 70%%) bottom,"
         "radial-gradient(at top,rgba(0,0,0,.5),transparent 70%%),radial-gradient(at bottom,rgba(0,0,0,.5),transparent 70%%) bottom;"
         "background-attachment:local,local,scroll,scroll;background-repeat:no-repeat;"
         "background-size:100%% 20px,100%% 20px,100%% 10px,100%% 10px" % {"s": SURFACE}),
    ]
    for kind, a in ALERT.items():
        rules.append((".ui-alert--type-%s .ui-alert__icon,.ui-alert--type-%s a" % (kind, kind), "color:%s" % a["colour"]))
    return rules


def _scoped(selectors):
    return ",".join("html[data-kolibri-theme=dark] " + sel.strip() for sel in _split(selectors))


def _split(selectors):
    # Split a selector list at its top-level commas (none of Kolibri's selectors here have commas inside brackets).
    return [sel for sel in selectors.split(",") if sel.strip()]


def head_css():
    """Before Kolibri draws anything: a dark page and loading screen, the parts of Kolibri's own stylesheet that it
    writes once with its light colours (the page and text colour, and text selection), and the parts of Kolibri's
    stylesheets with fixed light colours (_rules)."""
    # color-scheme: the browser's own parts (scroll bars, form controls) in the theme's colours. Chromium doesn't pass
    # it on to framed games, which still follow the device (tests/screenshots.py checks what a game sees).
    css = (
        "html[data-kolibri-theme=light]{color-scheme:light}"
        "html[data-kolibri-theme=dark]{color-scheme:dark;background:%(page)s}"
        "html[data-kolibri-theme=dark] body{background-color:%(page)s!important;color:%(text)s!important}"
        "html[data-kolibri-theme=dark] ::selection{background:%(selection)s}"
    ) % {"page": PAGE, "text": TEXT, "selection": BRAND["secondary"]["v_200"]}
    return css + "".join("%s{%s}" % (_scoped(sel), decl) for sel, decl in _rules())
