#!/usr/bin/env python3
"""Generate model-specific SEO pages from specs.json.

Published 2026-12-15 at https://jocastaops-del.github.io/label-tool/ ;
that is the default base URL. Override with SITE_BASE_URL only for a
different deployment target.
"""
from __future__ import annotations

import html
import json
import os
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "specs.json").read_text(encoding="utf-8"))
SPECS = DATA["specs"]
BASE_URL = os.environ.get("SITE_BASE_URL", "https://jocastaops-del.github.io/label-tool/").rstrip("/") + "/"
USE_NAMES = {
    "address": "宛名",
    "product": "商品",
    "shelf": "棚札",
    "barcode": "バーコード",
    "file": "ファイル",
}
MATERIAL_NAMES = {"paper": "紙"}

CSS = """
:root{--ink:#17202a;--muted:#667085;--line:#d8dee8;--accent:#155eef;--soft:#eef4ff;--bg:#f7f8fa}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;color:var(--ink);background:var(--bg);line-height:1.7}
header,footer{background:#fff;border-bottom:1px solid var(--line)}header div,footer div,main{max-width:960px;margin:auto;padding:20px}
footer{border-top:1px solid var(--line);border-bottom:0;color:var(--muted);font-size:14px}
h1{font-size:30px;line-height:1.35;margin:8px 0 12px}h2{margin-top:34px}a{color:var(--accent)}
.breadcrumb,.lead,.small{color:var(--muted)}.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px;margin:20px 0}
table{width:100%;border-collapse:collapse;background:#fff}th,td{border:1px solid var(--line);padding:10px;text-align:left}th{background:var(--soft);width:34%}
.cta{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:700;border-radius:9px;padding:11px 16px;margin:8px 0}
.notice{background:#fff8e6;border:1px solid #f0d48a;border-radius:10px;padding:13px}
.related{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;padding:0;list-style:none}
.related a{display:block;height:100%;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;text-decoration:none}
.related span{display:block;color:var(--muted);font-size:14px}.spec-list{padding-left:1.4em}
@media(max-width:640px){h1{font-size:24px}header div,footer div,main{padding:16px}th{width:42%}}
""".strip()


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def slug(spec: dict) -> str:
    return spec["id"].replace("plus-", "plus-")


def faces(spec: dict) -> int:
    return spec["cols"] * spec["rows"]


def uses(spec: dict) -> str:
    return "・".join(USE_NAMES.get(use, use) for use in spec["uses"])


def page_url(spec: dict) -> str:
    return f"{BASE_URL}labels/{slug(spec)}/"


def related_specs(spec: dict) -> list[dict]:
    def score(other: dict) -> tuple[int, int, str]:
        same_faces = faces(other) == faces(spec)
        shared_uses = len(set(other["uses"]) & set(spec["uses"]))
        size_gap = abs(other["w"] - spec["w"]) + abs(other["h"] - spec["h"])
        return (-(3 if same_faces else 0) - shared_uses, round(size_gap * 10), other["productCode"])

    return sorted((s for s in SPECS if s["id"] != spec["id"]), key=score)[:4]


def source_and_disclaimer(spec: dict) -> str:
    note = f"<p>{esc(spec['note'])}</p>" if spec.get("note") else ""
    return f"""
<section class="card" aria-labelledby="source-heading">
<h2 id="source-heading">出典と免責</h2>
<p>規格値は、{esc(spec['sourceName'])}で{esc(spec['checkedAt'])}に確認した、寸法・面付け・余白・ピッチ等の事実情報です。公式の表や図版は転載していません。</p>
{note}
<ul>
<li><a href="{esc(spec['sourceUrl'])}" rel="noopener noreferrer">出典：プラス公式カタログ「マルチラベル」面付け図</a></li>
<li><a href="{esc(spec['lineupUrl'])}" rel="noopener noreferrer">プラス公式ラインナップ「いつものラベル」</a></li>
</ul>
<p class="notice">仕様変更や品番の取り違えがあり得ます。印刷前に手元の用紙品番とメーカー公式情報を再確認し、倍率100％・実際のサイズで普通紙へテスト印刷してください。メーカー名・品番は用紙選択のための事実表示であり、提携・推奨を意味しません。本ツールは試作品であり、規格の正確性を保証するものではありません。</p>
</section>"""


