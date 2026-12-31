#!/usr/bin/env python3
"""Durable injections for siyaochen.com built output.

The site-repo only contains Astro build output, not Astro source.
Re-running this after a rebuild re-applies:
  1. New project cards on /projects/ (props data) and /zh/projects/ (static list)
  2. Latest updates list on /blog/ and /zh/blog/
  3. Project detail redirect pages for the new projects
Idempotent: safe to run repeatedly. Usage: python inject-site-updates.py [repo_root]
"""
import html, json, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()

PROJECTS_EN = [
    {"slug": "uncle-finds", "title": "Uncle Finds · 缺德舅宝典",
     "summary": "A Trader Joe's guide on the web: what to buy, how to cook it, grocery lists and receipts. Live at unclefinds.com.",
     "date": "2026-12-29T00:00:00.000Z", "tags": ["Web", "Product", "Building in Public"],
     "body": "\nA Trader Joe's guide on the web: what to buy, how to cook it, grocery lists and receipts.\n\nLive at unclefinds.com.\n",
     "redirect": "https://unclefinds.com"},
    {"slug": "intensive-reader", "title": "intensive-reader",
     "summary": "Open-source intensive reading for English books: chunked text, layered explanations, clean re-reads. Built the day I saw a paid version.",
     "date": "2026-12-31T00:00:00.000Z", "tags": ["Open Source", "AI", "Reading"],
     "body": "\nOpen-source intensive reading for English books: chunked text, layered explanations, clean re-reads.\n\nBuilt the day I saw a paid version.\n",
     "redirect": "/blog/intensive-reader/"},
    {"slug": "free-perks-radar", "title": "free-perks-radar",
     "summary": "Free tiers and perks graded by whether I actually claimed them, with the traps written down.",
     "date": "2026-12-31T00:00:00.000Z", "tags": ["Open Source", "Free Tiers"],
     "body": "\nFree tiers and perks graded by whether I actually claimed them, with the traps written down.\n",
     "redirect": "/blog/free-perks-radar/"},
]
PROJECTS_ZH = [
    {"href": "https://unclefinds.com", "date": "2026-12-29", "title": "缺德舅宝典 · Uncle Finds",
     "summary": "Trader Joe's 指南 Web 版：买什么、怎么吃，购物清单和小票。已上线 unclefinds.com。"},
    {"href": "/zh/blog/intensive-reader/", "date": "2026-12-31", "title": "intensive-reader",
     "summary": "英文原著精读开源版：切块、三层讲解、段末干净重读。看到付费版当天做的。"},
    {"href": "/zh/blog/free-perks-radar/", "date": "2026-12-31", "title": "free-perks-radar",
     "summary": "免费额度和羊毛按我是否真领到分级，坑都写明。"},
]
UPDATES_EN = [
    ("/blog/intensive-reader/", "I rebuilt a paid reading skill as open source", "Dec 31, 2026"),
    ("/blog/free-perks-radar/", "Free tiers, graded by whether I actually claimed them", "Dec 31, 2026"),
    ("/blog/links-in-post-story/", "Wrote up the Links in Post story", "Dec 31, 2026"),
    ("/blog/outing-guide/", "Outing guides as data, not chat logs", "Dec 29, 2026"),
]
UPDATES_ZH = [
    ("/zh/blog/intensive-reader/", "付费精读 skill，我当天做了个开源版", "2026-12-31"),
    ("/zh/blog/free-perks-radar/", "真羊毛分级：只写我真领到的", "2026-12-31"),
    ("/zh/blog/links-in-post-story/", "把 Links in Post 的故事写完整了", "2026-12-31"),
    ("/zh/blog/outing-guide/", "出游攻略做成数据，不做聊天记录", "2026-12-29"),
]

def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f: return f.read()
def write(p, s):
    full = os.path.join(ROOT, p); os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="") as f: f.write(s)

def entry_json(p):
    e = {"id": [0, p["slug"] + "/index.md"], "slug": [0, p["slug"]], "body": [0, p["body"]],
         "collection": [0, "projects"],
         "data": [0, {"title": [0, p["title"]], "summary": [0, p["summary"]],
                      "date": [3, p["date"]], "tags": [1, [[0, t] for t in p["tags"]]],
                      "draft": [0, False]}],
         "render": [0, None]}
    return "[0," + json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "]"

