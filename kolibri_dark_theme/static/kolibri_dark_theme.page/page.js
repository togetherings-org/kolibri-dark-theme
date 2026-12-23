/* The page to choose the theme: Light, Dark or Auto, inside Kolibri's own app bar and side menu, drawn with
 * Kolibri's own radio buttons. Choosing saves it (with the Kolibri account, or in this browser for a guest) and
 * reloads the page, because Kolibri 0.19 reads its colours when a page loads. Hand-written like the other scripts:
 * it registers as a Kolibri module and mounts once Kolibri is ready. */
(function () {
  "use strict";
  var NAME = "kolibri_dark_theme.page";

  var OPTIONS = [
    { value: "auto", label: "Auto", description: "Light or dark, following this device's setting." },
    { value: "light", label: "Light", description: "Kolibri's usual colours." },
    { value: "dark", label: "Dark", description: "Light text on dark backgrounds, with Kolibri's yellow highlights." }
  ];

  function mod(name) {
    var core = window.kolibriCoreAppGlobal;
    var m = core && core[name];
    return m && m.__esModule && "default" in m ? m["default"] : m;
  }

  function csrf() {
    var m = /(?:^|;\s*)(?:kolibri_)?csrftoken=([^;]+)/.exec(document.cookie);
    return m ? decodeURIComponent(m[1]) : "";
  }

  function save(choice) {
    var data = window.kolibriDarkTheme || {};
    if (!data.signedIn) {
      try { window.localStorage.setItem("kolibri-theme", choice); } catch (e) { /* private mode: nothing kept */ }
      return Promise.resolve();
    }
    return fetch(data.api, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
      body: JSON.stringify({ choice: choice })
    }).then(function (r) {
      if (!r.ok) return r.json().then(function (b) { throw new Error(b.error || "Couldn't save the theme."); });
    });
  }

  function ready() {
    var Vue = mod("vue"), store = mod("kolibri/store"), router = mod("kolibri/router");
    var heartbeat = mod("kolibri/heartbeat"), AppBarPage = mod("kolibri/components/pages/AppBarPage");
    if (!Vue || !AppBarPage) return;
    if (router && !router._vueRouter && router.initRouter) router.initRouter();
    var polling = heartbeat && heartbeat.startPolling ? heartbeat.startPolling() : Promise.resolve();
    Promise.resolve(polling).then(function () {
      var data = window.kolibriDarkTheme || {};
      new Vue({
        el: "rootvue",
        store: store,
        router: router && router.initRoutes ? router.initRoutes([]) : undefined,
        data: { choice: data.choice || "auto", saving: false, problem: "" },
        methods: {
          pick: function (value) {
            if (this.saving || value === this.choice) return;
            var vm = this;
            vm.choice = value;
            vm.saving = true;
            vm.problem = "";
            save(value).then(function () { window.location.reload(); })["catch"](function (e) {
              vm.saving = false;
              vm.problem = e.message;
            });
          }
        },
        render: function (h) {
          var vm = this;
          var t = vm.$themeTokens;
          var radios = OPTIONS.map(function (o) {
            return h("KRadioButton", {
              key: o.value,
              props: { label: o.label, description: o.description, buttonValue: o.value, currentValue: vm.choice, disabled: vm.saving },
              on: { change: function () { vm.pick(o.value); } }
            });
          });
          var note = data.signedIn
            ? "Your choice is kept with your Kolibri account on this device."
            : "Your choice is kept in this browser. Sign in to keep it with your Kolibri account.";
          return h(AppBarPage, { props: { title: "Theme" } }, [
            h("div", { style: { background: t.surface, color: t.text, padding: "24px", borderRadius: "8px", maxWidth: "640px",
              boxShadow: "0 1px 2px rgba(0,0,0,.14), 0 2px 1px -1px rgba(0,0,0,.12), 0 1px 3px rgba(0,0,0,.2)" } }, [
              h("h1", { style: { fontSize: "24px", margin: "0 0 16px" } }, "Theme"),
              h("div", { attrs: { role: "radiogroup", "aria-label": "Theme" } }, radios),
              h("p", { style: { color: t.annotation, marginTop: "16px", marginBottom: "0" } }, note),
              vm.problem ? h("p", { attrs: { role: "alert" }, style: { color: t.error } }, vm.problem) : null
            ])
          ]);
        }
      });
    });
  }

  var core = window.kolibriCoreAppGlobal;
  if (core && typeof core.registerKolibriModuleSync === "function") core.registerKolibriModuleSync({ name: NAME, ready: ready });
})();
