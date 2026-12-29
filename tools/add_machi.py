#!/usr/bin/env python3
"""区・市の中の町ページを作る。

使い方: python3 tools/add_machi.py
tools/machi.json の町のページ（area-<slug>.html）を作り、
area.html・区/市のページの「町から探す」・同じ区/市の町ページの「ほかのエリア」・sitemap.xml に足す。
何度実行しても重複しない。料金は area-nakasu.html と同じ書き方。
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda f: os.path.join(ROOT, f)
def read(f): return open(P(f), encoding="utf-8").read()
def write(f, s): open(P(f), "w", encoding="utf-8").write(s)

# 親（区・市）: slug -> (表示名, 種類, 代行NOWの一覧, area.htmlの見出し)
PARENTS = {
 "chuo": ("中央区", "ward", "city-chuo", "福岡市中央区"),
 "hakataku": ("博多区", "ward", "city-hakataku", "福岡市博多区"),
 "minami": ("南区", "ward", "city-minami", "福岡市南区"),
 "sawara": ("早良区", "ward", "city-sawara", "福岡市早良区"),
 "jonan": ("城南区", "ward", "city-jonan", "福岡市城南区"),
 "higashi": ("東区", "ward", "city-higashi", "福岡市東区"),
 "nishi": ("西区", "ward", "city-nishi", "福岡市西区"),
 "nakagawa": ("那珂川市", "city", "city-nakagawa", "那珂川市"),
 "kasuga": ("春日市", "city", "city-kasuga", "春日市"),
 "onojo": ("大野城市", "city", "city-onojo", "大野城市"),
 "dazaifu": ("太宰府市", "city", "city-dazaifu", "太宰府市"),
}

def place_label(parent):
    pn, kind = PARENTS[parent][0], PARENTS[parent][1]
    return "福岡市" + pn if kind == "ward" else pn

def page(a, siblings, css):
    name, slug, parent = a["name"], a["slug"], a["parent"]
    pn, kind, dnow, _ = PARENTS[parent]
    pl = place_label(parent)
    url = "https://dnud.jp/area-%s.html" % slug
    title = "%sの運転代行｜初乗り400円（御願有）｜代行なう" % name
    desc = ("%s %sの運転代行なら代行なう。初乗り400円（御願有）、以降1kmごと350円。高速代無料・深夜割増なし。"
            "24時間・年中無休（お電話は21時〜翌6時・金土〜7時、それ以外の時間はサイトから）。電話050-1724-3179。") % (pl, name)
    crumbs = [("代行なう", "https://dnud.jp/"), ("エリア別料金", "https://dnud.jp/area.html")]
    if kind == "ward": crumbs.append(("福岡市", "https://dnud.jp/area-fukuoka.html"))
    crumbs += [(pn, "https://dnud.jp/area-%s.html" % parent), (name, url)]
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}
    spots = "、".join(a["spots"])
    faqs = [
     ("%sで運転代行を呼ぶと料金はいくらですか？" % name,
      "代行なうの料金は初乗り400円（御願有）、以降は走行1kmごとに350円です。たとえば5kmで2,150円、10kmで3,900円が目安です。高速道路料金は当社負担で無料、深夜割増や迎車料金はありません。"),
     ("%sのどこまで迎えに来てもらえますか？" % name,
      "%sの飲食店やお車を停めている場所まで伺います。%sなどからのご依頼に対応しています。" % (name, spots)),
     ("%sから他の市へも送ってもらえますか？" % name,
      "はい。福岡市全域、春日市、那珂川市、大野城市、太宰府市が営業エリアです。エリア外へのお送りもご相談ください。"),
    ]
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in faqs]}
    crumb_html = " ＞ ".join('<a href="%s">%s</a>' % (u.replace("https://dnud.jp", "") or "/", n) for n, u in crumbs[:-1]) + " ＞ " + name
    sib = '<a href="/area-%s.html">%s全域</a>' % (parent, pn) + "".join(
        '<a href="/area-%s.html"%s>%s</a>' % (s, ' class="on"' if s == slug else "", n) for s, n in siblings)
    e = html.escape
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0B1220">
<meta property="og:site_name" content="代行なう">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<script type="application/ld+json">
{json.dumps(bc, ensure_ascii=False, indent=1)}
</script>
<script type="application/ld+json">
{json.dumps(faq, ensure_ascii=False, indent=1)}
</script>
{css}
</head>
<body>
<div class="wrap">
<div class="crumb">{crumb_html}</div>
<h1>{name}の運転代行</h1>
<p class="lead">{a["lead"]}</p>
<div class="price"><div class="s">初乗り</div><div class="big">400<small>円（御願有）</small></div>
<div class="s">以降1kmごと350円／20km超は1kmごと300円<br>高速代無料・深夜割増なし・迎車料金なし</div></div>
<p style="font-size:12px;color:var(--muted)">御願有＝アンケートへのご協力をお願いしております。</p>

<h2>{name}のお迎え場所</h2>
<p>次のような場所からのご依頼に対応しています。お店の前、駐車場など、お車のある場所をお伝えください。</p>
<ul>{"".join("<li>" + x + "</li>" for x in a["spots"])}</ul>
<p>到着までの時間は、ご依頼のときにお伝えします。<a href="/">地図から呼ぶ</a>と、出発地と行き先を入れるだけで呼ぶ前に料金がわかります。</p>

<h2>距離ごとの料金の目安</h2>
<ul><li>3km … 1,450円</li><li>5km … 2,150円</li><li>8km … 3,200円</li><li>10km … 3,900円</li><li>15km … 5,650円</li><li>20km … 7,400円</li><li>30km … 10,400円</li></ul>
<p>実際の料金は走行距離で決まります。</p>

<h2>料金と営業時間</h2>
<table>
  <tr><th>初乗り</th><td><b>400円（御願有）</b></td></tr>
  <tr><th>距離加算</th><td>1kmごと <b>350円</b>（〜20km）</td></tr>
  <tr><th>長距離割引</th><td>20km超 1kmごと <b>300円</b></td></tr>
  <tr><th>高速道路料金</th><td><b>無料</b>（当社負担）</td></tr>
  <tr><th>深夜割増・迎車</th><td>なし</td></tr>
  <tr><th>営業時間</th><td>24時間・年中無休</td></tr>
  <tr><th>お電話</th><td>21:00〜翌6:00（金・土は翌7:00）<br>それ以外の時間は<a href="/">サイト</a>からご依頼ください</td></tr>
</table>
<p><b>福岡エリア最安保証</b>：福岡県内の運転代行業者の料金が当社より安い場合、他社の領収書または公式料金表を乗車前にご提示いただければ、その場で同額まで値下げします。<a href="https://daikounaw.com/hikaku.html">料金比較40社の調査結果</a></p>

<h2>{pn}のほかのエリア</h2>
<div class="chips">{sib}</div>
<p><a href="/area.html">すべての対応エリアを見る ›</a>　<a href="/link.html">代行なうのリンク集 ›</a></p>

<h2>よくあるご質問</h2>
{"".join("<h3>%s</h3><p>%s</p>" % (q, t) for q, t in faqs)}

<a class="cta" href="/">地図から代行を呼ぶ（料金が先にわかります）</a>
<a class="cta2" href="tel:050-1724-3179">電話で呼ぶ 050-1724-3179</a>
<div class="foot">
  代行なう運転代行（運営：合同会社中尊社）<br>
  福岡県那珂川市｜福岡県公安委員会認定 第901131号<br>
  24時間・年中無休／お電話 050-1724-3179 は21:00〜翌6:00（金・土は翌7:00）、それ以外の時間は<a href="/">サイト</a>からご依頼ください<br>
  <a href="/annai.html">料金・営業時間</a>　·　<a href="https://daikounaw.com/hikaku.html">料金比較40社</a>　·　<a href="https://daikounaw.com/{dnow}.html">他社も探す：{pl}の運転代行一覧（代行NOW）</a>
</div>
</div>
</body>
</html>
"""