# 1. EN /projects/ props
h = read("projects/index.html")
if "uncle-finds/index.md" not in h:
    anchor = "&quot;data&quot;:[1,[[0,{&quot;id&quot;:[0,&quot;links-in-post/index.md&quot;]"
    assert anchor in h, "EN projects anchor missing"
    inject = ",".join(html.escape(entry_json(p), quote=True) for p in PROJECTS_EN) + ","
    h = h.replace("&quot;data&quot;:[1,[", "&quot;data&quot;:[1,[" + inject, 1)
    # add new tags
    new_tags = sorted({t for p in PROJECTS_EN for t in p["tags"]})
    for t in new_tags:
        if f"&quot;{t}&quot;" not in h.split("&quot;data&quot;")[0]:
            h = h.replace("&quot;tags&quot;:[1,[", f"&quot;tags&quot;:[1,[[0,&quot;{t}&quot;],", 1)
    write("projects/index.html", h); print("EN projects injected")
else:
    print("EN projects already present")

# detail redirect pages
for p in PROJECTS_EN:
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>{html.escape(p['title'])} | Siyao Chen</title>
<meta http-equiv="refresh" content="0; url={p['redirect']}">
<link rel="canonical" href="{p['redirect']}"></head>
<body><p>{html.escape(p['summary'])}</p><p><a href="{p['redirect']}">Continue</a></p></body></html>
"""
    write(f"projects/{p['slug']}/index.html", page)

# 2. ZH /zh/projects/ static cards before Links in Post
h = read("zh/projects/index.html")
if "unclefinds.com" not in h:
    cards = "".join(
        f'<li> <a href="{c["href"]}" class="group p-4 gap-3 flex items-center border rounded-lg hover:bg-black/5 hover:dark:bg-white/10 border-black/15 dark:border-white/20 transition-colors duration-300 ease-in-out"> <div class="w-full group-hover:text-black group-hover:dark:text-white blend"> <div class="text-sm uppercase">{c["date"]}</div> <div class="font-semibold mt-3 text-black dark:text-white line-clamp-2">{c["title"]}</div> <div class="text-sm line-clamp-2">{c["summary"]}</div> </div> </a></li> '
        for c in PROJECTS_ZH)
    anchor = '<li> <a href="/zh/projects/links-in-post"'
    assert anchor in h, "ZH projects anchor missing"
    h = h.replace(anchor, cards + anchor, 1)
    write("zh/projects/index.html", h); print("ZH projects injected")
else:
    print("ZH projects already present")

# 3. Blog Latest updates (replace existing section or insert after Writing heading block)
def updates_section(title, items):
    lis = "".join(f'<li><a href="{u}">{t}</a> · {d}</li>' for u, t, d in items)
    return (f'<div class="pb-2"><div class="w-full h-full mx-auto px-5 max-w-screen-md">'
            f'<section class="latest-updates" style="margin:8px 0 4px">'
            f'<h2 style="font-size:1.25rem;font-weight:600;margin:0 0 12px">{title}</h2>'
            f'<ul style="list-style:none;padding:0;margin:0;display:grid;gap:10px;line-height:1.5">{lis}</ul>'
            f'</section></div></div>')

for path, title, items in [("blog/index.html", "Latest updates", UPDATES_EN),
                           ("zh/blog/index.html", "最新动态", UPDATES_ZH)]:
    h = read(path); sec = updates_section(title, items)
    h2, n = re.subn(r'<div class="pb-2"><div class="w-full h-full mx-auto px-5 max-w-screen-md"><section class="latest-updates".*?</section></div></div>',
                    sec, h, count=1, flags=re.S)
    if n == 0:
        # insert after the pt-36 heading block close: first </div> </div> after <main>
        m = re.search(r'(<main>.*?</div> </div>)', h, flags=re.S)
        assert m, f"{path} heading anchor missing"
        h2 = h[:m.end(1)] + " " + sec + h[m.end(1):]
    write(path, h2); print(path, "latest updates ok")
print("done")
