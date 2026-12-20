"""作品データと記事からサイト一式を生成する。

使い方: python3 src/build.py  （リポジトリのルートに index.html などを書き出す）
"""
import html
import re
import json
import os
import shutil
import sys
from urllib.parse import quote

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
sys.path.insert(0, SRC)

from titles_a import TITLES_A  # noqa: E402
from titles_b import TITLES_B  # noqa: E402
from titles_c import TITLES_C  # noqa: E402
from articles import ARTICLES  # noqa: E402
from importance import IMPORTANCE, MUST_LINE  # noqa: E402
import ads  # noqa: E402
from official import OFFICIAL  # noqa: E402
from urllib.parse import quote as _q  # noqa: E402
from trailers import TRAILERS, TRAILERS_JA, doomsday_videos_html  # noqa: E402
import film_guides  # noqa: E402
from film_guides import GUIDES as FILM_GUIDES, NO_STORY  # noqa: E402

BASE_URL = "https://mocchima.com/doomsday-guide/"
UPDATED = "2026-12-21"
SITE_NAME = "ドゥームズデイ予習ガイド"

# Google Search Console の「HTMLタグ」で確認するときの content の値（例: "abc123..."）
GOOGLE_SITE_VERIFICATION = "qCmKqyCaXzHH3V_hEqM1lhQKy9os6X5RIR2zZmw4fZc"

# Google アナリティクスの測定ID（全サイト共通）と、アクセス解析・広告について説明するページ
GA_MEASUREMENT_ID = "G-KDFL8GPPRZ"
PRIVACY_URL = "https://mocchima.com/privacy.html"

TITLES = TITLES_A + TITLES_B + TITLES_C
for i, t in enumerate(TITLES, 1):
    t["order"] = i
    t["imp"] = IMPORTANCE[t["slug"]]
    t["goal"] = t["imp"] == "goal"
    t["must"] = isinstance(t["imp"], int) and t["imp"] >= MUST_LINE


def imp_class(t):
    imp = t["imp"]
    if t["goal"]:
        return "goal"
    if not isinstance(imp, int):
        return "ref"
    return "p10" if imp >= 10 else "p8" if imp >= 8 else "p5" if imp >= MUST_LINE else "p0"


def imp_text(t):
    if t["goal"]:
        return "目的の作品"
    return f"重要度 {t['imp']}/10" if isinstance(t["imp"], int) else t["imp"]

CAT_LABEL = {"xmen": "X-MEN", "infinity": "インフィニティ・サーガ", "nextgen": "次世代ヒーロー",
             "multiverse": "マルチバース", "spider": "スパイダーマン関連", "other": "その他", "goal": "目的の作品"}



def trailer_button(t):
    """確認済みの公式予告編があるときだけ、別タブで開くリンクを出す（チャンネル検索のリンクは出さない）"""
    entry = TRAILERS_JA.get(t["slug"]) or TRAILERS.get(t["slug"])
    label = "公式予告編を見る（YouTube）"
    if not entry:
        return ""
    url, channel = entry
    return (f'<p class="trailer"><a class="btn trailer-btn" href="{e(url)}" target="_blank" rel="noopener">{label}</a>'
            f'<span class="trailer-src">{e(channel)}</span></p>')


def ad_buttons(t):
    """作品ごとの広告ボタン（ads.py に値があるものだけ出す）"""
    if t["goal"]:
        return ""
    out = []
    if ads.DISNEY_PLUS and t["slug"] not in ads.NOT_ON_DISNEY_PLUS:
        out.append(f'<a class="btn ad" href="{e(ads.DISNEY_PLUS)}" target="_blank" rel="sponsored noopener">Disney+で観る</a>')
    if ads.AMAZON_TAG:
        url = f'https://www.amazon.co.jp/s?k={quote(t["title"] + " Blu-ray")}&tag={quote(ads.AMAZON_TAG)}'
        out.append(f'<a class="btn ad" href="{e(url)}" target="_blank" rel="sponsored noopener">Amazonで探す</a>')
    if ads.RAKUTEN_TOP:
        out.append(f'<a class="btn ad" href="{e(rakuten_url(t["title"] + " Blu-ray"))}" target="_blank" rel="sponsored noopener">楽天で探す</a>')
    return f'<span class="ad-links">{"".join(out)}<span class="pr">PR</span></span>' if out else ""


def rakuten_url(keyword):
    """もしも経由で楽天の検索結果に飛ぶリンク（どこでもリンクと同じ形式）"""
    inner = f"https://search.rakuten.co.jp/search/mall/{quote(keyword)}/"
    return ads.a8_rakuten(inner)


def amazon_url(key):
    """検索キーワードか "/gp/..." のパスから、タグ付きのAmazonリンクを作る"""
    path = key if key.startswith("/") else f"/s?k={quote(key)}"
    sep = "&" if "?" in path else "?"
    return f"https://www.amazon.co.jp{path}{sep}tag={quote(ads.AMAZON_TAG)}"


def amazon_links(picks):
    return "".join(f'<a class="btn ad" href="{e(amazon_url(key))}" target="_blank" rel="sponsored noopener">{e(label)}</a>'
                   for label, key in picks)


