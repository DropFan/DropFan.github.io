"""Offline checks for the static V2DL pages. Run with Python 3."""
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://v2dl.net/"
URLS = {"en": BASE, "zh-CN": BASE + "zh/"}
ALTERNATES = {**URLS, "x-default": BASE}
IMAGE = BASE + "assets/og.png"
errors = []


def check(file, field, actual, expected):
    if actual != expected:
        errors.append(f"{file}: {field}: expected {expected!r}, got {actual!r}")


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.file = file
        self.tags = defaultdict(list)
        self.meta = defaultdict(list)
        self.ids = set()
        self.links = []
        self.content = defaultdict(list)
        self.capture = None
        self.feed((ROOT / file).read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags[tag].append(a)
        if "id" in a:
            if a["id"] in self.ids:
                errors.append(f"{self.file}: duplicate id {a['id']}")
            self.ids.add(a["id"])
        for key in ("href", "src", "poster"):
            if key in a:
                self.links.append((key, a[key]))
        if tag == "img" and "alt" not in a:
            errors.append(f"{self.file}: img {a.get('src')} missing alt")
        if tag == "meta":
            if "charset" in a:
                self.meta["charset"].append(a["charset"])
            for key in ("property", "name", "http-equiv"):
                if key in a:
                    self.meta[a[key].lower()].append(a.get("content", "").strip())
        if tag in ("title", "h1") or (tag == "script" and a.get("type") == "application/ld+json"):
            self.capture = tag
            self.content[tag].append("")

    def handle_data(self, data):
        if self.capture:
            self.content[self.capture][-1] += data

    def handle_endtag(self, tag):
        if self.capture == tag:
            self.capture = None

    def single(self, key, values):
        if len(values) != 1 or not values[0].strip():
            errors.append(f"{self.file}: {key}: expected one nonempty value")
            return ""
        return values[0].strip()


def graph(page, lang, title):
    file = page.file
    data = json.loads(page.single("JSON-LD", page.content["script"]))
    check(file, "@context", data["@context"], "https://schema.org")
    nodes = data["@graph"]
    check(file, "@type", sorted(n["@type"] for n in nodes), ["Person", "ProfilePage", "WebSite"])
    person, site, profile = BASE + "#person", BASE + "#website", URLS[lang] + "#profile"
    expected = {
        "Person": {"@id": person, "name": "Tiger", "alternateName": "DropFan",
                   "sameAs": ["https://github.com/DropFan"]},
        "WebSite": {"@id": site, "url": BASE, "publisher": {"@id": person}},
        "ProfilePage": {"@id": profile, "url": URLS[lang], "name": title, "inLanguage": lang,
                        "mainEntity": {"@id": person}, "isPartOf": {"@id": site}},
    }
    ids = {node["@id"] for node in nodes}

    def references(obj):
        if isinstance(obj, dict):
            if "@id" in obj and obj["@id"].startswith(BASE) and obj["@id"] not in ids:
                errors.append(f"{file}: unresolved @id {obj['@id']}")
            for value in obj.values():
                references(value)
        elif isinstance(obj, list):
            for item in obj:
                references(item)

    references(data)
    for node in nodes:
        for key, value in expected[node["@type"]].items():
            check(file, node["@type"] + "." + key, node.get(key), value)


def inspect(page, lang):
    file = page.file
    check(file, "lang", [a.get("lang") for a in page.tags["html"]], [lang])
    page.single("h1", page.content["h1"])
    title = page.single("title", page.content["title"])
    for key, values in page.meta.items():
        page.single(key, values)
    required = {"charset": "utf-8", "viewport": "width=device-width, initial-scale=1"}
    links = page.tags["link"]
    canonical = [a.get("href") for a in links if a.get("rel") == "canonical"]
    if file == "404.html":
        check(file, "canonical", canonical, [])
        check(file, "JSON-LD", page.content["script"], [])
        required["robots"] = "noindex"
    else:
        url = URLS[lang]
        check(file, "canonical", canonical, [url])
        variants = [(a.get("hreflang"), a.get("href")) for a in links if a.get("rel") == "alternate"]
        check(file, "hreflang", Counter(variants), Counter(ALTERNATES.items()))
        other = "zh-CN" if lang == "en" else "en"
        switch = [(a.get("lang"), a.get("hreflang"), a.get("href")) for a in page.tags["a"]
                  if "language" in a.get("class", "").split()]
        check(file, "language", switch, [(other, other, urlsplit(URLS[other]).path)])
        desc = page.single("description", page.meta["description"])
        alt = page.single("og:image:alt", page.meta["og:image:alt"])
        locales = {"en": "en_US", "zh-CN": "zh_CN"}
        required.update({
            "author": "Tiger", "robots": "index, follow, max-image-preview:large",
            "og:type": "website", "og:site_name": "V2DL", "og:url": url,
            "og:locale": locales[lang], "og:locale:alternate": locales[other],
            "og:image:type": "image/png", "og:image:width": "1200", "og:image:height": "630",
            "twitter:card": "summary_large_image", "twitter:image:alt": alt,
        })
        for prefix in ("og:", "twitter:"):
            required.update({prefix + "title": title, prefix + "description": desc, prefix + "image": IMAGE})
        page.links.append(("og:image", IMAGE))
        try:
            graph(page, lang, title)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            errors.append(f"{file}: invalid JSON-LD: {exc}")
    for key, value in required.items():
        check(file, key, page.meta.get(key), [value])


def resources(page, pages):
    for key, link in page.links:
        if not link:
            errors.append(f"{page.file}: empty {key}")
            continue
        url = urlsplit(urljoin(BASE + page.file, link))
        if url.netloc != "v2dl.net":
            continue
        path = ROOT / unquote(url.path).lstrip("/")
        if path.is_dir():
            path /= "index.html"
        if ROOT not in path.resolve().parents or not path.is_file():
            errors.append(f"{page.file}: {key} missing local file {link}")
        elif url.fragment and path.suffix == ".html":
            target = pages.get(path.relative_to(ROOT).as_posix())
            if not target or unquote(url.fragment) not in target.ids:
                errors.append(f"{page.file}: {key} missing anchor {link}")


def main():
    files = {"index.html": "en", "zh/index.html": "zh-CN", "404.html": "en"}
    pages = {file: Page(file) for file in files}
    for file, page in pages.items():
        inspect(page, files[file])
        resources(page, pages)
    en, zh = pages["index.html"], pages["zh/index.html"]
    for key, a, b in (("title", en.content, zh.content), ("description", en.meta, zh.meta)):
        if a[key] == b[key]:
            errors.append(f"zh/index.html: duplicate {key} from index.html")

    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    try:
        root = ET.parse(ROOT / "sitemap.xml").getroot()
        check("sitemap.xml", "root", root.tag, ns + "urlset")
        urls = [loc.text for loc in root.findall(f"{ns}url/{ns}loc")]
        check("sitemap.xml", "loc", Counter(urls), Counter(URLS.values()))
    except ET.ParseError as exc:
        errors.append(f"sitemap.xml: invalid XML: {exc}")
    lines = (ROOT / "robots.txt").read_text(encoding="utf-8").splitlines()
    rules = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    check("robots.txt", "rules", rules, ["User-agent: *", "Allow: /", "Sitemap: " + BASE + "sitemap.xml"])
    if errors:
        sys.exit("\n".join(errors))
    print("SEO OK: en, zh-CN, 404, local links, sitemap and robots")


if __name__ == "__main__":
    try:
        main()
    except OSError as exc:
        sys.exit(str(exc))
