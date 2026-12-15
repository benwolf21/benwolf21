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

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            link = urlsplit(attrs["href"])
            self.links.add((attrs["href"], attrs.get("lang", "en")))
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

# Each scenario opens in the requested language.
for path in ["adoption/", "pagination/", "counter/", "imports/", "pilot/"]:
    for fragment, language in [("", "en"), ("#fr", "fr")]:
        target = ("https://benwolf21.github.io/" + path + fragment, language)
        assert target in profile.links, f"Missing case link {target}"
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
print("Checked all five bilingual exercises and the SQL, API, import and recovery evidence")
