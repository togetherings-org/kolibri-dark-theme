/* "Theme" in the account part of Kolibri's side menu, beside Profile and Change language. Hand-written, so the
 * plugin needs no build step; if Kolibri's menu works differently (another version), it does nothing. */
(function () {
  "use strict";
  var BUNDLE = "kolibri_dark_theme.side_nav";
  function mod(core, name) {
    var m = core[name];
    return m && m.__esModule && "default" in m ? m["default"] : m;
  }
  try {
    var template = document.querySelector('template[data-plugin="' + BUNDLE + '"]');
    var data = template ? JSON.parse(template.innerHTML.trim() || "{}") : {};
    var core = window.kolibriCoreAppGlobal;
    var nav = core && core["kolibri/composables/useNav"];
    if (!data.url || !nav || typeof nav.registerNavItem !== "function") return;
    var constants = mod(core, "kolibri/constants") || {};
    var sections = constants.NavComponentSections || {};
    nav.registerNavItem({
      url: data.url,
      label: "Theme",
      icon: "moonStandard",          // one of Kolibri's own icons, in one colour like the rest of the menu
      section: sections.ACCOUNT || "account"
    });
  } catch (e) {
    if (window.console) console.warn("Kolibri Dark Theme: couldn't add the menu link", e);
  }
})();
