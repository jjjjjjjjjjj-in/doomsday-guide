# 予告編へのリンク。
# TRAILERS: 公式チャンネルが公開していて、作品と一致することを確認できた動画だけを登録する（作品slug: (URL, チャンネル名)）。
#   2026-10-31 に YouTube の oEmbed で author_name と title を確認したものだけを登録。
#   確認できない作品は登録しない（ボタンも出ない）。推測した動画URLは使わない。
#   動画やサムネイルは埋め込まず、普通の外部リンクにする。
CHANNELS = {
    "marvel": ("Marvel Entertainment 公式チャンネル", "https://www.youtube.com/@marvel"),
    "sony": ("Sony Pictures Entertainment 公式チャンネル", "https://www.youtube.com/@SonyPictures"),
    "fox": ("20th Century Studios 公式チャンネル", "https://www.youtube.com/@20thCenturyStudios"),
    "marvel_jp": ("マーベル公式（日本）チャンネル", "https://www.youtube.com/@marveljapan"),
}

TRAILERS = {
    # 2026-10-31 に oEmbed でチャンネル名と動画タイトルを確認済み
    "captain-america-first-avenger": ("https://www.youtube.com/watch?v=JerVrbLldXw", CHANNELS["marvel"][0]),
    "captain-marvel": ("https://www.youtube.com/watch?v=Z1BCujX3pw8", CHANNELS["marvel"][0]),
    "thor": ("https://www.youtube.com/watch?v=JOddp-nlNvQ", CHANNELS["marvel"][0]),
    "avengers": ("https://www.youtube.com/watch?v=eOrNdBpGMv8", CHANNELS["marvel"][0]),
    "thor-dark-world": ("https://www.youtube.com/watch?v=npvJ9FTgZbM", CHANNELS["marvel"][0]),
    "iron-man-3": ("https://www.youtube.com/watch?v=f_h95mEd4TI", CHANNELS["marvel"][0]),
    "winter-soldier": ("https://www.youtube.com/watch?v=tbayiPxkUMM", CHANNELS["marvel"][0]),
    "guardians-of-the-galaxy": ("https://www.youtube.com/watch?v=d96cjJhvlMA", CHANNELS["marvel"][0]),
    "guardians-vol2": ("https://www.youtube.com/watch?v=wUn05hdkhjM", CHANNELS["marvel"][0]),
    "i-am-groot-1": ("https://www.youtube.com/watch?v=D7eFpRf4tac", CHANNELS["marvel"][0]),
    "i-am-groot-2": ("https://www.youtube.com/watch?v=1k8H2CywVqg", CHANNELS["marvel"][0]),
    "age-of-ultron": ("https://www.youtube.com/watch?v=tmeOjFno6Do", CHANNELS["marvel"][0]),
    "ant-man": ("https://www.youtube.com/watch?v=pWdKf3MneyI", CHANNELS["marvel"][0]),
    "civil-war": ("https://www.youtube.com/watch?v=dKrVegVI0Us", CHANNELS["marvel"][0]),
    "black-widow": ("https://www.youtube.com/watch?v=ybji16u608U", CHANNELS["marvel"][0]),
    "black-panther": ("https://www.youtube.com/watch?v=xjDjIWPwcPU", CHANNELS["marvel"][0]),
    "spider-man-homecoming": ("https://www.youtube.com/watch?v=rk-dF1lIbIg", CHANNELS["sony"][0]),
    "doctor-strange": ("https://www.youtube.com/watch?v=HSzx-zryEgM", CHANNELS["marvel"][0]),
    "thor-ragnarok": ("https://www.youtube.com/watch?v=ue80QwXMRHg", CHANNELS["marvel"][0]),
    "ant-man-and-the-wasp": ("https://www.youtube.com/watch?v=8_rTIAOohas", CHANNELS["marvel"][0]),
    "infinity-war": ("https://www.youtube.com/watch?v=6ZfuNTqbHE8", CHANNELS["marvel"][0]),
    "endgame": ("https://www.youtube.com/watch?v=TcMBFSGVi1c", CHANNELS["marvel"][0]),
    "loki-s1": ("https://www.youtube.com/watch?v=nW948Va-l10", CHANNELS["marvel"][0]),
    "loki-s2": ("https://www.youtube.com/watch?v=dug56u8NN7g", CHANNELS["marvel"][0]),
    "wandavision": ("https://www.youtube.com/watch?v=sj9J2ecsSpo", CHANNELS["marvel"][0]),
    "shang-chi": ("https://www.youtube.com/watch?v=8YjFbMbfXaQ", CHANNELS["marvel"][0]),
    "falcon-and-winter-soldier": ("https://www.youtube.com/watch?v=IWBsDaFWyTE", CHANNELS["marvel"][0]),
    "spider-man-far-from-home": ("https://www.youtube.com/watch?v=Nt9L1jCKGnE", CHANNELS["sony"][0]),
    "venom": ("https://www.youtube.com/watch?v=u9Mv98Gr5pY", CHANNELS["sony"][0]),
    "venom-carnage": ("https://www.youtube.com/watch?v=-ezfi6FQ8Ds", CHANNELS["sony"][0]),
    "spider-man-no-way-home": ("https://www.youtube.com/watch?v=JfVOs4VSpmA", CHANNELS["sony"][0]),
    "eternals": ("https://www.youtube.com/watch?v=x_me3xsvDgk", CHANNELS["marvel"][0]),
    "multiverse-of-madness": ("https://www.youtube.com/watch?v=aWzlQ2N6qqg", CHANNELS["marvel"][0]),
    "hawkeye": ("https://www.youtube.com/watch?v=5VYb3B1ETlk", CHANNELS["marvel"][0]),
    "moon-knight": ("https://www.youtube.com/watch?v=x7Krla_UxRg", CHANNELS["marvel"][0]),
    "wakanda-forever": ("https://www.youtube.com/watch?v=_Z3QKkl1WyM", CHANNELS["marvel"][0]),
    "echo": ("https://www.youtube.com/watch?v=AFUKnherhuw", CHANNELS["marvel"][0]),
    "she-hulk": ("https://www.youtube.com/watch?v=u7JsKhI2An0", CHANNELS["marvel"][0]),
    "ms-marvel": ("https://www.youtube.com/watch?v=m9EX0f6V11Y", CHANNELS["marvel"][0]),
    "love-and-thunder": ("https://www.youtube.com/watch?v=Go8nTmfrQd8", CHANNELS["marvel"][0]),
    "werewolf-by-night": ("https://www.youtube.com/watch?v=bLEFqhS5WmI", CHANNELS["marvel"][0]),
    "guardians-holiday-special": ("https://www.youtube.com/watch?v=OYhFFQl4fLs", CHANNELS["marvel"][0]),
    "quantumania": ("https://www.youtube.com/watch?v=ZlNFpri-Y40", CHANNELS["marvel"][0]),
    "guardians-vol3": ("https://www.youtube.com/watch?v=u3V5KDHRQvk", CHANNELS["marvel"][0]),
    "secret-invasion": ("https://www.youtube.com/watch?v=Tp_YZNqNBhw", CHANNELS["marvel"][0]),
    "the-marvels": ("https://www.youtube.com/watch?v=wS_qbDztgVY", CHANNELS["marvel"][0]),
    "venom-last-dance": ("https://www.youtube.com/watch?v=__2bjWbetsA", CHANNELS["sony"][0]),
    "x2": ("https://www.youtube.com/watch?v=KNIdceH7XOw", CHANNELS["fox"][0]),
    "logan": ("https://www.youtube.com/watch?v=Div0iP65aZo", CHANNELS["fox"][0]),
    "deadpool-and-wolverine": ("https://www.youtube.com/watch?v=73_1biulkYk", CHANNELS["marvel"][0]),
    "agatha-all-along": ("https://www.youtube.com/watch?v=R9pXbNz6Vbw", CHANNELS["marvel"][0]),
    "daredevil-born-again-s1": ("https://www.youtube.com/watch?v=7xALolZzhSM", CHANNELS["marvel"][0]),
    "brave-new-world": ("https://www.youtube.com/watch?v=1pHDWnXmK7Y", CHANNELS["marvel"][0]),
    "fantastic-four-first-steps": ("https://www.youtube.com/watch?v=pAsmrKyMqaA", CHANNELS["marvel"][0]),
    "thunderbolts": ("https://www.youtube.com/watch?v=-sAOWhvheK8", CHANNELS["marvel"][0]),
    "ironheart": ("https://www.youtube.com/watch?v=WpW36ldAqnM", CHANNELS["marvel"][0]),
    "spider-man-brand-new-day": ("https://www.youtube.com/watch?v=62bIsvRcPv0", CHANNELS["sony"][0]),
    "visionquest": ("https://www.youtube.com/watch?v=sXKnmgmbkoE", CHANNELS["marvel"][0]),
    "spider-man-2002": ("https://www.youtube.com/watch?v=t06RUxPbp_c", CHANNELS["sony"][0]),
    "spider-man-3-2007": ("https://www.youtube.com/watch?v=e5wUilOeOmg", CHANNELS["sony"][0]),
    # 2026-11-30: 最終予告編（2026-11-23 公開）に差し替え。oEmbed で author_name「Marvel Entertainment」、
    #   title「Avengers: Doomsday | Final Trailer | In Theaters December 18」を確認。英語版（/en/）はこちらを使う。
    "avengers-doomsday": ("https://www.youtube.com/watch?v=Wb8Tq_HD4E8", CHANNELS["marvel"][0]),
}

