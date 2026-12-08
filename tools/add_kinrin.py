#!/usr/bin/env python3
"""近隣の市町ページを作る。

使い方: python3 tools/add_kinrin.py
tools/kinrin.json にある市町のうち、まだ無いページを area-kasuga.html を元に作り、
area.html の「近隣の市町」、sitemap.xml、llms.txt に追加する。何度実行しても重複しない。
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda f: os.path.join(ROOT, f)

BASE5 = [("nakagawa", "那珂川市"), ("kasuga", "春日市"), ("onojo", "大野城市"),
         ("dazaifu", "太宰府市"), ("fukuoka", "福岡市")]


def read(f):
    with open(P(f), encoding="utf-8") as fh:
        return fh.read()


def write(f, s):
    with open(P(f), "w", encoding="utf-8") as fh:
        fh.write(s)


def area_text(kinrin):
    names = "・".join(a["name"] for a in kinrin)
    return "福岡市全域、春日市、那珂川市、大野城市、太宰府市のほか、" + names + "からのお迎えにも対応しています"


def make_page(tpl, a, kinrin):
    name, slug = a["name"], a["slug"]
    s = tpl.replace("春日市", name).replace("area-kasuga.html", "area-" + slug + ".html")
    spots = "、".join(a["spots"])
    # FAQ 2（お迎え場所）
    s = re.sub(r"(" + re.escape(name) + r"の飲食店やお車を停めている場所まで伺います。)[^\"<]*",
               lambda m: m.group(1) + spots + "などからのご依頼に対応しています。", s)
    # FAQ 3（営業エリア）
    s = re.sub(r"はい。福岡市全域[^\"<]*営業エリアです。",
               "はい。" + area_text(kinrin) + "。", s)
    # リード文
    s = re.sub(r'<p class="lead">.*?</p>', '<p class="lead">' + a["lead"] + "</p>", s, count=1)
    # 駅・町チップ（元の春日原）を削除
    s = re.sub(r"<h2>" + re.escape(name) + r'の駅・町から探す</h2><div class="chips">.*?</div>\n', "", s)
    # お迎え場所リスト
    s = re.sub(r"(<h2>" + re.escape(name) + r"のお迎え場所</h2>\n<p>.*?</p>\n)<ul>.*?</ul>",
               lambda m: m.group(1) + "<ul>" + "".join("<li>" + x + "</li>" for x in a["spots"]) + "</ul>",
               s, flags=re.S)
    # ほかの市
    chips = "".join('<a href="/area-%s.html">%s</a>' % (sl, nm) for sl, nm in BASE5)
    chips += "".join('<a href="/area-%s.html"%s>%s</a>' % (k["slug"], ' class="on"' if k["slug"] == slug else "", k["name"]) for k in kinrin)
    s = re.sub(r'(<h2>ほかの市</h2>\n<div class="chips">).*?(</div>)', lambda m: m.group(1) + chips + m.group(2), s)
    for bad in ("春日原", "JR春日駅", "春日市役所"):
        assert bad not in s, slug + ": " + bad + " が残っています"
    return s


def main():
    kinrin = json.load(open(P("tools/kinrin.json"), encoding="utf-8"))
    tpl = read("area-kasuga.html")
    made = []
    for a in kinrin:
        f = "area-%s.html" % a["slug"]
        write(f, make_page(tpl, a, kinrin))  # 毎回作り直す（ほかの市のチップを最新にするため）
        made.append(f)

    # area.html
    s = read("area.html")
    block = '<h3>近隣の市町（お迎え対応）</h3><div class="chips">' + "".join(
        '<a href="/area-%s.html">%s</a>' % (a["slug"], a["name"]) for a in kinrin) + "</div>"
    s = re.sub(r'<h3>近隣の市町（お迎え対応）</h3><div class="chips">.*?</div>', "", s)
    s = s.replace("\n<h2>距離ごとの料金の目安</h2>", block + "\n<h2>距離ごとの料金の目安</h2>", 1)
    names = "・".join(a["name"] for a in kinrin)
    s = re.sub(r'(<p class="lead">代行なうは、福岡市全域と春日市・那珂川市・大野城市・太宰府市)(?:、近隣の[^。]*)?(に対応しています。)',
               lambda m: m.group(1) + "、近隣の" + names + m.group(2), s)
    write("area.html", s)

    # sitemap.xml
    s = read("sitemap.xml")
    for f in made:
        if "https://dnud.jp/" + f not in s:
            s = s.replace("</urlset>", "  <url><loc>https://dnud.jp/%s</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n</urlset>" % f)
    write("sitemap.xml", s)

    # llms.txt
    s = read("llms.txt")
    s = re.sub(r"(- 営業エリア: 福岡市（中洲・天神・博多）、那珂川市、春日市、大野城市、太宰府市)(?:、近隣の[^\n]*)?",
               lambda m: m.group(1) + "、近隣の" + "、".join(a["name"] for a in kinrin) + "（お迎え対応）", s)
    s = re.sub(r"(および那珂川市・春日市・大野城市・太宰府市)(?:、近隣の[^を]*)?(を営業エリアとしています。)",
               lambda m: m.group(1) + "、近隣の" + names + m.group(2), s)
    total = len([f for f in os.listdir(ROOT) if re.fullmatch(r"area-[a-z]+\.html", f)])
    s = re.sub(r"（福岡市7区・那珂川市・春日市・大野城市・太宰府市(?:、近隣の[^、]*)?、計\d+エリア）",
               "（福岡市7区・那珂川市・春日市・大野城市・太宰府市、近隣の" + names + "、計%dエリア）" % total, s)
    write("llms.txt", s)
    print("作成・更新:", ", ".join(made))


if __name__ == "__main__":
    main()