def amazon_picks(heading="予習のおとも"):
    """「予習のおとも」パネル。AMAZON_TAG がないときは出さない"""
    if not ads.AMAZON_TAG:
        return ""
    items = [amazon_links(ads.AMAZON_PICKS)]
    if ads.RAKUTEN_TOP:
        items.append(f'<a class="btn ad" href="{e(ads.RAKUTEN_TOP)}" target="_blank" rel="sponsored noopener">楽天市場でお買い物</a>' + ads.A8_RAKUTEN_PIXEL)
    feat = ""
    if getattr(ads, "FEATURED", None):
        ja, _en, key = ads.FEATURED
        rk = (f'<a class="btn ad" href="{e(rakuten_url(key))}" target="_blank" rel="sponsored noopener">楽天で見る</a>' if ads.RAKUTEN_TOP else "")
        feat = (f'<div class="featured-pick"><p><strong>おすすめ：</strong>{e(ja)}</p><div class="btns">'
                f'<a class="btn ad primary" href="{e(amazon_url(key))}" target="_blank" rel="sponsored noopener">Amazonで見る</a>{rk}</div></div>')
    return f"""<section class="panel">
  <h2>{e(heading)} <span class="pr">PR</span></h2>
  {feat}<div class="btns">{"".join(items)}</div>
</section>
"""


def article_picks(slug):
    picks = ads.ARTICLE_PICKS.get(slug)
    if not (ads.AMAZON_TAG and picks):
        return ""
    return f'<aside class="panel inline-picks"><h2>この記事に関連するアイテム <span class="pr">PR</span></h2><div class="btns">{amazon_links(picks)}</div></aside>'


def site_toc(items, label, current=None):
    """ページ上部の目次（押すとその場所やページへ飛ぶ）。作品ガイドへのリンクを押したときは、閉じている欄を開く"""
    lis = "".join(f'<li><a href="{e(h)}"{' aria-current="page"' if h == current else ""}>{e(t)}</a></li>' for h, t in items)
    return (f'<nav class="site-toc" aria-label="{e(label)}"><ul><li><span class="toc-label">{e(label)}</span></li>{lis}</ul></nav>\n'
            '<script>document.addEventListener("click",function(ev){var a=ev.target.closest&&ev.target.closest(\'a[href="#guides"]\');'
            'if(a){var d=document.getElementById("guides");if(d)d.open=true;}});</script>')


# ページの最初に出す番号つきの目次（運営者の希望、2026-11-02。項目を閉じるボタンはやめた）
def contents_box(items, label="目次"):
    """items: [(リンク先, 見出し)]"""
    lis = "".join(f'<li><a href="{h}"><span class="cb-no">{i:02d}</span><span class="cb-t">{e(t)}</span></a></li>'
                  for i, (h, t) in enumerate(items, 1))
    return f'<nav class="contents-box" aria-label="{e(label)}"><p class="cb-title">{e(label)}</p><ol>{lis}</ol></nav>'


def number_headings(body):
    """記事の h2 に id をつけ、(新しい本文, [(#id, 見出し)]) を返す"""
    items = []
    def rep(m):
        if 'class="pr"' in m.group(1):  # 広告の枠の見出しは目次に入れない
            return m.group(0)
        n = len(items) + 1
        items.append((f"#h{n}", re.sub(r"<[^>]+>", "", m.group(1))))
        return f'<h2 id="h{n}">{m.group(1)}</h2>'
    return re.sub(r"<h2>(.*?)</h2>", rep, body), items


def sticky_bar(prefix=""):
    if not (ads.AMAZON_TAG and ads.STICKY_BAR):
        return ""
    label, key = ads.STICKY_BAR
    return f"""<div class="sticky-ad" id="sticky-ad" hidden>
  <span class="pr">PR</span><a href="{e(amazon_url(key))}" target="_blank" rel="sponsored noopener">{e(label)}</a>
  <button type="button" id="sticky-ad-close" aria-label="広告を閉じる">×</button>
</div>
<script src="{prefix}assets/sticky.js"></script>
"""


def banner(slot):
    code = ads.BANNERS.get(slot, "")
    return f'<aside class="banner" aria-label="広告"><span class="pr">PR</span>{code}</aside>' if code else ""

e = html.escape

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&family=JetBrains+Mono:wght@500&display=swap">')


def jsonld(data):
    """検索エンジン向けの構造化データ"""
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


SITE_NAMES = {"ja": SITE_NAME, "en": "Doomsday Watch Guide"}


def alternates(path):
    """日本語版と英語版の対応ページ（path は日本語版のパス）"""
    return (f'<link rel="alternate" hreflang="ja" href="{BASE_URL}{path}">\n'
            f'<link rel="alternate" hreflang="en" href="{BASE_URL}en/{path}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{BASE_URL}{path}">')


