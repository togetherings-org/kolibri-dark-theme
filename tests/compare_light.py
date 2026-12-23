"""Light with the plugin must look the same as Kolibri without it: compares each light-*.png with its plain-*.png.

    python -m tests.compare_light OUT_DIR

Prints how many pixels differ in each pair, and exits non-zero if any pair differs by more than 1% (times, points
and other live numbers can change a few pixels between the two runs)."""
import glob
import os
import sys

from PIL import Image, ImageChops


def main(out):
    worst = 0.0
    pairs = sorted(glob.glob(os.path.join(out, "light-*.png")))
    for light in pairs:
        plain = light.replace(os.sep + "light-", os.sep + "plain-")
        if not os.path.exists(plain):
            print("%s: no plain copy" % os.path.basename(light))
            continue
        a, b = Image.open(light).convert("RGB"), Image.open(plain).convert("RGB")
        if a.size != b.size:
            h = min(a.height, b.height)
            a, b = a.crop((0, 0, a.width, h)), b.crop((0, 0, b.width, h))
        diff = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 16 else 0)
        share = sum(diff.histogram()[255:]) / float(a.width * a.height) * 100
        worst = max(worst, share)
        print("%-45s %.2f%% of pixels differ" % (os.path.basename(light), share))
    if not pairs:
        print("no light screenshots")
        sys.exit(1)
    sys.exit(1 if worst > 1.0 else 0)


if __name__ == "__main__":
    main(sys.argv[1])
