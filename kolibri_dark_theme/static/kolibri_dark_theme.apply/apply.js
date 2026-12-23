/* The dark theme, applied right after Kolibri's own core script and before any screen is drawn.
 *
 * The head script (views.theme_script) has already worked out Light or Dark and put it in window.kolibriDarkTheme,
 * with the dark colours (colours.py). Kolibri 0.19 keeps its colours in three objects shared by every screen: Vue's
 * $themeTokens, $themePalette and $themeBrand. Kolibri reads them while it draws, so changing them in place now, before
 * Kolibri starts any screen, turns every screen that uses them dark. The app bar's colours are in Kolibri's theme
 * config (kolibri/styles/themeConfig). Hand-written, so the plugin needs no build step; if something isn't where it's
 * expected (another Kolibri version), it changes nothing and Kolibri stays light. */
(function () {
  "use strict";
  var data = window.kolibriDarkTheme;
  if (!data || data.theme !== "dark" || !data.dark) return;

  function mod(name) {
    var core = window.kolibriCoreAppGlobal;
    var m = core && core[name];
    return m && m.__esModule && "default" in m ? m["default"] : m;
  }

  // Copy the dark values into Kolibri's own objects, keeping the objects themselves (screens hold on to them).
  function paint(target, values) {
    if (!target || !values) return;
    Object.keys(values).forEach(function (k) {
      var v = values[k];
      if (v && typeof v === "object" && target[k] && typeof target[k] === "object") paint(target[k], v);
      else if (k in target) target[k] = v;
    });
  }

  try {
    var Vue = mod("vue");
    var proto = Vue && Vue.prototype;
    if (!proto || !proto.$themeTokens || !proto.$themePalette || !proto.$themeBrand) {
      if (window.console) console.warn("Kolibri Dark Theme: this Kolibri's colours aren't where they were expected");
      return;
    }
    var dark = data.dark;
    paint(proto.$themeTokens, dark.tokens);
    paint(proto.$themePalette, dark.palette);
    paint(proto.$themeBrand, dark.brand);
    var themeConfig = mod("kolibri/styles/themeConfig");
    if (themeConfig && themeConfig.appBar) paint(themeConfig.appBar, dark.appBar);
    document.documentElement.classList.add("kolibri-dark");
  } catch (e) {
    if (window.console) console.warn("Kolibri Dark Theme: couldn't apply the dark theme", e);
  }
})();