def head(title, desc, path, prefix="", schema=None, lang="ja", og_image=None, site_name=None):
    """path は書き出すページのパス。英語版は "en/" から始まる"""
    url = BASE_URL + path
    ja_path = path[3:] if lang == "en" else path
    verify = f'\n<meta name="google-site-verification" content="{e(GOOGLE_SITE_VERIFICATION)}">' if GOOGLE_SITE_VERIFICATION else ""
    schema_html = "\n" + jsonld(schema) if schema else ""
    analytics = (f'\n<script async src="https://www.googletagmanager.com/gtag/js?id={GA_MEASUREMENT_ID}"></script>\n'
                 f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_MEASUREMENT_ID}');</script>"
                 if GA_MEASUREMENT_ID else "")
    adsense = (f'\n<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ads.ADSENSE_CLIENT}" crossorigin="anonymous"></script>'
               if ads.ADSENSE_CLIENT else "")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><link rel="apple-touch-icon" href="/doomsday-guide/apple-touch-icon.png"><meta name="apple-mobile-web-app-title" content="ドゥームズデイ予習"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><link rel="manifest" href="/doomsday-guide/{"en/" if lang == "en" else ""}manifest.webmanifest"><link rel="icon" type="image/png" href="/doomsday-guide/apple-touch-icon.png">{analytics}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{alternates(ja_path)}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(site_name or SITE_NAMES[lang])}">
<meta property="og:locale" content="{"en_US" if lang == "en" else "ja_JP"}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE_URL}{og_image or "og.png"}">
<meta name="twitter:card" content="summary_large_image">{verify}{schema_html}
{FONTS}
<link rel="stylesheet" href="{prefix}assets/site.css">{adsense}
</head>
<body>
<div class="wrap">
"""


def footer(prefix=""):
    disclosure = '<p>※当サイトはアフィリエイト広告（PR）を利用しています。</p>\n' if ads.enabled() else ""
    if ads.AMAZON_TAG:
        disclosure += '<p>Amazonのアソシエイトとして、当サイトは適格販売により収入を得ています。</p>\n'
    return banner("bottom") + f"""<footer>
{disclosure}<p>キャスト情報はマーベル・スタジオ／ディズニーの公式発表に基づいています（最終確認 {UPDATED}）。噂や報道の段階の情報はその旨を明記しています。重要度は、公開前の公式情報をもとに運営者が決めた目安です。</p>
<p>出典：<a href="https://thewaltdisneycompany.com/news/marvel-studios-avengers-doomsday-cast/" rel="noopener">Marvel Studios Announces 'Avengers: Doomsday' Cast</a>／<a href="https://marvel.disney.co.jp/movie/avengers-doomsday" rel="noopener">『アベンジャーズ／ドゥームズデイ』日本公式サイト</a></p>
<p>アクセス解析（Googleアナリティクス）と広告の仕組みについては<a href="{PRIVACY_URL}">プライバシーポリシー</a>をご覧ください。 <a href="https://mocchima.com/about.html">運営者情報・お問い合わせ</a></p>
<p>当サイトは個人が運営する非公式ファンサイトです。Marvel Studios、The Walt Disney Company、Sony Pictures、20th Century Studios とは関係ありません。作品名・キャラクター名は各権利者の商標です。</p>
<p><a href="{prefix}">トップ</a> ・ <a href="{film_guides.TOP_URL}">作品ガイド（別サイト）</a> ・ <a href="{prefix}articles/cast.html">キャストまとめ</a> ・ <a href="{prefix}articles/x-men.html">X-MEN</a> ・ <a href="{prefix}articles/infinity-saga.html">インフィニティ・サーガ</a> ・ <a href="{prefix}articles/next-generation.html">次世代ヒーロー</a> ・ <a href="{prefix}articles/multiverse.html">マルチバース</a></p>
</footer>
</div>
"""


def story_link(t):
    """作品ガイドの「シーンごとの詳しいあらすじ」ページがある作品だけ、詳しく見るの中にリンクを出す（運営者の希望、2026-11-10）"""
    if t["slug"] not in FILM_GUIDES or t["slug"] in NO_STORY:
        return ""
    g = FILM_GUIDES[t["slug"]][0]
    return (f'<span class="story-links"><a class="story-link" href="{g}story/">くわしいあらすじ（観ながら読める）→</a>'
            f'<a class="story-link" href="{g}">作品ガイド（相関図・用語）→</a></span>')


def relmap_link(t):
    """作品ガイド（別サイト）がある作品だけ、視聴順ガイドからリンクを出す"""
    if t["slug"] not in FILM_GUIDES:
        return ""
    return f'<a class="relmap-link" href="{FILM_GUIDES[t["slug"]][0]}"><span aria-hidden="true">◎</span>作品ガイド（あらすじ・相関図・用語）</a>'


SHARE_TEXTS = {
    "ja": dict(head="このガイドをシェア", x="Xでシェア", line="LINEで送る", copy="リンクをコピー", copied="コピーしました",
               x_short="X", line_short="LINE", copy_short="コピー", copied_short="コピー済み",
               text="『アベンジャーズ／ドゥームズデイ』の前に観る作品が視聴順で分かる予習ガイド", tag="ドゥームズデイ予習"),
    "en": dict(head="Share this guide", x="Share on X", line="Send on LINE", copy="Copy link", copied="Copied",
               x_short="X", line_short="LINE", copy_short="Copy", copied_short="Copied",
               text="Avengers: Doomsday watch guide: what to watch, in story order", tag="AvengersDoomsday"),
}


# アプリ風アイコンの絵（X と LINE のロゴは Simple Icons 13.21.0 の形、リンクの絵は Feather Icons の形）
ICON_X = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg>')
ICON_LINE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M19.365 9.863c.349 0 .63.285.63.631 0 .345-.281.63-.63.63H17.61v1.125h1.755c.349 0 .63.283.63.63 0 .344-.281.629-.63.629h-2.386c-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63h2.386c.346 0 .627.285.627.63 0 .349-.281.63-.63.63H17.61v1.125h1.755zm-3.855 3.016c0 .27-.174.51-.432.596-.064.021-.133.031-.199.031-.211 0-.391-.09-.51-.25l-2.443-3.317v2.94c0 .344-.279.629-.631.629-.346 0-.626-.285-.626-.629V8.108c0-.27.173-.51.43-.595.06-.023.136-.033.194-.033.195 0 .375.104.495.254l2.462 3.33V8.108c0-.345.282-.63.63-.63.345 0 .63.285.63.63v4.771zm-5.741 0c0 .344-.282.629-.631.629-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63.346 0 .628.285.628.63v4.771zm-2.466.629H4.917c-.345 0-.63-.285-.63-.629V8.108c0-.345.285-.63.63-.63.348 0 .63.285.63.63v4.141h1.756c.348 0 .629.283.629.63 0 .344-.282.629-.629.629M24 10.314C24 4.943 18.615.572 12 .572S0 4.943 0 10.314c0 4.811 4.27 8.842 10.035 9.608.391.082.923.258 1.058.59.12.301.079.766.038 1.08l-.164 1.02c-.045.301-.24 1.186 1.049.645 1.291-.539 6.916-4.078 9.436-6.975C23.176 14.393 24 12.458 24 10.314"/></svg>')
ICON_LINK = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
             '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>')


# iPhone の Safari の共有ボタンの絵（四角から上向きの矢印）
ICON_IOS_SHARE = ('<svg class="ios-share" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
                  '<path d="M12 3v12"/><path d="M8 7l4-4 4 4"/><path d="M7 10H5.5A1.5 1.5 0 0 0 4 11.5v8A1.5 1.5 0 0 0 5.5 21h13a1.5 1.5 0 0 0 1.5-1.5v-8A1.5 1.5 0 0 0 18.5 10H17"/></svg>')

HOME_TIP = {
    "ja": dict(head="ホーム画面に追加しよう",
               lead="チェックした作品は、このスマホのブラウザの中に保存されます。iPhone では、1週間ほど開かないとチェックが消えてしまうことがあります。<strong>ホーム画面に追加して、そこから開けば消えにくくなります。</strong>",
               ios="iPhone（Safari）", ios_steps=["画面下の {icon} 共有ボタンを押す", "「ホーム画面に追加」を押す", "右上の「追加」を押す"],
               android="Android（Chrome）", android_steps=["右上の ⋮ を押す", "「ホーム画面に追加」を押す"],
               note="※ ホーム画面のアイコンから開いたときと、Safari などで開いたときでは、チェックは別々に保存されます。追加したら、ホーム画面のアイコンから開いてチェックしてください。"),
    "en": dict(head="Add this guide to your home screen",
               lead="Your checks are saved in this phone's browser. On iPhone, they can be cleared if you do not open the site for about a week. <strong>Add the guide to your home screen and open it from there to keep your checks safe.</strong>",
               ios="iPhone (Safari)", ios_steps=["Tap the {icon} Share button at the bottom", "Tap \"Add to Home Screen\"", "Tap \"Add\" at the top right"],
               android="Android (Chrome)", android_steps=["Tap ⋮ at the top right", "Tap \"Add to Home screen\""],
               note="Note: checks made in the home screen app and in Safari are saved separately. After adding it, open the guide from the home screen icon and check your titles there."),
}


def home_tip(lang="ja"):
    """ホーム画面に追加する案内（ホーム画面から開いているときは app.js が隠す）"""
    tx = HOME_TIP[lang]
    steps = lambda xs: "".join(f"<li>{e(x).replace('{icon}', ICON_IOS_SHARE)}</li>" for x in xs)
    return f"""<section class="panel home-tip" id="home-tip">
  <h2>{e(tx["head"])}</h2>
  <p>{tx["lead"]}</p>
  <div class="home-steps">
    <div><h3>{e(tx["ios"])}</h3><ol>{steps(tx["ios_steps"])}</ol></div>
    <div><h3>{e(tx["android"])}</h3><ol>{steps(tx["android_steps"])}</ol></div>
  </div>
  <p class="home-note">{e(tx["note"])}</p>
