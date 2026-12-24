"""The tidy channel cards (kolibri_dark_theme/cards.py) in a running Kolibri with tests/card_channels.py's channels.

    python -m tests.channel_cards http://127.0.0.1:8080/ OUT_DIR

Measures Library's and Home's cards as they're drawn, at each of Kolibri's layouts (one to four cards in a row, from a
small phone to a wide screen): the logo and the text are centred on each other, everything in a row lines up, the count
is under the logo, and nothing is cut off or overlaps. Also in Arabic, in a browser without CSS subgrid, and other
libraries' cards; and with the setting off, the cards have Kolibri's own size. Then the setting itself, on the Theme
page. Takes a picture of each, and exits non-zero if anything is wrong."""
import os
import sys

from playwright.sync_api import sync_playwright

from tests.screenshots import USERS, choose, shoot, sign_in

# Width and height, and how many cards Kolibri puts in a row on Library and on Home (useCardLayoutSpan.js, CardGrid.vue)
SIZES = {
    "phone-320": (320, 568, 1, 1), "phone-360": (360, 720, 1, 1), "phone-390": (390, 844, 1, 1),
    "large-phone-590": (590, 900, 1, 1), "tablet-768": (768, 1024, 2, 2), "tablet-840": (840, 1100, 2, 2),
    "landscape-1000": (1000, 700, 3, 3), "computer-1280": (1280, 900, 3, 3), "wide-1500": (1500, 900, 3, 3),
    "wide-1700": (1700, 950, 4, 3),
}
LIBRARY, HOME = "en/learn/#/library", "en/learn/#/home"

MEASURE = """() => {
  const box = el => { const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height,
    right: r.right, bottom: r.bottom, cx: r.x + r.width / 2, cy: r.y + r.height / 2 }; };
  const shown = el => el && el.getClientRects().length;
  const cards = [...document.querySelectorAll('.card-main-wrapper, .base-channel-card')]
    .filter(c => shown(c) && c.querySelector('.title') && c.querySelector('.pure-g'));
  return { pageWidth: document.documentElement.scrollWidth, windowWidth: innerWidth, cards: cards.map(c => {
    const [first, second] = c.querySelectorAll('.pure-g > .grid-item');
    const text = second.querySelector('span span');
    const range = document.createRange();                    // the words themselves, not the box around them
    if (text) range.selectNodeContents(text);
    const count = c.querySelector('.coach-content-label'), wifi = c.querySelector('.wifi-icon svg');
    return { title: c.querySelector('.title').innerText.trim().slice(0, 30), card: box(c),
      heading: box(c.querySelector('.title span span')), headingBox: box(c.querySelector('.title')),
      logo: box(first), picture: first.querySelector('.card-thumbnail-wrapper, .channel-thumbnail') ?
        box(first.querySelector('.card-thumbnail-wrapper, .channel-thumbnail')) : null,
      text: text && text.innerText.trim() ? box(text) : null,
      count: shown(count) ? box(count) : null, wifi: shown(wifi) ? box(wifi) : null };
  }) };
}"""


def rows(cards):
    found = {}
    for card in cards:
        found.setdefault(round(card["card"]["y"]), []).append(card)
    return [found[y] for y in sorted(found)]