# 日本語版だけ別の動画にする作品（日本の公式チャンネルの版）。ここにない作品は TRAILERS を使う。
TRAILERS_JA = {
    # 2026-11-30: oEmbed で author_name「マーベル公式」（@marveljapan）、
    #   title「「アベンジャーズ／ドゥームズデイ」本予告編｜12月18日(金)劇場公開｜MARVEL(マーベル)」を確認（2026-11-23 公開）。
    "avengers-doomsday": ("https://www.youtube.com/watch?v=9LYsxzFHF1E", CHANNELS["marvel_jp"][0]),
}

# 『ドゥームズデイ』の予告編・CMの一覧（目的の作品の欄の「予告編・CMをもっと見る」に出す。日本語版・英語版の両方）。
#   運営者の希望（2026-12-01）: 英語でも日本語でも、公式の予告が出るたびに追加する。
#   追加の手順は上と同じ（公式チャンネルの動画だけ。oEmbed で author_name と title を確認してから入れる）。
#   #shorts（縦の短い版）、同じ予告の重複アップロード、予告ではない動画（メイキング・マナー動画・グッズなど）は入れない。
#   各グループの中は新しい順。項目は (日本語の名前, 英語の名前, [(版の名前（日本語）, 版の名前（英語）, 動画ID), ...])。
#   2026-12-01 に全件を oEmbed で確認済み。
DOOMSDAY_VIDEOS = [
    {
        "channel": "marvel_jp",
        "name_ja": "日本の公式（マーベル公式）",
        "name_en": "Japan official channel (Marvel Japan)",
        "items": [
            ("SPOT「ストーリー」編 15秒", "Japan TV spot \"Story\" (15 sec)", [("吹替版", "Japanese dub", "HAIE2j5-SRo"), ("字幕版", "Subtitled", "K6QAF8o1ri8")]),
            ("SPOT「レガシー」編", "Japan TV spot \"Legacy\"", [("吹替版", "Japanese dub", "PhUpK1naLCI"), ("字幕版", "Subtitled", "bHv1iYDBLP8")]),
            ("SPOT「ストーリー」編 30秒", "Japan TV spot \"Story\" (30 sec)", [("吹替版", "Japanese dub", "IRhdfl7p6d0"), ("字幕版", "Subtitled", "eFgprUpLPok")]),
            ("本予告編", "Final trailer (Japan)", [("", "", "9LYsxzFHF1E")]),
            ("SPOT「アッセンブル」編", "Japan TV spot \"Assemble\"", [("30秒", "30 sec", "XPAZKuzZz1M"), ("15秒", "15 sec", "MaACZSolz_0")]),
            ("ティザー予告（日本語吹替版）", "Teaser trailer (Japanese dub)", [("", "", "U3i67MLyVG4")]),
            ("新予告（日本語吹替版）", "New trailer (Japanese dub)", [("フル", "Full", "AvMLH5YvVOo"), ("30秒", "30 sec", "CF94NvT17xo")]),
            ("特別映像（MLBのスター選手とアベンジャーズ）", "Special video (MLB stars × Avengers)", [("", "", "fqp1FRDpfl0")]),
            ("SPOT「行くぞ」編", "Japan TV spot \"Let's go\"", [("30秒", "30 sec", "LDGBar70Xmk"), ("15秒", "15 sec", "HiT7rg8YvgA")]),
            ("新予告", "New trailer (Japan)", [("", "", "oHuD0vPeSKM")]),
            ("ティザー予告", "Teaser trailer (Japan)", [("", "", "BPJ97kmvbKc")]),
        ],
    },
    {
        "channel": "marvel",
        "name_ja": "アメリカの公式（Marvel Entertainment・英語）",
        "name_en": "Marvel Entertainment (US official channel)",
        "items": [
            ("最終予告編（Final Trailer）", "Final Trailer", [("", "", "Wb8Tq_HD4E8")]),
            ("特別映像「The Return」", "The Return", [("", "", "Fg0jyss_YnU")]),
            ("テレビCM（30秒）", "TV spot (30 sec)", [("", "", "UfNu7pcR0e8")]),
            ("特別映像（Special Look）", "Special Look", [("", "", "X1aFkAkFASk")]),
            ("予告編（Official Trailer）", "Official Trailer", [("", "", "irVNGjRFZGk")]),
            ("ティザー「Only in Theaters」", "Teaser: Only in Theaters", [("", "", "399Ez7WHK5s")]),
            ("ティザー「X-MENが帰ってくる」", "Teaser: The X-Men Will Return", [("", "", "kH1XlwHQv9o")]),
            ("ティザー「ソーが帰ってくる」", "Teaser: Thor Will Return", [("", "", "1clWprLC5Ak")]),
            ("ティザー「スティーブ・ロジャースが帰ってくる」", "Teaser: Steve Rogers Will Return", [("", "", "UiMg566PREA")]),
        ],
    },
]


