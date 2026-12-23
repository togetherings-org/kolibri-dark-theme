"""The plugin's server side: the script in every page's <head>, the API that keeps each person's choice, and the
page to choose.
"""
import json

from django.http import HttpResponse, HttpResponseNotAllowed, JsonResponse
from django.shortcuts import render
from django.urls import NoReverseMatch, reverse
from django.views.decorators.http import require_GET

from . import colours
from .models import CHOICES, DEFAULT, ThemeChoice


def _signed_in(request):
    return not request.user.is_anonymous


def choice_for(request):
    """The signed-in person's choice, or None for a guest (whose choice stays in their browser)."""
    if not _signed_in(request):
        return None
    row = ThemeChoice.objects.filter(user_id=request.user.id).first()
    return row.choice if row else DEFAULT


def _api_url():
    try:
        return reverse("kolibri:kolibri_dark_theme:theme_api")
    except NoReverseMatch:
        return None


# Runs in every page's <head>, before anything is drawn. Guests' choice is kept in this browser (localStorage),
# signed-in people's with their account. "auto" asks the device, and reloads when the device changes.
HEAD_SCRIPT = """(function () {
  var data = %(data)s;
  var choice = data.choice;
  if (!data.signedIn) {
    try { choice = window.localStorage.getItem("kolibri-theme"); } catch (e) { choice = null; }
  }
  if (["auto", "light", "dark"].indexOf(choice) < 0) choice = "auto";
  var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  var theme = choice === "dark" || (choice === "auto" && media && media.matches) ? "dark" : "light";
  document.documentElement.setAttribute("data-kolibri-theme", theme);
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
    data = {
        "choice": choice_for(request),
        "signedIn": _signed_in(request),
        "api": _api_url(),
        "dark": colours.DARK,
    }
    body = HEAD_SCRIPT % {"data": json.dumps(data, separators=(",", ":"))}
    response = HttpResponse(body, content_type="application/javascript; charset=utf-8")
    # Different for each person, and it changes when they choose.
    response["Cache-Control"] = "no-store"
    response["Vary"] = "Cookie"
    return response


def theme_api(request):
    """GET: {"choice": ...}. POST {"choice": "auto"|"light"|"dark"}: keep it with the signed-in account."""
    if request.method == "GET":
        return JsonResponse({"choice": choice_for(request), "signedIn": _signed_in(request)})
    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])
    if not _signed_in(request):
        return JsonResponse({"error": "Sign in to keep a theme with your account."}, status=403)
    try:
        choice = json.loads(request.body.decode("utf-8") or "{}").get("choice")
    except (ValueError, AttributeError):
        choice = None
    if choice not in CHOICES:
        return JsonResponse({"error": "The theme is auto, light or dark."}, status=400)
    ThemeChoice.objects.update_or_create(user_id=request.user.id, defaults={"choice": choice})
    return JsonResponse({"choice": choice})


@require_GET
def page(request):
    return render(request, "kolibri_dark_theme/page.html")