</section>"""


def manifest(lang="ja"):
    """ホーム画面に追加したときの設定"""
    start = "/doomsday-guide/" + ("en/" if lang == "en" else "")
    return json.dumps({
        "name": "Doomsday Watch Guide" if lang == "en" else "ドゥームズデイ予習ガイド",
        "short_name": "Doomsday" if lang == "en" else "ドゥームズデイ予習",
        "lang": lang, "start_url": start, "scope": "/doomsday-guide/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": "#0e3b2b",
        "icons": [{"src": f"/doomsday-guide/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)],
    }, ensure_ascii=False, indent=1)


def share_box(lang="ja"):
    """X・LINE・リンクのコピー（外部のスクリプトは読み込まない普通のリンク）"""
    tx = SHARE_TEXTS[lang]
    url = BASE_URL + ("en/" if lang == "en" else "")
    x = f"https://x.com/intent/post?text={_q(tx['text'])}&url={_q(url)}&hashtags={_q(tx['tag'])}"
    line = f"https://social-plugins.line.me/lineit/share?url={_q(url)}"
    return f"""<section class="panel share" id="share">
  <h2>{e(tx["head"])}</h2>
  <div class="app-icons">
    <a class="app" href="{e(x)}" target="_blank" rel="noopener" aria-label="{e(tx["x"])}"><span class="app-icon app-x">{ICON_X}</span><span class="app-label">{e(tx["x_short"])}</span></a>
    <a class="app" href="{e(line)}" target="_blank" rel="noopener" aria-label="{e(tx["line"])}"><span class="app-icon app-line">{ICON_LINE}</span><span class="app-label">{e(tx["line_short"])}</span></a>
    <button class="app" type="button" id="copy-link" data-url="{e(url)}" data-done="{e(tx["copied_short"])}" aria-label="{e(tx["copy"])}"><span class="app-icon app-copy">{ICON_LINK}</span><span class="app-label">{e(tx["copy_short"])}</span></button>
  </div>