def doomsday_videos_html(lang, esc):
    """目的の作品の欄に出す、たためる予告編・CMの一覧（外部リンクだけ。埋め込みはしない）"""
    ja = lang != "en"
    count = sum(len(it[2]) for g in DOOMSDAY_VIDEOS for it in g["items"])
    groups = []
    for g in (DOOMSDAY_VIDEOS if ja else DOOMSDAY_VIDEOS[::-1]):  # 英語版はアメリカの公式を先に出す
        lis = []
        for name_ja, name_en, versions in g["items"]:
            links = []
            for v_ja, v_en, vid in versions:
                label = (v_ja if ja else v_en) or ("見る" if ja else "Watch")
                links.append(f'<a href="https://www.youtube.com/watch?v={esc(vid)}" target="_blank" rel="noopener">{esc(label)}</a>')
            lis.append(f'<li><span class="tv-name">{esc(name_ja if ja else name_en)}</span><span class="tv-links">{"".join(links)}</span></li>')
        groups.append(f'<h4>{esc(g["name_ja"] if ja else g["name_en"])}</h4><ul>{"".join(lis)}</ul>')
    summary = f"予告編・CMをもっと見る（公式 {count}本）" if ja else f"More official trailers & TV spots ({count})"
    note = ("どれも公式チャンネルの動画です（YouTubeが別のタブで開きます）。新しいものが出たら追加します。" if ja
            else "All videos are from official channels and open on YouTube in a new tab. New ones are added as they come out.")
    return (f'<details class="trailer-more"><summary>{summary}</summary><div class="tv-body">'
            f'<p class="tv-note">{note}</p>{"".join(groups)}</div></details>')