def check(seen, where, per_row, problems, line_up=True):
    """What must be true of tidy cards at any size. line_up: every row's logos, also when titles differ in length."""
    def wrong(card, what):
        problems.append("%s, \"%s\": %s" % (where, card["title"], what))

    cards = seen["cards"]
    if not cards:
        problems.append("%s: no channel cards" % where)
        return
    if seen["pageWidth"] > seen["windowWidth"] + 1:
        problems.append("%s: the page is wider than the window (%d)" % (where, seen["pageWidth"]))
    all_rows = rows(cards)
    if per_row and max(len(r) for r in all_rows) != per_row:
        problems.append("%s: %d cards in a row, not %d" % (where, max(len(r) for r in all_rows), per_row))
    for c in cards:
        card, logo, picture, text, count, wifi = (c[k] for k in ("card", "logo", "picture", "text", "count", "wifi"))
        if text and picture and abs(text["cy"] - picture["cy"]) > 1.5:
            wrong(c, "the text is %.1f px off the logo's middle" % (text["cy"] - picture["cy"]))
        if picture and (picture["w"] > 75 or picture["h"] > 75 or picture["w"] < 47):
            wrong(c, "the logo's box is %.0f by %.0f" % (picture["w"], picture["h"]))
        if picture and picture["y"] < c["headingBox"]["bottom"]:
            wrong(c, "the logo overlaps the title")
        for name, part in (("title", c["heading"]), ("text", text), ("logo", picture), ("count", count), ("wifi icon", wifi)):
            if part and (part["bottom"] > card["bottom"] or part["x"] < card["x"] or part["right"] > card["right"]
                         or part["y"] < card["y"]):
                wrong(c, "the %s sticks out of the card" % name)
        if text and picture and text["x"] < picture["right"] and picture["x"] < text["right"]:
            wrong(c, "the text and logo overlap")
        if count and count["y"] < logo["bottom"]:
            wrong(c, "the count overlaps the logo")
        if count and abs(count["cx"] - logo["cx"]) > 4:
            wrong(c, "the count is %.1f px off the logo's middle" % (count["cx"] - logo["cx"]))
        if wifi:
            for name, part in (("title", c["heading"]), ("text", text), ("logo", picture)):
                if part and wifi["x"] < part["right"] and part["x"] < wifi["right"] and wifi["y"] < part["bottom"] and part["y"] < wifi["bottom"]:
                    wrong(c, "the wifi icon overlaps the %s" % name)
    for row in all_rows:
        heights = [c["card"]["h"] for c in row]
        if max(heights) - min(heights) > 1:
            wrong(row[0], "cards in its row aren't equally tall: %s" % [round(h) for h in heights])
        for name in ("picture", "count"):
            tops = [c[name]["cy"] for c in row if c[name]]
            if line_up and tops and max(tops) - min(tops) > 1:
                wrong(row[0], "each %s in its row isn't at the same height: %s" % (name, [round(t) for t in tops]))
    print("%-34s %d cards, %d in a row, heights %s" % (
        where, len(cards), max(len(r) for r in all_rows), [round(r[0]["card"]["h"]) for r in all_rows]), flush=True)


def picture(page, out, name):
    page.mouse.move(1, 1)
    page.wait_for_timeout(300)
    page.screenshot(path=os.path.join(out, "cards-%s.png" % name), full_page=True)


def new_page(browser, base, who, size, tidy=None, theme="dark"):
    context = browser.new_context(viewport={"width": size[0], "height": size[1]})
    # No welcome dialog over the cards, in any language: Kolibri keeps that it was closed under this name
    context.add_init_script("""const get = Storage.prototype.getItem;
        Storage.prototype.getItem = function (key) {
          return String(key).startsWith('DEVICE_WELCOME_MODAL_DISMISSED') ? 'true' : get.call(this, key);
        };""")
    page = context.new_page()
    sign_in(page, base, who, USERS[who])
    choose(page, base, theme, tidy)
    return page


