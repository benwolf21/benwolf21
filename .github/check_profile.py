"""Check the profile artwork offline, including the reduced-motion alternative."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree


class Artwork(HTMLParser):
    def __init__(self):
        super().__init__()
        self.projects = []
        self.motion = {}
        self.links = set()
        self.visible = set()
        self.intro = set()
        self.cards = []
        self.card = None
        self.details = 0

    def handle_endtag(self, tag):
        if tag == "td":
            self.card = None
        if tag == "details":
            self.details -= 1

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "details":
            self.details += 1
        if tag == "td":
            assert not self.details, "Keep the gallery expanded"
            self.card = set()
            self.cards.append(self.card)
        if tag == "a":
            link = urlsplit(attrs["href"])
            target = (attrs["href"], attrs.get("lang", "en"))
            self.links.add(target)
            if not self.details:
                self.visible.add(target)
                if not self.cards:
                    self.intro.add(target)
                if self.card is not None:
                    self.card.add(target)
            assert (link.scheme == "https" and link.hostname) or (
                link.scheme == "mailto" and "@" in link.path
            ), link
        if tag not in ("source", "img"):
            return
        if tag == "img":
            assert attrs.get("alt", "").strip(), "Describe each image"
        else:
            assert "prefers-reduced-motion: reduce" in attrs["media"]
        url = urlsplit(attrs["src"] if tag == "img" else attrs["srcset"])
        if url.hostname:
            assert url.hostname == "raw.githubusercontent.com"
            owner, repo, ref, folder, file = url.path.strip("/").split("/")
            assert (owner, repo, folder) == ("benwolf21", "benwolf21", "docs")
            assert file == ("banner.png" if tag == "source" else "banner.svg")
            self.motion[tag] = ref
            path = Path(folder, file)
        else:
            path = Path(url.path)
            assert path.parent == Path("docs")
            self.projects.append(path)
        if path.suffix == ".svg":
            assert ElementTree.parse(path).getroot().tag.endswith("}svg")
        else:
            with path.open("rb") as image:
                assert image.read(8) == b"\x89PNG\r\n\x1a\n", path


profile = Artwork()
profile.feed(Path("README.md").read_text(encoding="utf-8"))
profile.close()
assert profile.motion["source"] == profile.motion["img"], "Use one revision for both banners"
# Keep all six cards visible, with the three general software projects first.
gallery = ["bakery-orders", "work-hours", "convert-flower",
           "wolf-halo-rust", "uriel", "music-production-website"]
assert profile.projects == [Path("docs", name + ".png") for name in gallery], profile.projects
print(f"Checked {len(profile.projects)} project images and both banner formats")

# A generic support link opens the duplicate-order case instead of the correction.
for language in ("en", "fr"):
    href = f"https://benwolf21.github.io/counter/#{language}-5"
    assert (href, language) in profile.intro, f"Missing correction case before the gallery: {href}"

# Each scenario opens in the requested language.
assert profile.details == 0
assert len(profile.cards) == len(gallery)
exercises = ["counter/", "shifts/", "imports/", "queue/", "payment/",
             "pagination/", "pilot/", "adoption/"]
for index, path in enumerate(exercises):
    for fragment, language in [("", "en"), ("#fr", "fr")]:
        target = ("https://benwolf21.github.io/" + path + fragment, language)
        assert target in profile.visible, f"Missing visible case link {target}"
        if index < 3:
            assert target in profile.cards[index], f"Wrong project card for {target}"
for path in ["sql/routing-diff.sql", "api/replay.mjs", "sql/cancel-review.sql"]:
    url = "https://github.com/benwolf21/technical-support-portfolio/blob/main/" + path
    assert (url, "en") in profile.links, f"Missing investigation link {url}"
for path in [
    "technical-support-portfolio/blob/main/troubleshooting/retries.md#did-the-corrected-inscription-reach-the-baker",
    "technical-support-portfolio/tree/main/pagination",
    "convert-flower/pull/15",
    "convert-flower/blob/main/tests/test_json_review.py",
    "benwolf21.github.io/blob/main/qa/browser.mjs",
    "convert-flower/blob/main/docs/reconcile.md",
    "convert-flower/blob/main/tests/test_check_join.py",
    "work-hours/pull/4",
    "work-hours#try-the-recovery-in-one-minute",
]:
    assert ("https://github.com/benwolf21/" + path, "en") in profile.links, path
print("Checked the correction case, eight bilingual exercises and the SQL, API, import and recovery evidence")