</section>"""


def official_badge(t, label="公式15作品"):
    """Disney+（マーベル公式）の15作品に付ける印"""
    if t["slug"] not in OFFICIAL:
        return ""
    return f'<span class="official-badge">{e(label)}</span>'


def row(t, anchor=True):
    """anchor=False のときは id を付けない（同じ作品が2つのリストに出るため）"""
    detail = ""
    if not t["goal"]:
        events = "".join(f"<li>{e(x)}</li>" for x in t["events"])
        detail = f"""
  <details>
    <summary>詳しく見る（あらすじ・関連性・ポストクレジット）</summary>
    <div class="detail">
      <p class="spoiler">※ネタバレを含みます</p>
      <dl>
        <div><dt>あらすじ</dt><dd>{e(t["story"])}{story_link(t)}</dd></div>
        <div><dt>重要な出来事</dt><dd><ul>{events}</ul></dd></div>
        <div><dt>登場人物</dt><dd>{e(t["chars"])}</dd></div>
        <div><dt>他作品との関係</dt><dd>{e(t["links"])}</dd></div>
        <div><dt>ドゥームズデイとの関連性</dt><dd>{e(t["dd"])}</dd></div>
        <div><dt>観るメリット</dt><dd>{e(t["merit"])}</dd></div>
        <div><dt>観なかった場合</dt><dd>{e(t["skip"])}</dd></div>
        <div><dt>ポストクレジット</dt><dd>{e(t["post"])}</dd></div>
      </dl>
      {trailer_button(t)}
      {ad_buttons(t)}
    </div>
  </details>"""
    return f"""<li class="row{' must' if t['must'] else ''}{' goal' if t['goal'] else ''}"{f' id="{t["slug"]}"' if anchor else ''} data-slug="{t["slug"]}" data-order="{t["order"]}">
  <label class="check"><input type="checkbox" data-watch="{t["slug"]}" aria-label="{e(t["title"])}を観た"><span class="box" aria-hidden="true"></span></label>
  <div class="main">
    <span class="meta"><span>視聴順 {t["order"]:02d}</span><span>作中 {e(t["era"])}</span><span>{e(t["year"])}年・{e(t["kind"])}</span></span>
    {official_badge(t)}<h3 class="title">{e(t["title"])}</h3>
    <p class="desc">{e(t["line"])}</p>{(trailer_button(t) + doomsday_videos_html("ja", e)) if t["goal"] else ""}{relmap_link(t)}
  </div>
  <span class="pill {imp_class(t)}">{e(imp_text(t))}</span>{detail}
</li>"""


def build_index():
    must_total = sum(1 for t in TITLES if t["must"])
    total = len(TITLES) - 1
    desc = (f"『アベンジャーズ／ドゥームズデイ』の前に観るべきMCU作品を、10点満点の重要度つきで視聴順に整理。"
            f"重要度5以上の{must_total}本は必ず観たい作品。全{total}本の各作品にあらすじ・ドゥームズデイとの関連性・ポストクレジットの解説つき。")
    articles = "".join(f'<li><a href="articles/{a["slug"]}.html">{e(a["title"])}</a></li>' for a in ARTICLES)
    # ① に出る作品は ① に id を付け、② では ① に出ない作品だけに id を付ける（記事からのリンク先）
    must_rows = "".join(row(t) for t in TITLES if t["must"] or t["goal"])
    all_rows = "".join(row(t, anchor=not (t["must"] or t["goal"])) for t in TITLES)

    top = [t for t in TITLES if t["imp"] == 10]
    x_must = [t for t in TITLES if "xmen" in t["cats"] and t["must"]]
    faq = [
        ("ドゥームズデイの前に、マーベル作品を全部観る必要はありますか？",
         f"全部観なくても楽しめます。このガイドでは重要度5以上の{must_total}本を「必ず観るべき作品」にしています。時間がない人は、重要度10の作品から観てください。"),
        ("何から観ればいいですか？",
         "チェックリストの視聴順01『キャプテン・アメリカ／ザ・ファースト・アベンジャー』から順に観るのがおすすめです。物語の時系列順に並べているので、話のつながりが分かりやすくなります。"),
        ("一番重要な作品はどれですか？",
         "重要度10の作品です：" + "、".join(f"『{t['title']}』" for t in top if not t["goal"]) + "。"),
        ("X-MENの映画も観たほうがいいですか？",
         "旧X-MENのメンバーがドゥームズデイに戻ってくるので、" + "、".join(f"『{t['title']}』" for t in x_must) + "は観ておくのがおすすめです。詳しくはX-MENの解説記事にまとめています。"),
        ("『アベンジャーズ／ドゥームズデイ』の公開日はいつですか？",
         "2026年12月18日（金）に日米同時公開されました。"),
    ]
    faq_html = "".join(f"<div class=\"faq-item\"><h3>{e(q)}</h3><p>{e(a)}</p></div>" for q, a in faq)
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": SITE_NAME, "url": BASE_URL, "inLanguage": "ja"},
            {"@type": "ItemList", "name": f"ドゥームズデイの前に必ず観るべき作品（重要度5以上・{must_total}本）",
             "itemListOrder": "https://schema.org/ItemListOrderAscending",
             "numberOfItems": must_total,
             "itemListElement": [{"@type": "ListItem", "position": i, "name": t["title"], "url": f'{BASE_URL}#{t["slug"]}'}
                                 for i, t in enumerate([t for t in TITLES if t["must"]], 1)]},
        ],
    }

    return head(f"アベンジャーズ／ドゥームズデイの見る順番｜予習すべきMCU作品{must_total}本と全作品の重要度", desc, "", schema=schema) + f"""
