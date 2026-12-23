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

  function isWhite(c) {
    return typeof c === "string" && /^(white|#fff|#ffffff)$/i.test(c.trim());
  }

  function isLight(hex) {
    var m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(hex);
    if (!m) return false;
    var rgb = [m[1], m[2], m[3]].map(function (h) { return parseInt(h, 16) / 255; });
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2] > 0.3;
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
    // Kolibri's primary buttons have fixed white text on the primary colour. The dark theme's primary colour is a
    // light blue (so it can also be the colour of links on dark backgrounds), so their text becomes near-black.
    var computedClass = proto.$computedClass;
    if (typeof computedClass === "function") {
      proto.$computedClass = function (style) {
        if (style && isWhite(style.color) && style.backgroundColor && isLight(style.backgroundColor)) {
          style = Object.assign({}, style, { color: dark.tokens.textInverted, svg: { fill: dark.tokens.textInverted } });
        }
        return computedClass.call(this, style);
      };
    }
    // The same for white icons that Kolibri puts on primary buttons (a quiz's Next and Back): once an icon is drawn,
    // if what's behind it is light, it takes the button text's colour.
    if (typeof Vue.mixin === "function") {
      Vue.mixin({
        mounted: function () {
          if (this.$options.name !== "KIcon" || !isWhite(this.color) || !this.$el || !this.$el.style) return;
          var el = this.$el, node = el.parentElement;
          for (var i = 0; node && i < 6; i++, node = node.parentElement) {
            var bg = window.getComputedStyle(node).backgroundColor;
            var m = /rgba?\((\d+), (\d+), (\d+)(?:, ([\d.]+))?\)/.exec(bg || "");
            if (!m || m[4] === "0") continue;
            if (isLight("#" + [m[1], m[2], m[3]].map(function (n) { return ("0" + (+n).toString(16)).slice(-2); }).join(""))) {
              el.style.fill = dark.tokens.textInverted;
            }
            return;
          }
        }
      });
    }
    var themeConfig = mod("kolibri/styles/themeConfig");
    if (themeConfig && themeConfig.appBar) paint(themeConfig.appBar, dark.appBar);
    document.documentElement.classList.add("kolibri-dark");
  } catch (e) {
    if (window.console) console.warn("Kolibri Dark Theme: couldn't apply the dark theme", e);
  }
})();