def spec_page(spec: dict) -> str:
    code = spec["productCode"]
    count = faces(spec)
    title = f"PLUS {code} ラベル印刷｜A4 {count}面 {spec['w']}×{spec['h']}mmの配置"
    description = (
        f"PLUS {code}（A4 {count}面、{spec['cols']}列×{spec['rows']}行、"
        f"ラベル{spec['w']}×{spec['h']}mm）の余白・ピッチと、配置プレビュー・印刷手順。"
        f"{uses(spec)}ラベル向け。出典確認日{spec['checkedAt']}。"
    )
    canonical = page_url(spec)
    related = "\n".join(
        f'<li><a href="../{slug(other)}/"><strong>PLUS {esc(other["productCode"])}｜A4 {faces(other)}面</strong>'
        f'<span>{other["w"]}×{other["h"]}mm／{esc(uses(other))}</span></a></li>'
        for other in related_specs(spec)
    )
    structured = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title,
        "description": description,
        "url": canonical,
        "inLanguage": "ja",
        "dateModified": spec["checkedAt"],
        "about": {
            "@type": "Thing",
            "name": f"PLUS {code} A4 {count}面ラベル用紙",
            "identifier": code,
        },
        "isPartOf": {"@type": "WebSite", "name": "ラベル規格ナビ（試作品）", "url": BASE_URL},
    }
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | ラベル規格ナビ</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(structured, ensure_ascii=False)}</script>
</head>
<body>
<header><div><a href="../../">ラベル規格ナビ（試作品）</a>　<a href="../">型番一覧</a></div></header>
<main>
<nav class="breadcrumb" aria-label="パンくず"><a href="../../">トップ</a> ＞ <a href="../">型番一覧</a> ＞ PLUS {esc(code)}</nav>
<h1>PLUS {esc(code)} ラベル印刷<br>A4 {count}面 {spec['w']}×{spec['h']}mm</h1>
<p class="lead">{esc(uses(spec))}用途の{esc(MATERIAL_NAMES.get(spec['material'], spec['material']))}ラベル用紙です。面付け・余白・ピッチを確認し、配置ツールで文字を入れて印刷／PDF保存できます。</p>
<p><a class="cta" href="../../?spec={esc(spec['id'])}">この規格で配置プレビューを開く</a></p>

<section aria-labelledby="spec-heading">
<h2 id="spec-heading">規格</h2>
<table>
<tr><th>品番</th><td>PLUS {esc(code)}</td></tr>
<tr><th>面付け</th><td>A4 {count}面（{spec['cols']}列×{spec['rows']}行）</td></tr>
<tr><th>ラベル寸法</th><td>{spec['w']}×{spec['h']}mm</td></tr>
<tr><th>余白</th><td>上{spec['mt']}mm／左{spec['ml']}mm</td></tr>
<tr><th>ピッチ</th><td>横{spec['px']}mm／縦{spec['py']}mm</td></tr>
<tr><th>主な用途</th><td>{esc(uses(spec))}</td></tr>
<tr><th>素材</th><td>{esc(MATERIAL_NAMES.get(spec['material'], spec['material']))}</td></tr>
<tr><th>出典確認日</th><td>{esc(spec['checkedAt'])}</td></tr>
</table>
</section>

<section aria-labelledby="how-heading">
<h2 id="how-heading">印刷手順</h2>
<ol>
<li>配置プレビューでPLUS {esc(code)}が選択されていることを確認します。</li>
<li>全面同じ文字、連番、CSV／改行貼り付けのいずれかで内容を入力します。</li>
<li>枠線を表示したまま、倍率100％・実際のサイズで普通紙へテスト印刷します。</li>
<li>実物用紙と重ねて位置を確認し、必要なら印刷開始位置や文字サイズを調整します。</li>
<li>位置が合ったらラベル用紙へ印刷するか、PDFとして保存します。</li>
</ol>
<p><a class="cta" href="../../?spec={esc(spec['id'])}">PLUS {esc(code)}の配置ツールへ</a></p>
</section>

{source_and_disclaimer(spec)}

