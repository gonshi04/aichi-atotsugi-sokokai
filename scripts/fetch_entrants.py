#!/usr/bin/env python3
"""アトツギ甲子園 公式サイトのエントリー者一覧から、指定都道府県の出場者情報を取得して JSON に保存する。
使い方: python3 fetch_entrants.py [出力先.json] [都道府県(既定: 愛知)]
"""
import html, json, os, re, sys, time, urllib.request, datetime

BASE = "https://atotsugi-koshien.go.jp/entrant"
UA = "Mozilla/5.0 (compatible; event-site-updater/1.0)"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")

def clean(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def parse(page):
    out = []
    for li in re.findall(r'(?s)<li class="c-article__item">(.*?)</li>', page):
        pref = re.search(r'c-article__badge[^"]*">([^<]+)<', li)
        title = re.search(r'(?s)<h4 class="c-article__text[^"]*">(.*?)</h4>', li)
        info = re.search(r'(?s)c-article__info">\s*<span[^>]*>(.*?)</span>\s*<span[^>]*>(?:<span[^>]*>.*?</span>)?(.*?)</span>', li)
        excerpt = re.search(r'(?s)c-article__excerpt">(.*?)</span>', li)
        img = re.search(r'<img src="([^"]+)"', li)
        link = re.search(r'href="(https://atotsugi-koshien\.go\.jp/entrant/entrant-\d+/)"', li)
        good = re.search(r'c-goodCount"[^>]*>(\d+)<', li)
        if not (pref and title and link):
            continue
        out.append({
            "prefecture": clean(pref.group(1)),
            "theme": clean(title.group(1)),
            "name": clean(info.group(1)) if info else "",
            "company": clean(info.group(2)) if info else "",
            "excerpt": clean(excerpt.group(1)) if excerpt else "",
            "image": img.group(1) if img else "",
            "url": link.group(1),
            "cheers": int(good.group(1)) if good else 0,
        })
    return out

def main():
    dest = sys.argv[1] if len(sys.argv) > 1 else "entrants.json"
    pref = sys.argv[2] if len(sys.argv) > 2 else "愛知"
    first = get(BASE + "/")
    pages = {int(n) for n in re.findall(r'/entrant/page/(\d+)/', first)}
    allrows = parse(first)
    for n in sorted(pages):
        if n == 1:
            continue
        time.sleep(1)
        allrows += parse(get(f"{BASE}/page/{n}/"))
    seen, rows = set(), []
    for r in allrows:
        if r["prefecture"] == pref and r["url"] not in seen:
            seen.add(r["url"]); rows.append(r)
    photo_dir = os.path.join(os.path.dirname(os.path.abspath(dest)), "photos")
    os.makedirs(photo_dir, exist_ok=True)
    for r in rows:  # 詳細ページから本文全文と写真を取得
        time.sleep(1)
        try:
            d = get(r["url"])
        except Exception as e:
            print("detail failed", r["url"], e); continue
        body = re.search(r'(?s)<p class="c-card__excerpt[^"]*">(.*?)</p>', d)
        if body:
            txt = re.sub(r"(?i)<br\s*/?>", "\n", body.group(1))
            r["message"] = "\n".join(l.strip() for l in clean(txt).splitlines() if l.strip())
        thumb = re.search(r'(?s)c-card__thumb.*?<img src="([^"]+)"', d)
        if thumb and "/uploads/" in thumb.group(1):
            pid = re.search(r"entrant-(\d+)", r["url"]).group(1)
            fn = f"entrant-{pid}" + (os.path.splitext(thumb.group(1))[1].lower() or ".jpg")
            req = urllib.request.Request(thumb.group(1), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp, open(os.path.join(photo_dir, fn), "wb") as f:
                f.write(resp.read())
            r["photo"] = "photos/" + fn
    total = re.search(r'エントリー者数\s*(?:<[^>]+>\s*)*\(([^)]+)現在\)', first)
    data = {
        "source": BASE + "/",
        "fetched_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="minutes"),
        "prefecture": pref,
        "status_note": "エントリー者（地方大会出場者は公式発表後に反映）",
        "count": len(rows),
        "entrants": rows,
    }
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"{pref}: {len(rows)}名 / 全体{len(allrows)}件 / pages={sorted(pages) or [1]} -> {dest}")

if __name__ == "__main__":
    main()
