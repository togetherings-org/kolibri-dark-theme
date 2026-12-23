"""
Screenshots of Kolibri's main screens with this plugin, in a running Kolibri (the Screenshots workflow).

    python -m tests.screenshots http://127.0.0.1:8080/ OUT_DIR MODE

MODE "plugin": each account (learner, coach, admin) chooses Dark through the plugin's API, and every screen is
photographed at a computer's and a phone's width; then Light, for comparing with Kolibri without the plugin; then
Auto with the browser set to dark; then the sign-in page as a guest, and Kolibri's loading screen.
MODE "plain": the same Light screens, with the plugin turned off, to compare with.

Accounts: admin / admin123, coach / coach123, learner / learner123.
"""
import os
import re
import sys

from playwright.sync_api import sync_playwright

SIZES = {"computer": {"width": 1280, "height": 900}, "phone": {"width": 390, "height": 844}}
USERS = {"learner": "learner123", "coach": "coach123", "admin": "admin123"}
SCREENS = {
    "learner": [("learn-home", "en/learn/#/home"), ("learn-library", "en/learn/#/library"),
                ("games", "en/edugame_hub/#/games"), ("profile", "en/profile/"), ("theme", "en/kolibri_dark_theme/")],
    "coach": [("coach", "en/coach/"), ("games", "en/edugame_hub/#/games")],
    "admin": [("facility", "en/facility/"), ("device", "en/device/"), ("games-setup", "en/edugame_hub/#/setup")],
}
LIGHT = {"learner": ["learn-home", "learn-library"], "coach": ["coach"], "admin": ["facility", "device"]}


def csrf(page):
    return [c["value"] for c in page.context.cookies() if c["name"].endswith("csrftoken")][0]


def sign_in(page, base, username, password):
    page.goto(base + "en/auth/")
    facility = page.request.get(base + "api/public/v1/facility/").json()[0]["id"]
    page.request.get(base + "api/auth/session/current/")
    r = page.request.post(base + "api/auth/session/", data={"username": username, "password": password, "facility": facility},
                          headers={"X-CSRFToken": csrf(page), "Referer": base + "en/auth/"})
    if not r.ok:
        raise SystemExit("couldn't sign in as %s: %s" % (username, r.status))


def choose(page, base, choice):
    r = page.request.post(base + "kolibri_dark_theme/api/theme", data={"choice": choice},
                          headers={"X-CSRFToken": csrf(page), "Referer": base})
    if not r.ok:
        raise SystemExit("couldn't choose %s: %s %s" % (choice, r.status, r.text()[:200]))


def shoot(page, base, path, out, name, errors):
    page.goto("about:blank")                                # so the page loads afresh, even at the same address
    page.goto(base + path)
    page.wait_for_timeout(4500)
    for _ in range(2):                                      # Kolibri's first-visit welcome dialogs
        cont = page.get_by_role("button", name=re.compile("^(continue|close|ok)$", re.I)).locator("visible=true")
        if cont.count():
            cont.first.click()
            page.wait_for_timeout(800)
    theme = page.evaluate("() => document.documentElement.getAttribute('data-kolibri-theme')")
    page.mouse.move(1, 1)                                   # no card left raised under the pointer
    page.wait_for_timeout(600)
    page.screenshot(path=os.path.join(out, name + ".png"), full_page=True)
    print("%s.png  theme: %s" % (name, theme), flush=True)
    return theme


