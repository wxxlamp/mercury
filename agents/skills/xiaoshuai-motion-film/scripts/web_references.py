"""Refresh the project’s website reference catalogue when starting a film."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fcntl
import hashlib
from http.client import HTTPException
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

SKILL = Path(__file__).resolve().parents[1]
SOURCES = SKILL / "references/网站来源.json"
CACHE = SKILL / "assets/网站动态参考"
LIMIT = 4_000_000


def catalogue_link(source, href):
    """A catalogue selects item pages on its own site, excluding navigation and downloads."""
    parts = urlsplit(urljoin(source["url"], href))
    if parts.netloc != urlsplit(source["url"]).netloc or parts.scheme != "https":
        return None
    if not re.fullmatch(source["path"], parts.path):
        return None
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def clean(text):
    return " ".join(text.split()).strip()[:160]


class CatalogueLinks(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.source = source
        self.items = {}
        self.link = None
        self.parts = []
        self.label = ""

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            attrs = dict(attrs)
            self.link = catalogue_link(self.source, attrs.get("href") or "")
            self.label = attrs.get("aria-label") or attrs.get("title") or ""
            self.parts = []

    def handle_data(self, text):
        if self.link:
            self.parts.append(text)

    def handle_endtag(self, tag):
        if tag == "a" and self.link:
            title = clean(self.label) or clean(" ".join(self.parts))
            if title and self.link not in self.items:
                self.items[self.link] = {"title": title, "url": self.link}
            self.link = None


def extract(source, data):
    kind = source.get("format", "html")
    if kind == "html":
        parser = CatalogueLinks(source)
        parser.feed(data.decode("utf-8"))
        parser.close()
        return parser.items
    items = {}
    if kind == "rss":
        for entry in ElementTree.fromstring(data).findall("./channel/item"):
            title = clean(entry.findtext("title") or "")
            url = catalogue_link(source, entry.findtext("link") or "")
            if title and url:
                items[url] = {"title": title, "url": url}
    elif kind == "github-case-directories":
        for entry in json.loads(data):
            if entry["type"] != "dir":
                continue
            slug, revision = entry["name"], entry["sha"]
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", slug) or not re.fullmatch(r"[0-9a-f]{40}", revision):
                raise ValueError("案例目录的名称或版本异常")
            title = re.sub(r"-(\d+)s$", r" · \1 秒", slug).replace("-", " ")
            url = source["home"].rstrip("/") + "/" + quote(slug)
            items[slug] = {"title": title, "url": url, "revision": revision}
    elif kind == "vibe-shots":
        for shot in json.loads(data):
            key, title = shot["id"], clean(shot["title"])
            if not re.fullmatch("[a-z0-9-]+", key) or not title:
                raise ValueError("镜头清单字段异常")
            file = shot["source"].partition("#")[0]
            if not re.fullmatch(r"src/[\w/-]+\.[jt]sx?", file):
                raise ValueError("镜头源码路径异常")
            repo = source["home"].replace("/tree/", "/blob/")
            items[key] = {"title": title, "url": repo + "/" + quote(file),
                          "example": key, "tags": shot.get("tags", []),
                          "revision": hashlib.sha256(json.dumps(shot, ensure_ascii=False, sort_keys=True).encode()).hexdigest()}
    else:
        raise ValueError("未知的网站目录格式 " + kind)
    return items


def poll(source, previous):
    headers = {"User-Agent": "Mozilla/5.0 (compatible; XiaoshuaiReferenceIndex/1.0)"}
    same_config = previous.get("source") == source
    if previous.get("items") and same_config:
        for key, header in (("etag", "If-None-Match"), ("modified", "If-Modified-Since")):
            if previous.get(key):
                headers[header] = previous[key]
    try:
        with urlopen(Request(source["url"], headers=headers), timeout=10) as response:
            data = response.read(LIMIT + 1)
            if len(data) > LIMIT:
                raise ValueError("网页目录超出读取范围")
            items = extract(source, data)
            if not items:
                raise ValueError("目录未解析到候选，需复核来源格式")
            if source.get("include_title"):
                include = re.compile(source["include_title"], re.IGNORECASE)
                items = {key: item for key, item in items.items() if include.search(item["title"])}
            return items, response.headers.get("ETag"), response.headers.get("Last-Modified")
    except HTTPError as error:
        if error.code == 304 and same_config and previous.get("items"):
            return None, previous.get("etag"), previous.get("modified")
        raise


def checked(source, previous, now):
    try:
        items, etag, modified = poll(source, previous)
    except (OSError, URLError, HTTPException, ValueError, TypeError, KeyError, ElementTree.ParseError) as error:
        return {**previous, "source": previous.get("source", source), "status": "沿用缓存" if previous.get("items") else "未取得",
                "checked": now, "error": str(error), "added": [], "updated": []}
    records = previous.get("items", {}).copy()
    if previous.get("source") != source and "path" in source:
        records = {key: record for key, record in records.items()
                   if catalogue_link(source, record["item"]["url"])}
    added, updated = [], []
    if items is not None:
        for key, item in items.items():
            old = records.get(key)
            if old is None:
                added.append(key)
            elif item != old["item"]:
                updated.append(key)
            records[key] = {"item": item, "first": old["first"] if old else now,
                            "changed": now if old is None or item != old["item"] else old["changed"]}
    return {"source": source, "checked": now, "last_ok": now, "status": "已查",
            "etag": etag, "modified": modified, "added": added, "updated": updated, "items": records,
            "current": list(items) if items is not None else previous["current"]}


def md_text(text):
    return re.sub(r"([\\\[\]*_\x60<>])", r"\\\1", clean(text))


def item_line(record, label=""):
    item = record["item"]
    name = md_text(item["title"])
    url = item["url"].replace("(", "%28").replace(")", "%29")
    details = " · " + md_text(item["example"]) if item.get("example") else ""
    return f"- {label}[{name}]({url}){details}"


def report(state, brief=False):
    title = "本片开片时的网站参考" if brief else "网站候选目录"
    lines = [f"# {title}", "", f"查新时间 {state['checked']}（UTC）。以下是待审候选。首次收录表示本项目首次看到该条，网站发表时间以原页为准。"]
    if brief:
        lines += ["", "每个来源优先展示本次新增或有改动的例子，最多三条。选中的页面、示例名和对本镜的用法写入分镜。"]
    for row in state["sources"].values():
        source = row["source"]
        home = source.get("home", source["url"])
        records = row.get("items", {})
        current = row.get("current", [])
        added, updated = row["added"], row["updated"]
        lines += ["", f"## {source['name']}", "",
                  f"{'、'.join(source['topics'])} · {row['status']} · 新收录 {len(added)} · 变更 {len(updated)} · [来源目录]({home})"]
        if row.get("error"):
            lines += ["", f"此次未能读取目录。最近成功时间 {row.get('last_ok', '暂无')}（UTC）。"]
        order = list(dict.fromkeys(added + updated + current))
        if order:
            lines.append("")
        for key in order[:3] if brief else order:
            label = "新收录 · " if key in added else ("有变更 · " if key in updated else "")
            lines.append(item_line(records[key], label))
        historical = [key for key in records if key not in current]
        if historical and not brief:
            lines += ["", "<details><summary>此前收录，本次目录中未列出</summary>", ""]
            lines.extend(item_line(records[key]) for key in historical)
            lines += ["", "</details>"]
    return "\n".join(lines) + "\n"


def refresh(sources_file=SOURCES, cache=CACHE):
    sources = json.loads(sources_file.read_text(encoding="utf-8"))
    if len({s["id"] for s in sources}) != len(sources):
        raise ValueError("网站来源 id 重复")
    cache.mkdir(parents=True, exist_ok=True)
    fd = os.open(cache, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        state_path = cache / "网站索引.json"
        previous = json.loads(state_path.read_text(encoding="utf-8"))["sources"] if state_path.exists() else {}
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with ThreadPoolExecutor(max_workers=6) as pool:
            rows = pool.map(lambda s: checked(s, previous.get(s["id"], {}), now), sources)
            state = {"checked": now, "sources": {s["id"]: row for s, row in zip(sources, rows)}}
        with TemporaryDirectory(dir=cache) as tmp:
            stage = Path(tmp)
            (stage / "index").write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            (stage / "page").write_text(report(state), encoding="utf-8")
            (stage / "index").replace(state_path)
            (stage / "page").replace(cache / "候选目录.md")
        return state
    finally:
        os.close(fd)


def summary(state):
    rows = list(state["sources"].values())
    failures = [r["source"]["name"] for r in rows if r["status"] != "已查"]
    result = (f"网站参考已查 {len(rows) - len(failures)}/{len(rows)} 个目录，"
              f"新收录 {sum(len(r['added']) for r in rows)} 条，更新 {sum(len(r['updated']) for r in rows)} 条")
    return result + ("。暂未连通或解析：" + "、".join(failures) if failures else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=SOURCES)
    parser.add_argument("--cache", type=Path, default=CACHE)
    args = parser.parse_args()
    state = refresh(args.sources, args.cache)
    print(summary(state))
    if all(r["status"] != "已查" for r in state["sources"].values()):
        sys.exit(1)

