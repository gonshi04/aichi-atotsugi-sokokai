#!/usr/bin/env python3
"""src/template.html に出場者・審査員データ（写真は埋め込み）と申込先URLを差し込み、site/index.html を生成する。
使い方: python3 scripts/build.py [申込先URL(Google Apps Script ウェブアプリ)]
- 出場者: data/finalists.json の names に載っている人だけを data/entrants.json から掲載（空なら「発表後に掲載」）
- 審査員: data/judges.json
- 申込先URLは引数か config.json の "form_endpoint"。空ならプレビュー版（送信しない）。
"""
import base64, io, json, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

def load(name):
    return json.load(open(os.path.join(DATA, name), encoding="utf-8"))

def photo_uri(rel, crop=None, size=480):
    if not rel:
        return ""
    path = os.path.join(DATA, rel)
    if not os.path.exists(path):
        return ""
    im = Image.open(path).convert("RGB")
    if crop:
        x, y, s = crop
        im = im.crop((x, y, min(im.width, x + s), min(im.height, y + s)))
    else:  # 中央・上寄せで正方形に
        s = min(im.size)
        x = (im.width - s) // 2
        im = im.crop((x, 0, x + s, s))
    im = im.resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=78, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def norm(n):
    return "".join(n.split())

def main():
    cfg_path = os.path.join(ROOT, "config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8")) if os.path.exists(cfg_path) else {}
    endpoint = sys.argv[1] if len(sys.argv) > 1 else cfg.get("form_endpoint", "")

    entrants = load("entrants.json")
    wanted = [norm(n) for n in load("finalists.json").get("names", [])]
    by_name = {norm(e["name"]): e for e in entrants.get("entrants", [])}
    finalists, missing = [], []
    for n in wanted:
        e = by_name.get(n)
        if not e:
            missing.append(n); continue
        finalists.append({**e, "photo": photo_uri(e.get("photo")), "photo_credit": "アトツギ甲子園 公式サイト" if e.get("photo") else ""})
    judges = [{**j, "photo": photo_uri(j.get("photo"), j.get("crop"))} for j in load("judges.json")["judges"]]

    payload = {"fetched_at": entrants.get("fetched_at"), "finalists": finalists, "judges": judges}
    js = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    tpl = open(os.path.join(ROOT, "src", "template.html"), encoding="utf-8").read()
    out = tpl.replace("/*ENTRANTS_JSON*/", js).replace("/*FORM_ENDPOINT*/", endpoint.replace('"', ""))
    for d in ("site", "docs"):  # docs/ は GitHub Pages の公開フォルダ
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
        open(os.path.join(ROOT, d, "index.html"), "w", encoding="utf-8").write(out)
    open(os.path.join(ROOT, "docs", ".nojekyll"), "w").close()
    dest = os.path.join(ROOT, "docs", "index.html")
    print(f"built {dest} ({len(out)//1024} KB) finalists={len(finalists)} judges={len(judges)} "
          f"endpoint={'set' if endpoint else 'preview'}" + (f" 未掲載(公式一覧に見つからない)={missing}" if missing else ""))

if __name__ == "__main__":
    main()