LIGHT_SCAN = """() => {
  // Large, nearly white or pale grey backgrounds left on a dark screen. Coloured ones (Kolibri's blue and yellow
  // buttons and highlights) are meant, and so are pictures and framed content, and the parts Kolibri draws in
  // reverse on purpose: tooltips and snackbars in the text colour, badges in the annotation colour.
  const meant = ['rgb(236, 239, 243)', 'rgb(174, 182, 193)'];
  const out = {};
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect();
    if (r.width < 8 || r.height < 8 || r.width * r.height < 600) continue;
    if (el.closest('iframe, img, video, canvas, svg')) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
    const m = /rgba?\\((\\d+), (\\d+), (\\d+)(?:, ([\\d.]+))?\\)/.exec(cs.backgroundColor);
    if (!m || (m[4] !== undefined && +m[4] < 0.5) || meant.includes(cs.backgroundColor)) continue;
    const [R, G, B] = [+m[1], +m[2], +m[3]];
    if ((0.2126 * R + 0.7152 * G + 0.0722 * B) / 255 < 0.6 || Math.max(R, G, B) - Math.min(R, G, B) > 40) continue;
    const cls = typeof el.className === 'string' ? el.className.trim().split(/\\s+/).filter(Boolean).slice(0, 2) : [];
    const key = el.tagName.toLowerCase() + cls.map(c => '.' + c).join('') + ' ' + cs.backgroundColor;
    out[key] = (out[key] || 0) + 1;
  }
  return out;
}"""


def light_parts(page, name, leftovers):
    """Report what's still light on a dark screen."""
    try:
        found = page.evaluate(LIGHT_SCAN)
    except Exception as e:
        found = {"(couldn't check: %s)" % str(e).splitlines()[0]: 1}
    for key, n in sorted(found.items()):
        leftovers.append("%s: %s (%d)" % (name, key, n))
        print("  still light: %s (%d)" % (key, n), flush=True)


def frame_check(page, base, label):
    """What a game on its Auto setting sees, in its sandboxed frame on Edugame Hub's games page: dark or light."""
    page.goto("about:blank")
    page.goto(base + "en/edugame_hub/#/play/g-org.togetherings.tally")
    try:
        page.locator("iframe.game-frame").wait_for(timeout=30000)
        page.wait_for_timeout(2000)
        frame = [f for f in page.frames if "/play/" in f.url or "tally" in f.url][-1]
        seen = frame.evaluate("() => matchMedia('(prefers-color-scheme: dark)').matches")
    except Exception as e:
        print("game in a frame, %s: couldn't check (%s)" % (label, str(e).splitlines()[0]), flush=True)
        return None
    print("game in a frame, %s: sees %s" % (label, "dark" if seen else "light"), flush=True)
    return seen


def click_first(page, name_pattern):
    button = page.get_by_role("button", name=re.compile(name_pattern, re.I)).locator("visible=true")
    if not button.count():
        return False
    button.first.click()
    page.wait_for_timeout(1500)
    return True


def hover_for_tooltip(page):
    """Hover over Kolibri's info icons, then its icon buttons, until a tooltip shows."""
    for selector in [".info-icon", ".ui-icon-button", "button[aria-label]"]:
        items = page.locator(selector).locator("visible=true")
        print("  hovering %d of %s" % (min(items.count(), 8), selector), flush=True)
        for i in range(min(items.count(), 8)):
            try:
                items.nth(i).scroll_into_view_if_needed(timeout=3000)
                box = items.nth(i).bounding_box()
                page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=4)
                page.wait_for_timeout(1000)
            except Exception:
                continue
            if page.locator(".k-tooltip, .popper").locator("visible=true").count():
                return True
    return False


def class_id(page, base):
    r = page.request.get(base + "api/auth/classroom/")
    return r.json()[0]["id"] if r.ok and r.json() else ""


def extra_screens(page, base, who, size_name, out, leftovers, errors):
    """Parts that only show after a click or under the pointer, and pages with switches and tables."""
    shots = []
    if who == "admin":
        shoot(page, base, "en/facility/#/users", out, "dark-facility-users-admin-%s" % size_name, errors)
        light_parts(page, "facility-users", leftovers)
        shoot(page, base, "en/facility/#/data", out, "dark-facility-data-admin-%s" % size_name, errors)
        if click_first(page, "^generate log$"):
            page.screenshot(path=os.path.join(out, "dark-date-picker-admin-%s.png" % size_name))
            print("dark-date-picker-admin-%s.png" % size_name, flush=True)
            light_parts(page, "date picker", leftovers)
        else:
            print("  no Generate log button: no date picker shot", flush=True)
        if size_name == "computer":
            shoot(page, base, "en/facility/#/users", out, "dark-tooltip-admin-computer", errors)
            if hover_for_tooltip(page):
                page.screenshot(path=os.path.join(out, "dark-tooltip-admin-computer.png"))
                print("  tooltip shown", flush=True)
                light_parts(page, "tooltip", leftovers)
            else:
                print("  no tooltip found to show", flush=True)
    if who == "coach":
        cid = class_id(page, base)
        shoot(page, base, "en/coach/#/%s/lessons" % cid, out, "dark-coach-lessons-coach-%s" % size_name, errors)
        light_parts(page, "coach lessons", leftovers)
    return shots


