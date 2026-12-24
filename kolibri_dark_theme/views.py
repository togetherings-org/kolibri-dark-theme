"""The plugin's server side: the script in every page's <head>, the API that keeps each person's choices, and the
page to choose.
"""
import json

from django.http import HttpResponse, HttpResponseNotAllowed, JsonResponse
from django.shortcuts import render
from django.urls import NoReverseMatch, reverse
from django.views.decorators.http import require_GET

from . import colours
from .models import CHOICES, DEFAULT, TIDY_CARDS_DEFAULT, ThemeChoice


def _signed_in(request):
    return not request.user.is_anonymous


def choices_for(request):
    """The signed-in person's choices, or None for each for a guest (whose choices stay in their browser)."""
    if not _signed_in(request):
        return {"choice": None, "tidyCards": None}
    row = ThemeChoice.objects.filter(user_id=request.user.id).first()
    return {
        "choice": row.choice if row else DEFAULT,
        "tidyCards": row.tidy_cards if row else TIDY_CARDS_DEFAULT,
    }


def _api_url():
    try:
        return reverse("kolibri:kolibri_dark_theme:theme_api")
    except NoReverseMatch:
        return None


# Runs in every page's <head>, before anything is drawn. Guests' choices are kept in this browser (localStorage),
# signed-in people's with their account. "auto" asks the device, and reloads when the device changes.
HEAD_SCRIPT = """(function () {
  var data = %(data)s;
  var choice = data.choice;
  if (!data.signedIn) {
    data.tidyCards = %(tidy_default)s;
    try {
      choice = window.localStorage.getItem("kolibri-theme");
      var cards = window.localStorage.getItem("kolibri-tidy-cards");
      if (cards) data.tidyCards = cards === "on";
    } catch (e) { choice = null; }
  }
  if (["auto", "light", "dark"].indexOf(choice) < 0) choice = "auto";
  var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  var theme = choice === "dark" || (choice === "auto" && media && media.matches) ? "dark" : "light";
  document.documentElement.setAttribute("data-kolibri-theme", theme);
  if (data.tidyCards) document.documentElement.setAttribute("data-kolibri-cards", "tidy");
  data.choice = choice;
  data.theme = theme;
  window.kolibriDarkTheme = data;
  if (choice === "auto" && media) {
    var reload = function () { window.location.reload(); };
    if (media.addEventListener) media.addEventListener("change", reload);
    else if (media.addListener) media.addListener(reload);
  }
})();
"""


@require_GET
def theme_script(request):
    data = dict(choices_for(request), signedIn=_signed_in(request), api=_api_url(), dark=colours.DARK)
    body = HEAD_SCRIPT % {
        "data": json.dumps(data, separators=(",", ":")),
        "tidy_default": json.dumps(TIDY_CARDS_DEFAULT),
    }
    response = HttpResponse(body, content_type="application/javascript; charset=utf-8")
    # Different for each person, and it changes when they choose.
    response["Cache-Control"] = "no-store"
    response["Vary"] = "Cookie"
    return response


def theme_api(request):
    """GET: {"choice": ..., "tidyCards": ...}. POST either or both, {"choice": "auto"|"light"|"dark", "tidyCards":
    true|false}: keep them with the signed-in account."""
    if request.method == "GET":
        return JsonResponse(dict(choices_for(request), signedIn=_signed_in(request)))
    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])
    if not _signed_in(request):
        return JsonResponse({"error": "Sign in to keep your choices with your account."}, status=403)
    try:
        sent = json.loads(request.body.decode("utf-8") or "{}")
    except ValueError:
        sent = None
    if not isinstance(sent, dict) or not ("choice" in sent or "tidyCards" in sent):
        return JsonResponse({"error": "Send a theme, or whether channel cards are tidy."}, status=400)
    changes = {}
    if "choice" in sent:
        if sent["choice"] not in CHOICES:
            return JsonResponse({"error": "The theme is auto, light or dark."}, status=400)
        changes["choice"] = sent["choice"]
    if "tidyCards" in sent:
        if not isinstance(sent["tidyCards"], bool):
            return JsonResponse({"error": "Tidy channel cards are true or false."}, status=400)
        changes["tidy_cards"] = sent["tidyCards"]
    ThemeChoice.objects.update_or_create(user_id=request.user.id, defaults=changes)
    return JsonResponse(choices_for(request))


@require_GET
def page(request):
    return render(request, "kolibri_dark_theme/page.html")