def main():
    machi = json.load(open(P("tools/machi.json"), encoding="utf-8"))
    css = re.search(r"<style>.*?</style>", read("area-nakasu.html"), re.S).group(0)
    area = read("area.html")
    # 区/市ごとの町の並び（area.html の今の並び＋新しい町）
    groups = {}
    for p, (pn, kind, dnow, h3) in PARENTS.items():
        m = re.search(r"<h3>" + re.escape(h3) + r'</h3><div class="chips">(.*?)</div>', area)
        lst = [(s, n) for s, n in re.findall(r'area-([a-z]+)\.html">([^<]*)<', m.group(1)) if s != p]
        groups[p] = lst
    for a in machi:
        if (a["slug"], a["name"]) not in groups[a["parent"]]:
            groups[a["parent"]].append((a["slug"], a["name"]))
    # 新しいページ
    for a in machi:
        write("area-%s.html" % a["slug"], page(a, groups[a["parent"]], css))
    touched = {a["parent"] for a in machi}
    for p in touched:
        pn, kind, dnow, h3 = PARENTS[p]
        lst = groups[p]
        # area.html
        chips = '<a href="/area-%s.html">%s全域</a>' % (p, pn) + "".join('<a href="/area-%s.html">%s</a>' % x for x in lst)
        area = re.sub(r"(<h3>" + re.escape(h3) + r'</h3><div class="chips">).*?(</div>)', lambda m: m.group(1) + chips + m.group(2), area, count=1)
        # 区/市のページの「町から探す」
        hub = read("area-%s.html" % p)
        head = "%sの町から探す" % pn if kind == "ward" else "%sの駅・町から探す" % pn
        block = "<h2>%s</h2><div class=\"chips\">%s</div>" % (head, "".join('<a href="/area-%s.html">%s</a>' % x for x in lst))
        if re.search(r"<h2>" + re.escape(head) + r"</h2><div class=\"chips\">.*?</div>", hub):
            hub = re.sub(r"<h2>" + re.escape(head) + r"</h2><div class=\"chips\">.*?</div>", lambda m: block, hub, count=1)
        else:
            mark = "<h2>%sのお迎え場所</h2>" % pn
            assert mark in hub, p
            hub = hub.replace(mark, block + "\n" + mark, 1)
        write("area-%s.html" % p, hub)
        # 同じ区/市の既存の町ページの「ほかのエリア」
        for s, n in lst:
            f = "area-%s.html" % s
            t = read(f)
            sib = '<a href="/area-%s.html">%s全域</a>' % (p, pn) + "".join(
                '<a href="/area-%s.html"%s>%s</a>' % (s2, ' class="on"' if s2 == s else "", n2) for s2, n2 in lst)
            t2 = re.sub(r'(<h2>' + re.escape(pn) + r'のほかのエリア</h2>\n<div class="chips">).*?(</div>)', lambda m: m.group(1) + sib + m.group(2), t, count=1)
            assert t2 != t or sib in t, f
            write(f, t2)
    write("area.html", area)
    # sitemap.xml
    sm = read("sitemap.xml")
    add = ""
    for a in machi:
        u = "https://dnud.jp/area-%s.html" % a["slug"]
        if u not in sm:
            add += "  <url><loc>%s</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n" % u
    sm = sm.replace("</urlset>", add + "</urlset>", 1)
    write("sitemap.xml", sm)
    print("作成:", len(machi), "件")

main()