def open_menu(page):
    try:
        page.get_by_role("button", name=re.compile("menu|navigation", re.I)).locator("visible=true").first.click(timeout=8000)
    except Exception:
        page.evaluate("""() => [...document.querySelectorAll('button')]
            .find(b => /menu|navigation/i.test(b.getAttribute('aria-label') || '')).click()""")
    page.wait_for_timeout(1200)


def main(base, out, mode):
    os.makedirs(out, exist_ok=True)
    problems = []
    leftovers = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for who, password in USERS.items():
            for size_name, size in SIZES.items():
                ctx = browser.new_context(viewport=size)
                page = ctx.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                sign_in(page, base, who, password)
                if mode == "plugin":
                    choose(page, base, "dark")
                    for name, path in SCREENS[who]:
                        theme = shoot(page, base, path, out, "dark-%s-%s-%s" % (name, who, size_name), errors)
                        if theme != "dark":
                            problems.append("%s %s: not dark" % (name, who))
                        light_parts(page, "%s %s %s" % (name, who, size_name), leftovers)
                    extra_screens(page, base, who, size_name, out, leftovers, errors)
                    page.goto(base + SCREENS[who][0][1])
                    page.wait_for_timeout(4000)
                    open_menu(page)
                    page.screenshot(path=os.path.join(out, "dark-menu-%s-%s.png" % (who, size_name)))
                    choose(page, base, "light")
                for name in LIGHT[who]:
                    path = dict(SCREENS[who])[name]
                    shoot(page, base, path, out, "%s-%s-%s-%s" % ("light" if mode == "plugin" else "plain", name, who, size_name), errors)
                for e in errors:
                    print("  browser error: %s" % e[:300], flush=True)
                ctx.close()
        if mode == "plugin":
            # Auto, with the device set to dark
            ctx = browser.new_context(viewport=SIZES["computer"], color_scheme="dark")
            page = ctx.new_page()
            sign_in(page, base, "learner", "learner123")
            choose(page, base, "auto")
            theme = shoot(page, base, "en/learn/#/home", out, "auto-device-dark-learn-home-learner-computer", [])
            if theme != "dark":
                problems.append("Auto with a dark device wasn't dark")
            choose(page, base, "light")
            frame_check(page, base, "Kolibri Light on a dark device")
            ctx.close()
            ctx = browser.new_context(viewport=SIZES["computer"], color_scheme="light")
            page = ctx.new_page()
            sign_in(page, base, "learner", "learner123")
            choose(page, base, "dark")
            frame_check(page, base, "Kolibri Dark on a light device")
            page.screenshot(path=os.path.join(out, "dark-game-tally-learner-computer.png"))
            ctx.close()
            # A guest on the sign-in page, device dark (Auto), and Kolibri's loading screen as it first appears
            ctx = browser.new_context(viewport=SIZES["phone"], color_scheme="dark")
            page = ctx.new_page()
            shoot(page, base, "en/auth/#/signin", out, "auto-device-dark-signin-guest-phone", [])
            page.goto(base + "en/learn/", wait_until="commit")
            page.wait_for_timeout(250)
            page.screenshot(path=os.path.join(out, "auto-device-dark-loading-guest-phone.png"))
            ctx.close()
        browser.close()
    if mode == "plugin":
        with open(os.path.join(out, "still-light.txt"), "w") as f:
            f.write("\n".join(leftovers) + "\n" if leftovers else "Nothing large is still light.\n")
    if problems:
        print("\n".join(problems))
        sys.exit(1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
