"""네이버 블로그(sdlegal) RSS를 읽어 blog-posts.json에 합치고 blog.html 글 목록을 만든다.

RSS는 최근 글만 주므로, 한 번 들어온 글은 blog-posts.json에 남겨 목록에서 빠지지 않게 한다.
사용: python scripts/build_blog_list.py [rss 파일 경로]  (경로가 없으면 RSS 주소에서 받는다)
"""
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RSS_URL = "https://rss.blog.naver.com/sdlegal.xml"
DATA = ROOT / "blog-posts.json"
OUT = ROOT / "blog.html"


def fetch(src):
    if src:
        return Path(src).read_bytes()
    req = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def summary(desc):
    t = re.sub(r"<[^>]+>", " ", desc or "")
    t = html.unescape(t)
    t = re.sub(r"\s+", " ", t).replace(".......", "").strip()
    # 첫 문장(마침표로 끝나는 곳)까지, 너무 길면 자른다.
    m = re.search(r"^(.{40,160}?[다요]\.)\s", t + " ")
    s = m.group(1) if m else t[:120].rstrip() + "…"
    return s


def parse(raw):
    root = ET.fromstring(raw)
    posts = []
    for it in root.iter("item"):
        guid = (it.findtext("guid") or "").strip()
        m = re.search(r"blog\.naver\.com/sdlegal/(\d+)", guid or it.findtext("link") or "")
        if not m:
            continue
        d = parsedate_to_datetime(it.findtext("pubDate"))
        posts.append({
            "id": m.group(1),
            "url": f"https://blog.naver.com/sdlegal/{m.group(1)}",
            "title": (it.findtext("title") or "").strip(),
            "category": (it.findtext("category") or "").strip(),
            "date": d.strftime("%Y-%m-%d"),
            "summary": summary(it.findtext("description")),
        })
    return posts


def merge(new):
    old = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
    by = {p["id"]: p for p in old}
    for p in new:
        by[p["id"]] = p  # 제목·요약을 고친 글은 새 값으로
    return sorted(by.values(), key=lambda p: (p["date"], p["id"]), reverse=True)


def dot(d):
    y, m, dd = d.split("-")
    return f"{y}. {int(m)}. {int(dd)}."


def render(posts):
    e = html.escape
    cats = []
    for p in posts:
        if p["category"] and p["category"] not in cats:
            cats.append(p["category"])
    items = "\n".join(
        f'<a href="{e(p["url"])}" target="_blank" rel="noopener"><small>{e(p["category"])} · {dot(p["date"])}</small>'
        f'<b>{e(p["title"])}</b><span>{e(p["summary"])}</span></a>'
        for p in posts
    )
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "법률노트 글 목록",
        "url": "https://sdlaw.kr/blog.html",
        "isPartOf": {"@id": "https://sdlaw.kr/#org"},
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": p["url"], "name": p["title"]}
                for i, p in enumerate(posts)
            ],
        },
    }
    desc = "이수담 변호사가 네이버 블로그 '이수담 변호사의 법률노트'에 쓴 글 목록입니다. " + ", ".join(cats) + " 분야의 사례와 생활법률 문답을 모았습니다."
    tpl = (ROOT / "scripts" / "blog_template.html").read_text(encoding="utf-8")
    return (tpl.replace("{{DESC}}", e(desc))
               .replace("{{COUNT}}", str(len(posts)))
               .replace("{{UPDATED}}", dot(posts[0]["date"]) if posts else "")
               .replace("{{ITEMS}}", items)
               .replace("{{LD}}", json.dumps(ld, ensure_ascii=False)))


def main():
    raw = fetch(sys.argv[1] if len(sys.argv) > 1 else None)
    posts = merge(parse(raw))
    DATA.write_text(json.dumps(posts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    OUT.write_text(render(posts), encoding="utf-8")
    print(f"{len(posts)}개 글, 최신 {posts[0]['date'] if posts else '-'}")


if __name__ == "__main__":
    main()
