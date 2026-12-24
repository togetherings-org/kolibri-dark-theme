"""Kolibri's side of the plugin: the hooks that put the theme on every page.

How a page gets its theme, in order:

1. In the page's <head> (ThemeHead): a small stylesheet, and a script from this plugin's server (views.theme_script)
   that knows who is signed in and what they chose. It works out Light or Dark (Auto asks the device) and marks
   <html data-kolibri-theme="dark">, so even Kolibri's loading screen is dark from the first frame.
2. Right after Kolibri's own core script (ThemeApply, static/kolibri_dark_theme.apply/apply.js): for Dark, it changes
   Kolibri's colours (theme tokens, palette and brand colours, and the app bar's) before any screen is drawn.
   Kolibri 0.19 reads its colours once, when a page loads, so changing the theme reloads the page.
   The tidy channel cards on Library and Home (cards.py) are part of that small stylesheet, and the same script turns
   them on, in Light and Dark.
3. "Theme" in the account part of Kolibri's side menu (ThemeNavItem) opens the page to choose (ThemePage).

These scripts are hand-written, with the build-info files Kolibri looks for in build/, so there's no build step.
If a future Kolibri changes how any of this works, the scripts do nothing and Kolibri stays light.
"""
from django.urls import NoReverseMatch, reverse
from django.utils.safestring import mark_safe
from kolibri.core.hooks import FrontEndBaseHeadHook, FrontEndBaseSyncHook, NavigationHook
from kolibri.core.webpack.hooks import WebpackBundleHook
from kolibri.plugins import KolibriPluginBase
from kolibri.plugins.hooks import register_hook

from . import cards, colours


class KolibriDarkTheme(KolibriPluginBase):
    """A dark theme for Kolibri, with Light, Dark and Auto kept with each Kolibri account."""

    # The page to choose, under Kolibri's language prefix: /kolibri/en/kolibri_dark_theme/
    translated_view_urls = "urls"
    # The head script and the API, without a language: /kolibri/kolibri_dark_theme/api/...
    untranslated_view_urls = "api_urls"


def _url(name):
    try:
        return reverse("kolibri:kolibri_dark_theme:" + name)
    except NoReverseMatch:
        return None


@register_hook
class ThemeHead(FrontEndBaseHeadHook):
    @property
    def head_html(self):
        script = _url("theme_script")
        if not script:
            return ""
        return mark_safe(
            "<style>%s</style>\n<script src=\"%s\"></script>" % (colours.head_css() + cards.css(), script)
        )


@register_hook
class ThemeApplyBundle(WebpackBundleHook):
    bundle_id = "apply"


@register_hook
class ThemeApply(FrontEndBaseSyncHook):
    bundle_class = ThemeApplyBundle


@register_hook
class ThemeNavItem(NavigationHook):
    bundle_id = "side_nav"

    @property
    def plugin_data(self):
        return {"url": _url("page")}


@register_hook
class ThemePage(WebpackBundleHook):
    bundle_id = "page"