<section aria-labelledby="related-heading">
<h2 id="related-heading">近い規格・同じ用途の型番</h2>
<ul class="related">
{related}
</ul>
<p><a href="../">全12規格の型番一覧へ戻る</a></p>
</section>
</main>
<footer><div>ラベル規格ナビ（試作品）。入力内容はブラウザ外へ送信されません。</div></footer>
</body>
</html>
"""


def hub_page() -> str:
    canonical = f"{BASE_URL}labels/"
    items = "\n".join(
        f'<li><a href="{slug(spec)}/">PLUS {esc(spec["productCode"])}｜A4 {faces(spec)}面 '
        f'{spec["w"]}×{spec["h"]}mm</a> <span class="small">{esc(uses(spec))}／出典確認日{esc(spec["checkedAt"])}</span></li>'
        for spec in SPECS
    )
    description = "PLUS A4ラベル用紙12規格の型番別ページ一覧。面付け、ラベル寸法、余白、ピッチ、出典、配置プレビューへのリンクをまとめています。"
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PLUSラベル用紙 型番一覧｜A4 2〜44面 | ラベル規格ナビ</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="website">
<meta property="og:title" content="PLUSラベル用紙 型番一覧｜A4 2〜44面">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<style>{CSS}</style>
</head>
<body>
<header><div><a href="../">ラベル規格ナビ（試作品）</a></div></header>
<main>
<nav class="breadcrumb" aria-label="パンくず"><a href="../">トップ</a> ＞ 型番一覧</nav>
<h1>PLUSラベル用紙 型番一覧</h1>
<p class="lead">出典確認済みのA4ラベル用紙12規格です。型番を選ぶと、面付け・寸法・余白・ピッチと配置プレビューへのリンクを確認できます。</p>
<p><a class="cta" href="../">規格検索・配置ツールを開く</a>　<a href="../faq/">印刷ずれ・型番選びFAQ</a></p>
<section class="card">
<h2>全12規格</h2>
<ol class="spec-list">
{items}
</ol>
</section>
<section class="card">
<h2>出典と免責</h2>
<p>規格値はプラス公式カタログ「マルチラベル」面付け図と公式ラインナップで2026-12-15に確認した事実情報です。公式の表や図版は転載していません。</p>
<p class="notice">仕様変更の可能性があるため、印刷前に手元の用紙品番とメーカー公式情報を再確認し、倍率100％で普通紙へテスト印刷してください。メーカー名・品番は事実表示であり、提携・推奨を意味しません。本ツールは試作品であり、規格の正確性を保証するものではありません。</p>
</section>
</main>
<footer><div>ラベル規格ナビ（試作品）。</div></footer>
</body>
</html>
"""