<header class="hero">
  <p class="eyebrow">Unofficial Watch Guide · {total} titles</p>
  <h1>DOOMSDAY<small><span class="nb">アベンジャーズ／</span><span class="nb">ドゥームズデイ</span> <span class="nb">予習ガイド</span></small></h1>
  <p class="lead">マーベルが好きで、ちゃんと理解してから映画館に行きたい人のためのガイドです。全作品に10点満点の重要度をつけました。<strong>重要度5以上の{must_total}本は、必ず観てほしい作品</strong>です。各作品の「詳しく見る」で、あらすじや他作品とのつながり、観なかった場合に分からなくなることも確認できます。</p>
  <p class="updated-on">最終更新 {UPDATED} ・ <a href="{film_guides.TOP_URL}">作品ガイド（別サイト）</a> ・ <a href="en/" hreflang="en" lang="en">English</a></p>
</header>

<section class="release" aria-label="公開のお知らせ">
  <p class="release-date">2026年12月18日</p>
  <p class="release-title"><span class="nb">公開</span><span class="nb">おめでとう！</span></p>
  <p class="release-text">『アベンジャーズ／ドゥームズデイ』、ついに公開です。</p>
  <a class="release-link" href="https://mocchima.com/avengers-doomsday/">映画のくわしい解説を見る</a>
  <p class="release-note">解説のページには結末のネタバレがあります（ネタバレの所には印があります）。</p>
</section>
{site_toc([("#checklist", "チェックリスト"), ("#list-must", "① 必ず観るべき"), ("#list-all", "② 全作品"), ("#faq", "よくある質問"),
           ("#articles", "解説記事"), ("#guides", "作品ガイド"), ("#pdf", "印刷用PDF"), ("en/", "English")], "目次")}
{contents_box([("#checklist", "チェックリスト"), ("#list-must", "① 必ず観るべき作品"), ("#list-all", "② 全作品"), ("#faq", "よくある質問"), ("#articles", "解説記事"), ("#guides", "作品ガイド"), ("#pdf", "印刷用チェックリスト（PDF）")])}

<section class="stats" aria-label="視聴の進み具合">
  <div class="stat">
    <div class="stat-label">必ず観るべき作品（重要度5以上）</div>
    <div class="stat-num" id="progress-must">0<span>/ {must_total}本</span></div>
    <div class="bar" aria-hidden="true"><i id="bar-must"></i></div>
  </div>
  <div class="stat">
    <div class="stat-label">全作品</div>
    <div class="stat-num" id="progress-all">0<span>/ {total}本</span></div>
    <div class="bar" aria-hidden="true"><i id="bar-all"></i></div>
  </div>
</section>
{home_tip("ja")}
{share_box("ja")}
{banner("top")}
{amazon_picks()}<section class="panel" id="pdf">
  <h2>印刷用チェックリスト（PDF）</h2>
  <div class="btns">
    <a class="btn primary" href="doomsday-checklist-must.pdf" download>① 必ず観るべき作品（重要度5以上・{must_total}本）</a>
    <a class="btn" href="doomsday-checklist-all.pdf" download>② 全作品（{total}本）</a>
  </div>
</section>

<section class="panel" id="articles">
  <h2>解説記事</h2>
  <ul class="article-list">{articles}</ul>
</section>

<details class="panel relmap-promo" id="guides">
  <summary data-open="＋ 開く" data-close="－ 閉じる"><h2>作品ガイド<span class="new">NEW</span>（{len(FILM_GUIDES)}作品）</h2></summary>
  <p>映画だけではすんなり理解しづらい人のために、作品ごとにあらすじ・顔アイコンつきの相関図・用語・分かりにくい場面のQ&amp;Aをまとめました（別サイト）。</p>
  <div class="btns">{"".join(f'<a class="btn primary" href="{FILM_GUIDES[s][0]}">『{e(next(t["title"] for t in TITLES if t["slug"] == s))}』完全ガイド</a>' for s in [t["slug"] for t in TITLES if t["slug"] in FILM_GUIDES])}</div>
