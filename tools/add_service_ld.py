#!/usr/bin/env python3
"""エリアページに Service の構造化データを入れる（何度実行しても1つだけ）。
提供者はトップの LocalBusiness（@id https://dnud.jp/#business）。対象地域はパンくずから作る。"""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
n = 0
for f in sorted(glob.glob("area-*.html")):
    s = open(f, encoding="utf-8").read()
    s = re.sub(r'<script type="application/ld\+json" id="service-ld">.*?</script>\n', "", s, flags=re.S)
    bc = None
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        j = json.loads(m)
        if j.get("@type") == "BreadcrumbList": bc = j
    names = [i["name"] for i in bc["itemListElement"]][2:]
    place = "".join(names)
    if not place.startswith("福岡") and not place.endswith(("市", "町", "村")) and len(names) == 1:
        pass
    ld = {"@context": "https://schema.org", "@type": "Service", "serviceType": "運転代行",
          "name": "%sの運転代行" % names[-1],
          "url": "https://dnud.jp/" + f,
          "provider": {"@type": "LocalBusiness", "@id": "https://dnud.jp/#business", "name": "代行なう運転代行",
                       "telephone": "+81-50-1724-3179", "url": "https://dnud.jp/"},
          "areaServed": {"@type": "Place", "name": "福岡県" + place},
          "offers": {"@type": "Offer", "priceCurrency": "JPY", "price": "400",
                     "description": "初乗り400円（御願有）、以降1kmごと350円、20km超は1kmごと300円。高速道路料金は当社負担で無料。"}}
    block = '<script type="application/ld+json" id="service-ld">\n' + json.dumps(ld, ensure_ascii=False, indent=1) + "\n</script>\n"
    i = s.index("<style>")
    s = s[:i] + block + s[i:]
    open(f, "w", encoding="utf-8").write(s)
    n += 1
print("Service を入れたページ:", n)
