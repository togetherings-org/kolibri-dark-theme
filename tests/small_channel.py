"""Imports the smallest public channel from Kolibri Studio, so Learn's screens have something to show in the
screenshots. Run on the test device only; it's fine if it fails (the screenshots are then of an empty Learn)."""
import json
import subprocess
import sys
import urllib.request

LIST = "https://studio.learningequality.org/api/public/v1/channels?keyword=&language=en"
MAX_BYTES = 40 * 1024 * 1024

request = urllib.request.Request(LIST, headers={"User-Agent": "kolibri-dark-theme-ci", "Accept": "application/json"})
with urllib.request.urlopen(request, timeout=60) as r:
    channels = json.load(r)
print("%d public channels; fields: %s" % (len(channels), sorted(channels[0].keys()) if channels else []))
sized = [c for c in channels if c.get("published_size") and c.get("total_resource_count")]
sized.sort(key=lambda c: c["published_size"])
small = [c for c in sized if c["published_size"] <= MAX_BYTES and c["total_resource_count"] >= 5]
if not small:
    sys.exit("no small channel found")
c = small[0]
print("importing %s (%s, %d resources, %.1f MB)" % (c["name"], c["id"], c["total_resource_count"], c["published_size"] / 1e6))
subprocess.check_call(["kolibri", "manage", "importchannel", "network", c["id"]])
subprocess.check_call(["kolibri", "manage", "importcontent", "network", c["id"]])