</details>

{banner("middle")}
<section class="tier-section" id="checklist">
  <header><h2>チェックリスト</h2><p>どちらのリストも物語の視聴順に並んでいます。『ロキ』シーズン1は『エンドゲーム』の直後に観るのがおすすめです。チェックは①と②で共通です。</p></header>
  <div class="controls">
    <a class="chip" href="#list-must">① 必ず観るべき（{must_total}本）</a>
    <a class="chip" href="#list-all">② 全作品（{total}本）</a>
    <label class="toggle"><input type="checkbox" id="hide-done"> 観た作品を隠す</label>
  </div>
  <div class="legend" aria-label="重要度の見方">
    <span><span class="pill p10">10</span>物語の柱</span>
    <span><span class="pill p8">8〜9</span>とても重要</span>
    <span><span class="pill p5">5〜7</span>観ておくべき</span>
    <span><span class="pill p0">4以下</span>余裕があれば</span>
    <span><span class="pill ref">参考</span>別の宇宙・番外</span>
  </div>
  <p class="official-note"><span class="official-badge">公式15作品</span>Disney+（マーベル公式）が選んだ15作品。</p>
</section>

<section class="tier-section" id="list-must">
  <header><h2><span class="step">①</span>必ず観るべき作品<span class="count">重要度5以上・{must_total}本</span></h2><p>ドゥームズデイをちゃんと楽しむために、必ず観てほしい作品です。</p></header>
  <ol class="list">{must_rows}</ol>
</section>

{amazon_picks("①を観終わったら：予習のおとも")}
<section class="tier-section" id="list-all">
  <header><h2><span class="step">②</span>全作品<span class="count">{total}本</span></h2><p>重要度4以下や参考作品も含めた全作品です。時間がある人はこちらで。</p></header>
  <ol class="list">{all_rows}</ol>
</section>

<section class="tier-section faq" id="faq">
  <header><h2>よくある質問</h2></header>
  {faq_html}
</section>
""" + footer() + sticky_bar() + '<script src="assets/app.js"></script>\n</body>\n</html>\n'


def inject_article_picks(a):
    """記事の2つ目の見出しの前に関連アイテムを差し込む（見出しが1つ以下なら最後に置く）"""
    body, box = a["body"], article_picks(a["slug"])
    first = body.find("<h2>")
    second = body.find("<h2>", first + 1) if first >= 0 else -1
    return body[:second] + box + body[second:] if second > 0 else body + box


def build_article(a):
    others = "".join(f'<li><a href="{o["slug"]}.html">{e(o["title"])}</a></li>' for o in ARTICLES if o["slug"] != a["slug"])
    url = f'{BASE_URL}articles/{a["slug"]}.html'
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "headline": a["title"], "description": a["desc"], "inLanguage": "ja",
             "datePublished": a["updated"], "dateModified": a["updated"], "mainEntityOfPage": url,
             "image": f"{BASE_URL}og.png",
             "author": {"@type": "Organization", "name": SITE_NAME, "url": BASE_URL},
             "publisher": {"@type": "Organization", "name": SITE_NAME, "url": BASE_URL}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": BASE_URL},
                {"@type": "ListItem", "position": 2, "name": a["title"], "item": url}]},
        ],
    }
    return head(a["title"] + "｜" + SITE_NAME, a["desc"], f'articles/{a["slug"]}.html', prefix="../", schema=schema) + f"""
<nav class="crumb"><a href="../">ドゥームズデイ予習ガイド</a> ＞ 解説記事 ・ <a href="../en/articles/{a["slug"]}.html" hreflang="en" lang="en">English</a></nav>
{site_toc([("../", "トップ")] + [(f'{o["slug"]}.html', o["title"].split("：")[0]) for o in ARTICLES], "目次", current=f'{a["slug"]}.html')}
<article class="article">
  <h1>{e(a["title"])}</h1>
  <p class="updated">最終更新 {a["updated"]}</p>
  {contents_box(number_headings(a["body"])[1])}
  {number_headings(inject_article_picks(a))[0]}
  <p><a class="btn primary" href="../">チェックリストに戻る</a></p>