def main(base, out):
    os.makedirs(out, exist_ok=True)
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        big = SIZES["computer-1280"]
        # Every layout, as a coach, who sees counts; Kolibri rearranges the cards when the window changes size
        for theme in ("dark", "light"):
            page = new_page(browser, base, "coach", big, True, theme)
            for name, path, column in (("library", LIBRARY, 2), ("home", HOME, 3)):
                shoot(page, base, path, out, "cards-%s-%s-computer-1280" % (name, theme), [])
                for size_name, size in SIZES.items():
                    page.set_viewport_size({"width": size[0], "height": size[1]})
                    page.wait_for_timeout(700)
                    check(page.evaluate(MEASURE), "%s %s %s" % (name, theme, size_name), size[column], problems)
                    picture(page, out, "%s-%s-%s" % (name, theme, size_name))
                page.set_viewport_size({"width": big[0], "height": big[1]})
            page.context.close()
        # A learner, who sees no counts; then a browser without subgrid; then a card focused from the keyboard
        page = new_page(browser, base, "learner", big, True)
        shoot(page, base, LIBRARY, out, "cards-library-dark-learner", [])
        seen = page.evaluate(MEASURE)
        check(seen, "library dark, learner", 3, problems)
        if any(c["count"] for c in seen["cards"]):
            problems.append("a learner sees counts of coach resources")
        page.locator(".card-main-wrapper").first.focus()
        page.keyboard.press("Tab")
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(out, "cards-library-dark-focus.png"))
        page.evaluate("() => { for (const s of document.querySelectorAll('head style')) s.textContent = s.textContent.replace(/subgrid/g, 'none-such'); }")
        page.wait_for_timeout(300)
        check(page.evaluate(MEASURE), "library dark, no subgrid", 3, problems, line_up=False)
        picture(page, out, "library-dark-no-subgrid")
        page.context.close()
        # Arabic, right to left
        page = new_page(browser, base, "coach", big, True)
        for name, path in (("library", "ar/learn/#/library"), ("home", "ar/learn/#/home")):
            shoot(page, base, path, out, "cards-%s-dark-arabic" % name, [])
            seen = page.evaluate(MEASURE)
            check(seen, "%s dark, Arabic" % name, 3, problems)
            if seen["cards"] and seen["cards"][0]["logo"]["cx"] < seen["cards"][0]["card"]["cx"]:
                problems.append("%s in Arabic: the logo isn't on the right" % name)
        page.set_viewport_size({"width": 360, "height": 720})
        page.goto("about:blank")
        shoot(page, base, "ar/learn/#/library", out, "cards-library-dark-arabic-phone-360", [])
        check(page.evaluate(MEASURE), "library dark, Arabic, phone", 1, problems)
        page.context.close()
        # Another library's cards, with a wifi icon: Kolibri's own online library, which only administrators see
        page = new_page(browser, base, "admin", big, True)
        shoot(page, base, "en/learn/#/library", out, "cards-other-library-dark", [])
        try:
            page.locator(".wifi-icon").first.wait_for(timeout=20000)
            page.wait_for_timeout(1000)
            for size_name in ("computer-1280", "tablet-768", "phone-360"):
                page.set_viewport_size({"width": SIZES[size_name][0], "height": SIZES[size_name][1]})
                page.wait_for_timeout(700)
                check(page.evaluate(MEASURE), "other library %s" % size_name, SIZES[size_name][2], problems)
                picture(page, out, "other-library-dark-%s" % size_name)
        except Exception as e:
            print("::warning::Couldn't look at another library's cards: %s" % str(e).splitlines()[0], flush=True)
        page.context.close()
        # Off: Kolibri's own cards. Tidy cards are only shorter: each is as wide, and in the same column, as Kolibri's
        page = new_page(browser, base, "admin", big, False)
        for name, path, height in (("library", LIBRARY, 270), ("home", HOME, 218)):
            shoot(page, base, path, out, "cards-%s-dark-off" % name, [])
            page.wait_for_timeout(4000)                     # the online library's cards
            picture(page, out, "%s-dark-off" % name)
            off = page.evaluate(MEASURE)["cards"]
            heights = {round(c["card"]["h"]) for c in off}
            print("%s, off: %d cards, heights %s" % (name, len(off), heights), flush=True)
            if heights != {height}:
                problems.append("%s with tidy cards off: heights %s, not Kolibri's %d" % (name, heights, height))
            page.evaluate("() => document.documentElement.setAttribute('data-kolibri-cards', 'tidy')")
            page.wait_for_timeout(300)
            for before, after in zip(off, page.evaluate(MEASURE)["cards"]):
                if any(abs(before["card"][k] - after["card"][k]) > 1 for k in ("x", "w")):
                    problems.append("%s, \"%s\": a tidy card isn't as wide as Kolibri's, or has moved sideways: %s, %s" % (
                        name, before["title"], before["card"], after["card"]))
        page.context.close()
        setting(browser, base, out, problems)
        browser.close()
    if problems:
        print("\n".join(["", "Wrong:"] + problems))
        sys.exit(1)


def setting(browser, base, out, problems):
    """The checkbox on the Theme page, with the keyboard: signed in, then as a guest."""
    tidy = "() => document.documentElement.getAttribute('data-kolibri-cards') === 'tidy'"
    for who in ("learner", None):
        page = browser.new_context(viewport={"width": 1280, "height": 900}).new_page()
        if who:
            sign_in(page, base, who, USERS[who])
            choose(page, base, "dark", True)
        for expected in (True, False, True):
            shoot(page, base, "en/kolibri_dark_theme/", out, "cards-setting-%s" % (who or "guest"), [])
            box = page.get_by_role("checkbox", name="Tidy channel cards")
            if box.is_checked() is not expected or page.evaluate(tidy) is not expected:
                problems.append("the setting for %s, after loading the page: not %s" % (who or "a guest", expected))
            box.focus()
            page.keyboard.press("Space")
            page.wait_for_timeout(1200)
            if box.is_checked() is expected or page.evaluate(tidy) is expected:
                problems.append("the setting for %s didn't change with the keyboard" % (who or "a guest"))
        print("the setting works for %s" % (who or "a guest"), flush=True)
        if who:
            choose(page, base, "dark", True)
        page.context.close()


if __name__ == "__main__":
    main(*sys.argv[1:3])