def faq_page() -> str:
    """Troubleshooting / model-selection FAQ, converted from the P-010 Poe bot draft.

    Facts (faces, sizes, margins) are derived from specs.json only; no new
    spec values are introduced here.
    """
    canonical = f"{BASE_URL}faq/"
    by_faces: dict[int, list[dict]] = {}
    for spec in SPECS:
        by_faces.setdefault(faces(spec), []).append(spec)
    confusion = []
    for count in sorted(by_faces):
        group = by_faces[count]
        if len(group) < 2:
            continue
        parts = "／".join(
            f'{esc(g["productCode"])}（{g["w"]}×{g["h"]}mm、上{g["mt"]}・左{g["ml"]}mm）'
            for g in group
        )
        links = "　".join(
            f'<a href="../labels/{slug(g)}/">{esc(g["productCode"])}の規格ページ</a>' for g in group
        )
        confusion.append(f"<li><strong>{count}面は{len(group)}種あります。</strong>{parts}。面数だけでなくラベル幅と左余白で区別してください。<br>{links}</li>")
    confusion_html = "\n".join(confusion)
    qa = [
        ("ラベル印刷がずれます。何から確認すればいいですか？",
         "順番に切り分けてください。(1)印刷倍率は100％（実際のサイズ）か。「用紙に合わせる」になっていると全体が縮みます。(2)用紙の向きと給紙方向は合っているか。(3)いきなりラベル用紙へ印刷せず、普通紙へテスト印刷して実物と重ねたか。(4)それでも一定方向にずれる場合はプリンタの給紙ずれの可能性があるため、配置ツールの印刷開始位置で少しずつ補正してください。実機での位置は保証できないため、必ずテスト印刷で確認してください。"),
        ("同じ面数なのに型番が複数あります。どれを選べばいいですか？",
         "面数だけでは決まりません。ラベル寸法（幅×高さ）と上・左余白が違う型番が同じ面数で存在します。下の「混同しやすい組」で手元の用紙パッケージの寸法と照らし、一致する型番を選んでください。"),
        ("使いたい型番が一覧にありません。",
         "このツールは出典確認済みの12規格だけを扱い、未収録の型番を推測で案内しません。パッケージに記載の面数・ラベル寸法・余白を読み取り、メーカー公式ページで確認してください。寸法が近い規格を代用すると印刷位置がずれることがあります。"),
        ("宛名リストなどの個人情報は送信されますか？",
         "配置ツールへの入力内容はブラウザ外へ送信されません。ただし、住所や氏名のリストを他のサービスやチャットへ貼り付けるのは避けてください。"),
        ("メーカーの公式ツールですか？",
         "いいえ。メーカー名・品番は用紙選択のための事実表示であり、提携・推奨を意味しません。規格値は2026-12-15に公式公開情報で確認したものですが、仕様変更の可能性があるため印刷前に公式情報を再確認してください。"),
    ]
    qa_html = "\n".join(
        f'<section class="card"><h2>{esc(q)}</h2><p>{esc(a)}</p></section>' for q, a in qa
    )
    structured = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa
        ],
    }
    description = "A4ラベルシートの印刷ずれの切り分け、同じ面数で寸法が違う型番（12面・18面・24面）の区別、未収録型番の確認方法をまとめたFAQ。"
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ラベル印刷のずれ・型番選びFAQ | ラベル規格ナビ</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="article">
<meta property="og:title" content="ラベル印刷のずれ・型番選びFAQ">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(structured, ensure_ascii=False)}</script>
</head>
<body>
<header><div><a href="../">ラベル規格ナビ（試作品）</a>　<a href="../labels/">型番一覧</a></div></header>
<main>
<nav class="breadcrumb" aria-label="パンくず"><a href="../">トップ</a> ＞ FAQ</nav>
<h1>ラベル印刷のずれ・型番選びFAQ</h1>
<p class="lead">出典確認済み12規格（2026-12-15確認）をもとに、印刷ずれの切り分けと型番の区別方法をまとめました。</p>
<p><a class="cta" href="../">規格検索・配置ツールを開く</a></p>
{qa_html}
<section class="card">
<h2>混同しやすい組（同じ面数・違う寸法）</h2>
<ul>
{confusion_html}
</ul>
</section>
<section class="card">
<h2>出典と免責</h2>
<p>規格値はプラス公式カタログ「マルチラベル」面付け図と公式ラインナップで2026-12-15に確認した事実情報です。公式の表や図版は転載していません。</p>
<p class="notice">仕様変更の可能性があるため、印刷前に手元の用紙品番とメーカー公式情報を再確認し、倍率100％で普通紙へテスト印刷してください。メーカー名・品番は事実表示であり、提携・推奨を意味しません。本ツールは試作品であり、規格の正確性を保証するものではありません。</p>
</section>
</main>
<footer><div>ラベル規格ナビ（試作品）。入力内容はブラウザ外へ送信されません。</div></footer>
</body>
</html>
"""


def sitemap() -> str:
    urls = [(BASE_URL, "1.0"), (f"{BASE_URL}labels/", "0.9"), (f"{BASE_URL}faq/", "0.8")]
    urls.extend((page_url(spec), "0.8") for spec in SPECS)
    entries = "\n".join(
        "  <url>\n"
        f"    <loc>{xml_escape(url)}</loc>\n"
        f"    <lastmod>{DATA['checkedAt']}</lastmod>\n"
        f"    <priority>{priority}</priority>\n"
        "  </url>"
        for url, priority in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def main() -> None:
    labels_dir = ROOT / "labels"
    labels_dir.mkdir(exist_ok=True)
    (labels_dir / "index.html").write_text(hub_page(), encoding="utf-8")
    for spec in SPECS:
        page_dir = labels_dir / slug(spec)
        page_dir.mkdir(parents=True, exist_ok=True)
        (page_dir / "index.html").write_text(spec_page(spec), encoding="utf-8")
    faq_dir = ROOT / "faq"
    faq_dir.mkdir(exist_ok=True)
    (faq_dir / "index.html").write_text(faq_page(), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print(f"Generated hub + {len(SPECS)} model pages + FAQ + sitemap.xml (base: {BASE_URL})")


if __name__ == "__main__":
    main()
