"""Channels for looking at the channel cards on Library and Home: a square, a wide and a tall logo, and none; short,
long and missing text; titles that take one line, two, or more than two; Arabic; and counts of coach resources.
They're made up, have nothing in them, and go on the test device only:

    kolibri manage shell -c "from tests.card_channels import make; make()"
"""
import base64
import io

from PIL import Image, ImageDraw

LONG = ("Free lessons, games, and stories about water, food, health, and the places people live, made with teachers and "
        "learners for schools and homes.")

CHANNELS = [  # title, text on the card, logo (width, height), coach resources
    ("Square logo", "Free learning games, interactive lessons, and tools for education.", (240, 240), 123),
    ("Wide logo", LONG, (320, 90), 123),
    ("No logo, and a title that takes two lines on most cards", "A short line of text.", None, 0),
    ("Tall logo", LONG, (90, 240), 12345),
    ("No text", "", (240, 240), 0),
    ("A title that is far too long for two lines, so Kolibri cuts it off after the second line and adds three dots, "
     "whatever the size of the screen", LONG, (320, 180), 7),
    ("\u0627\u0644\u0639\u0644\u0648\u0645 \u0644\u0644\u062c\u0645\u064a\u0639",
     "\u062f\u0631\u0648\u0633 \u0648\u0623\u0644\u0639\u0627\u0628 \u0645\u062c\u0627\u0646\u064a\u0629 \u0639\u0646 "
     "\u0627\u0644\u0645\u0627\u0621 \u0648\u0627\u0644\u0635\u062d\u0629.", (240, 240), 0),
    ("One line", "One line.", (200, 200), 1),
    ("Averyveryverylongwordwithoutspacesinitstitlethatcannotbreak", "Averyveryverylongwordwithoutspacesinitstext" * 3,
     (320, 90), 0),
]


def logo(size, number):
    if not size:
        return ""
    image = Image.new("RGB", size, ["#1c6e8c", "#b8412f", "#3d7a3a", "#6b4a9e"][number % 4])
    draw = ImageDraw.Draw(image)
    draw.rectangle([4, 4, size[0] - 5, size[1] - 5], outline="white", width=4)
    draw.line([0, 0, size[0], size[1]], fill="white", width=4)
    data = io.BytesIO()
    image.save(data, "PNG")
    return "data:image/png;base64," + base64.b64encode(data.getvalue()).decode()


def make():
    from kolibri.core.content.models import ChannelMetadata, ContentNode

    for i, (title, text, size, coach) in enumerate(CHANNELS):
        channel_id, root_id = "f%031x" % (i + 1), "e%031x" % (i + 1)    # after the real channel's id in any list
        root = ContentNode.objects.create(id=root_id, title=title, content_id=root_id, channel_id=channel_id,
                                          kind="topic", available=True, num_coach_contents=coach)
        ChannelMetadata.objects.create(id=channel_id, name=title, tagline=text[:150], description="",
                                       thumbnail=logo(size, i), root=root, min_schema_version="1", order=i + 1)
    # One with only a description, which Home shows on up to six lines
    channel = ChannelMetadata.objects.get(id="f%031x" % 4)
    channel.tagline, channel.description = "", (LONG + " ") * 2
    channel.save()
    print("%d made-up channels" % len(CHANNELS))