</article>
""" + amazon_picks() + f"""<section class="panel"><h2>ほかの解説記事</h2><ul class="article-list">{others}</ul></section>
""" + footer(prefix="../") + sticky_bar(prefix="../") + "</body>\n</html>\n"


def build_print(items, title, subtitle):
    """PDF用のHTML（Chromiumで印刷する）。元のPDFと同じ列構成"""
    rows_html = "".join(
        f'<tr class="{imp_class(t)}"><td class="cb">□</td><td class="no">{t["order"]:02d}</td>'
        f'<td class="sm">{e(t["era"])}</td>'
        f'<td><b>{e(t["title"])}</b>{" <span class=\"of\">公式15作品</span>" if t["slug"] in OFFICIAL else ""}<br><span class="sm">{e(t["line"])}</span></td>'
        f'<td><span class="pl {imp_class(t)}">{e(imp_text(t).replace("重要度 ", ""))}</span></td><td class="sm">{e(t["year"])}</td></tr>'
        for t in items)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 14mm 12mm; }}
body {{ font-family: "IPAGothic", "IPAPGothic", sans-serif; color: #0b1d36; font-size: 10pt; margin: 0; }}
h1 {{ margin: 0; font-size: 26pt; letter-spacing: .04em; color: #061629; }}
.sub {{ margin: 2pt 0 8pt; font-size: 11pt; font-weight: bold; }}
.band {{ border-left: 5pt solid #c8192f; padding-left: 8pt; margin-bottom: 8pt; }}
.note {{ font-size: 8.5pt; color: #3c4f6b; margin: 0 0 8pt; }}
table {{ width: 100%; border-collapse: collapse; }}
thead th {{ background: #061629; color: #fff; font-size: 8.5pt; padding: 4pt; text-align: left; }}
td {{ padding: 4pt; border-bottom: .6pt solid #d5deea; vertical-align: top; }}
tr {{ page-break-inside: avoid; }}
tr:nth-child(even) td {{ background: #f1f4f9; }}
.cb {{ font-size: 13pt; width: 14pt; }}
.no {{ font-weight: bold; width: 18pt; color: #556a88; }}
.sm {{ font-size: 8pt; color: #3c4f6b; }}
.pl {{ display: inline-block; font-size: 8pt; font-weight: bold; padding: 1pt 6pt; border-radius: 8pt; color: #fff; background: #7b8aa1; white-space: nowrap; }}
.pl.p10 {{ background: #c8192f; }} .pl.p8 {{ background: #c99500; }} .pl.p5 {{ background: #1d4a80; }}
.pl.ref {{ background: #fff; color: #556a88; border: .6pt solid #9aa9be; }} .pl.goal {{ background: #061629; }}
.of {{ display: inline-block; font-size: 7.5pt; font-weight: bold; padding: 0 5pt; border: .8pt solid #c8192f; color: #c8192f; border-radius: 3pt; }}
.foot {{ margin-top: 8pt; font-size: 7.5pt; color: #556a88; }}
</style></head><body>
<div class="band"><h1>DOOMSDAY</h1><p class="sub">アベンジャーズ／ドゥームズデイ 予習チェックリスト　{e(title)}</p></div>
<p class="note">{e(subtitle)} No.は物語の視聴順です。重要度は10点満点で、5以上は必ず観てほしい作品。「公式15作品」はDisney+（マーベル公式）が選んだ、絶対に観てほしい15作品。『ロキ』S1は『エンドゲーム』の直後に観るのがおすすめです。</p>
<table><thead><tr><th>確認</th><th>No.</th><th>作中年代</th><th>作品・概要</th><th>重要度</th><th>公開年</th></tr></thead><tbody>{rows_html}</tbody></table>
<p class="foot">2026年12月18日 日米同時公開。キャスト情報は公式発表に基づく（{UPDATED}時点）。非公式ファンガイド：{BASE_URL}　Marvel Studios、The Walt Disney Company 等とは関係ありません。</p>
</body></html>"""


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "articles"), exist_ok=True)
    shutil.copy(os.path.join(SRC, "site.css"), os.path.join(ROOT, "assets", "site.css"))
    shutil.copy(os.path.join(SRC, "app.js"), os.path.join(ROOT, "assets", "app.js"))
    shutil.copy(os.path.join(SRC, "sticky.js"), os.path.join(ROOT, "assets", "sticky.js"))
    shutil.copy(os.path.join(SRC, "multiverse-map.jpg"), os.path.join(ROOT, "assets", "multiverse-map.jpg"))

    def write(path, text):
        with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
            f.write(text)

    write("index.html", build_index())
    write("manifest.webmanifest", manifest("ja"))
    write("en/manifest.webmanifest", manifest("en"))
    for n in (192, 512):
        shutil.copy(os.path.join(SRC, f"icon-{n}.png"), os.path.join(ROOT, f"icon-{n}.png"))
    for a in ARTICLES:
        write(f'articles/{a["slug"]}.html', build_article(a))

    pages = [("", UPDATED)] + [(f'articles/{a["slug"]}.html', a["updated"]) for a in ARTICLES]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{BASE_URL}{p}</loc><lastmod>{d}</lastmod></url>\n" for p, d in pages) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n")

    # PDF用HTMLは src/print に書き出し、render.js でPDF化する
    os.makedirs(os.path.join(SRC, "print"), exist_ok=True)
    must = [t for t in TITLES if t["must"] or t["goal"]]
    with open(os.path.join(SRC, "print", "must.html"), "w", encoding="utf-8") as f:
        f.write(build_print(must, "① 必ず観るべき作品", f"重要度5以上の{len(must) - 1}本。"))
    with open(os.path.join(SRC, "print", "all.html"), "w", encoding="utf-8") as f:
        f.write(build_print(TITLES, "② 全作品", f"全{len(TITLES) - 1}本。トビー版スパイダーマンやヴェノムなどの参考作品も含みます。"))
    film_guides.write_redirects(write, "ja")
    import build_en
    en_pages = build_en.write_all(write)
    pages += en_pages
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{BASE_URL}{p}</loc><lastmod>{d}</lastmod></url>\n" for p, d in pages) + "</urlset>\n")
    print(f"built: {len(TITLES)} titles, {len(ARTICLES)} articles, must {len(must) - 1} titles, English pages {len(en_pages)}")


if __name__ == "__main__":
    main()
