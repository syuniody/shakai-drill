# -*- coding: utf-8 -*-
# 地理「日本の気候」「日本の自然災害」（テキストp.28〜31）の図の問題プリント A4
#   雨温図は気象庁の平年値（1991〜2020年・jma_normals_1991_2020.json）、日本地図は japan.geojson（地球地図日本）から作図
# 使い方: python3 _build/print_kiko.py <出力フォルダ>
import io, os, re, json, math, subprocess, sys, tempfile, html

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = sys.argv[1]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
E = html.escape
NORM = json.load(open(os.path.join(HERE, "jma_normals_1991_2020.json"), encoding="utf-8"))
GEO = json.load(open(os.path.join(HERE, "japan.geojson"), encoding="utf-8"))
NAVY, RED = "#12306a", "#b3261e"

# ───────── 日本地図
def dp(pts, eps):
    if len(pts) < 3: return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1; n = math.hypot(dx, dy) or 1e-9
    imax, dmax = 0, 0
    for i in range(1, len(pts) - 1):
        x, y = pts[i]; d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / n
        if d > dmax: imax, dmax = i, d
    if dmax > eps: return dp(pts[:imax + 1], eps)[:-1] + dp(pts[imax:], eps)
    return [pts[0], pts[-1]]
sys.setrecursionlimit(100000)

class Map:
    def __init__(self, lon0, lon1, lat0, lat1, S):
        self.lon0, self.lat1, self.S = lon0, lat1, S
        self.k = math.cos(math.radians((lat0 + lat1) / 2))
        self.w = round((lon1 - lon0) * self.k * S); self.h = round((lat1 - lat0) * S)
    def P(self, lon, lat): return ((lon - self.lon0) * self.k * self.S, (self.lat1 - lat) * self.S)
    def land(self):
        out = []
        for f in GEO["features"]:
            g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                r = [self.P(lon, lat) for lon, lat in poly[0]]
                if not any(-5 < x < self.w + 5 and -5 < y < self.h + 5 for x, y in r): continue
                a = abs(sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1))) / 2
                if a < 1.2: continue
                m = len(r) // 2; s = dp(r[:m + 1], .45)[:-1] + dp(r[m:], .45)
                if len(s) >= 3: out.append("M" + " ".join("%.1f,%.1f" % p for p in s) + "Z")
        return f'<path d="{"".join(out)}" fill="#d9dde6" stroke="#8a93a6" stroke-width=".5" stroke-linejoin="round"/>'
    def line(self, pts, **kw):
        d = "M" + " ".join("%.1f,%.1f" % self.P(*p) for p in pts)
        at = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
        return f'<path d="{d}" fill="none" {at}/>'
    def tag(self, lon, lat, t, dx=0, dy=0, r=8.5, color=NAVY):
        x, y = self.P(lon, lat); x += dx; y += dy
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{color}" stroke-width="1.3"/>'
                f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="{r * 1.25:.0f}" font-weight="800" fill="{color}">{t}</text>')
    def svg(self, body, defs=""):
        return (f'<svg viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" class="map">'
                f'<defs>{defs}</defs><rect width="{self.w}" height="{self.h}" fill="#fff" stroke="#9aa3b5"/>'
                f'{self.land()}{body}</svg>')

def arrow_defs(i, color, size=5):
    return (f'<marker id="ah{i}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="{size}" markerHeight="{size}" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 Z" fill="{color}"/></marker>')

def map_kairyu():
    m = Map(122.5, 148.8, 24.0, 46.2, 13.5)
    defs = arrow_defs(1, NAVY) + arrow_defs(2, "#666", 3.2)
    cur = dict(stroke=NAVY, stroke_width=2.2, marker_end="url(#ah1)", stroke_linejoin="round")
    b = ""
    b += m.line([(128.6, 31.8), (129.6, 34.0), (131.5, 35.8), (134.5, 37.0), (137.5, 38.8), (139.0, 41.0), (139.6, 43.5), (140.6, 45.3)], **cur)   # A 対馬
    b += m.line([(123.5, 24.6), (126.5, 26.8), (129.0, 29.0), (131.9, 31.2), (134.5, 32.8), (137.5, 33.6), (140.3, 34.6), (142.2, 35.8), (144.8, 36.6)], **cur)  # B 日本海流
    b += m.line([(139.2, 46.0), (136.5, 44.0), (134.0, 42.3), (131.8, 40.2), (130.6, 38.6)], **cur)   # C リマン
    b += m.line([(148.6, 44.9), (146.5, 42.8), (144.0, 41.3), (142.7, 39.8), (142.3, 38.0), (141.9, 36.8)], **cur)  # D 千島
    wind = dict(stroke="#666", stroke_width=7, marker_end="url(#ah2)", stroke_linecap="butt", opacity=".75")
    b += m.line([(126.0, 41.8), (129.6, 39.0)], **wind)   # ア 冬
    b += m.line([(147.6, 30.6), (144.4, 33.2)], **wind)   # イ 夏
    b += m.tag(133.6, 38.3, "A") + m.tag(135.6, 31.9, "B") + m.tag(132.3, 42.7, "C") + m.tag(146.4, 40.5, "D")
    b += m.tag(125.2, 42.6, "ア", color="#444") + m.tag(147.7, 29.6, "イ", color="#444")
    return m.svg(b, defs)

def hatch(i):
    return (f'<pattern id="ht{i}" patternUnits="userSpaceOnUse" width="4" height="4" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="4" stroke="{NAVY}" stroke-width="1.5"/></pattern>')

def map_saigai():
    m = Map(128.3, 147.2, 30.4, 45.8, 15.5)
    b = ""
    def zone(lon, lat, rx, ry, rot=0):
        x, y = m.P(lon, lat)
        return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx}" ry="{ry}" transform="rotate({rot} {x:.1f} {y:.1f})" fill="url(#ht3)" stroke="{NAVY}" stroke-width="1"/>'
    b += zone(141.5, 39.7, 8, 24)            # A 冷害（東北の太平洋側）
    b += zone(138.9, 37.7, 30, 8, -38)       # B 雪害（日本海側）
    b += zone(133.6, 34.35, 22, 5.5, -8)     # C 干害（瀬戸内）
    b += zone(138.0, 36.2, 8, 10)            # D 霜害（中央高地）
    b += zone(130.9, 31.9, 9, 12)            # E 風水害（九州南部）
    b += f'<defs>{arrow_defs(4, "#666", 3)}</defs>' + m.line([(146.6, 42.6), (143.4, 40.2)], stroke="#666", stroke_width=6, marker_end="url(#ah4)", opacity=".75")
    b += m.tag(143.3, 38.7, "A") + m.tag(137.0, 38.9, "B") + m.tag(132.0, 33.75, "C") + m.tag(136.5, 35.5, "D") + m.tag(129.6, 31.2, "E")
    b += m.tag(145.9, 43.5, "X", color="#444")
    return m.svg(b, hatch(3))

def map_jishin():
    m = Map(128.3, 147.2, 30.4, 45.8, 15.5)
    b = m.line([(138.6, 34.75), (137.6, 33.95), (136.2, 33.3), (134.6, 32.8), (133.2, 32.2), (132.1, 31.5)],
               stroke=RED, stroke_width=3.2, stroke_dasharray="6 3")
    def quake(lon, lat, n, dx, dy):
        x, y = m.P(lon, lat)
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{RED}"/>' + m.tag(lon, lat, n, dx, dy, color=RED))
    def volc(lon, lat, t, dx, dy):
        x, y = m.P(lon, lat)
        return (f'<path d="M{x:.1f},{y - 5:.1f} L{x + 5:.1f},{y + 4:.1f} L{x - 5:.1f},{y + 4:.1f} Z" fill="{NAVY}"/>' + m.tag(lon, lat, t, dx, dy))
    b += quake(139.35, 35.35, "1", 17, -11) + quake(135.1, 34.65, "2", -4, -17) + quake(142.85, 38.1, "3", 16, 4)
    b += volc(130.29, 32.76, "P", -15, -4) + volc(137.48, 35.89, "Q", -15, -12) + volc(139.53, 34.08, "R", 15, 6)
    b += m.tag(134.6, 31.9, "Z", color=RED)
    return m.svg(b)

# ───────── 雨温図（降水量0〜500mm と 気温-20〜30℃ を同じ目もりにそろえる）
def uonzu(name, label, show_name=False):
    d = NORM[name]; W, H = 190, 160; L, R, T, B = 30, 26, 18, 18
    gw, gh = W - L - R, H - T - B
    y_p = lambda v: T + gh * (1 - v / 500); y_t = lambda v: T + gh * (1 - (v + 20) / 50)
    s = [f'<rect x="{L}" y="{T}" width="{gw}" height="{gh}" fill="#fff" stroke="#444" stroke-width=".8"/>']
    for k in range(1, 5):
        y = T + gh * k / 5; s.append(f'<line x1="{L}" y1="{y}" x2="{L + gw}" y2="{y}" stroke="#bbb" stroke-width=".5" stroke-dasharray="2 2"/>')
    for k in range(6):
        y = T + gh * (1 - k / 5)
        s.append(f'<text x="{L - 3}" y="{y + 3}" font-size="8" text-anchor="end">{k * 100}</text>')
        s.append(f'<text x="{L + gw + 3}" y="{y + 3}" font-size="8">{-20 + k * 10}</text>')
    bw = gw / 12
    for i, v in enumerate(d["pr"]):
        s.append(f'<rect x="{L + i * bw + 1.6:.1f}" y="{y_p(v):.1f}" width="{bw - 3.2:.1f}" height="{y_p(0) - y_p(v):.1f}" fill="#9aa6bf" stroke="#4d5a78" stroke-width=".5"/>')
    pts = " ".join(f"{L + (i + .5) * bw:.1f},{y_t(v):.1f}" for i, v in enumerate(d["t"]))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{RED}" stroke-width="1.8"/>')
    s += [f'<circle cx="{L + (i + .5) * bw:.1f}" cy="{y_t(v):.1f}" r="1.6" fill="{RED}"/>' for i, v in enumerate(d["t"])]
    for m in (1, 6, 12):
        s.append(f'<text x="{L + (m - .5) * bw:.1f}" y="{T + gh + 10}" font-size="8" text-anchor="middle">{m}</text>')
    s.append(f'<text x="{L + gw + 12}" y="{T + gh + 10}" font-size="7.5" text-anchor="middle">月</text>')
    s.append(f'<text x="{L - 3}" y="{T - 5}" font-size="7.5" text-anchor="end">mm</text><text x="{L + gw + 3}" y="{T - 5}" font-size="7.5">℃</text>')
    s.append(f'<text x="{L + 4}" y="{T + 10}" font-size="8.5" font-weight="700">{d["yt"]}℃</text>')
    s.append(f'<text x="{L + 4}" y="{T + 21}" font-size="8.5" font-weight="700">{d["ypr"]:.1f}mm</text>')
    title = f'{label}' + (f'　{name}' if show_name else "")
    s.append(f'<text x="{W / 2}" y="11" font-size="12" font-weight="900" text-anchor="middle" fill="{NAVY}">{title}</text>')
    return f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" class="ug">{"".join(s)}</svg>'

# ───────── 季節風の断面図
def danmen(winter, label):
    W, H = 300, 120
    s = [f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<path d="M0,98 L70,98 C110,96 130,40 150,30 C170,40 190,96 230,98 L300,98 L300,{H} L0,{H} Z" fill="#d9dde6" stroke="#8a93a6"/>',
         f'<rect x="0" y="98" width="70" height="10" fill="#9aa6bf"/><rect x="230" y="98" width="70" height="10" fill="#9aa6bf"/>',
         f'<text x="4" y="{H - 2}" font-size="11" font-weight="700">日本海</text><text x="{W - 4}" y="{H - 2}" font-size="11" font-weight="700" text-anchor="end">太平洋</text>',
         arrow_defs(9, NAVY, 4).replace("<marker", "<defs><marker").replace("</marker>", "</marker></defs>")]
    if winter:
        s.append(f'<path d="M10,82 C60,78 100,40 150,20 C190,28 240,70 292,78" fill="none" stroke="{NAVY}" stroke-width="2.4" marker-end="url(#ah9)"/>')
        cx = 95; drops = "".join(f'<circle cx="{cx - 14 + i * 9}" cy="{56 + (i % 2) * 7}" r="2" fill="#fff" stroke="#555" stroke-width=".8"/>' for i in range(5))
        s.append(f'<ellipse cx="{cx}" cy="40" rx="26" ry="10" fill="#eee" stroke="#555"/>{drops}')
    else:
        s.append(f'<path d="M290,82 C240,78 200,40 150,20 C110,28 60,70 8,78" fill="none" stroke="{NAVY}" stroke-width="2.4" marker-end="url(#ah9)"/>')
        cx = 205; drops = "".join(f'<line x1="{cx - 16 + i * 8}" y1="52" x2="{cx - 19 + i * 8}" y2="62" stroke="#555" stroke-width="1.2"/>' for i in range(5))
        s.append(f'<ellipse cx="{cx}" cy="40" rx="26" ry="10" fill="#eee" stroke="#555"/>{drops}')
    s.append(f'<text x="{W / 2}" y="12" font-size="12" font-weight="900" text-anchor="middle" fill="{NAVY}">{label}</text>')
    return f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" class="dm">{"".join(s)}</svg>'

# ───────── 問題文の部品
def q(no, text, boxes):
    """boxes: [(ラベル, 幅mm)]"""
    bx = "".join(f'<span class="ab"><em>{E(l)}</em><i style="width:{w}mm"></i></span>' for l, w in boxes)
    return f'<div class="qq"><span class="qn">{no}</span><div class="qt">{text}<div class="abs">{bx}</div></div></div>'

UG = [("ア", "高知"), ("イ", "札幌"), ("ウ", "岡山"), ("エ", "上越"), ("オ", "那覇"), ("カ", "松本")]
KIKO = "①太平洋側の気候　②日本海側の気候　③中央高地の気候　④瀬戸内の気候　⑤北海道の気候　⑥南西諸島の気候"

def band(t, right):
    return f'<div class="band"><h1>{t}</h1><div class="pt">{right}</div></div>'

P1 = band("社会　図の問題　日本の気候と自然災害", "テキストp.28〜31") + """
<div class="meta"><div class="note">図をよく見て答えなさい。言葉は<b>漢字</b>で書くこと。記号で答える問題は記号だけでよい。</div>
<div class="box name"><span>名前</span></div><div class="box score"><span>点数</span><b>／100</b></div></div>
<h2><span class="n">1</span>雨温図を読み取ろう</h2>
<div class="lead2">棒グラフが降水量（左の目もり）、折れ線グラフが気温（右の目もり）です。上の数字は、年平均気温と年降水量です。</div>
<div class="ugrid">""" + "".join(uonzu(n, l) for l, n in UG) + "</div>" + \
 q("(1)", f"ア〜カの雨温図は、それぞれどの気候にあてはまりますか。下の①〜⑥から選び、番号で答えなさい。<div class='choice'>{KIKO}</div>",
   [(l, 12) for l, _ in UG]) + \
 q("(2)", "1年間の気温の差がもっとも小さいものを、ア〜カから1つ選びなさい。", [("", 14)]) + \
 q("(3)", "梅雨や台風の影響を受けにくく、6月もあまり降水量が多くないものを、ア〜カから1つ選びなさい。", [("", 14)]) + \
 q("(4)", "エの雨温図は、冬の降水量がとても多くなっています。その理由を「季節風」「日本海」という言葉を使って書きなさい。", [("", 150)]) + \
 q("(5)", "ウとカは、どちらも1年を通して降水量が少ない気候です。カが中央高地の気候だとわかるのは、グラフのどこを見るとよいですか。", [("", 150)])

P2 = band("2・3　雨温図と季節風の図", "") + \
 """<h2><span class="n">2</span>同じくらいの緯度の宮古市と秋田市をくらべよう</h2>
<div class="lead2">岩手県宮古市（太平洋側）と秋田県秋田市（日本海側）は、奥羽山脈をはさんで、ほぼ同じ緯度にあります。</div>
<div class="ugrid two">""" + uonzu("秋田", "X") + uonzu("宮古", "Y") + "</div>" + \
 q("(1)", "秋田市の雨温図は、X・Yのどちらですか。", [("", 14)]) + \
 q("(2)", "宮古市は、夏の気温が秋田市より低くなっています。次の文の（　）にあてはまる言葉を書きなさい。<br>「沖を流れる寒流の（ ① ）と、夏に北東からふく冷たくしめった風（ ② ）の影響を受けるから。」", [("①", 40), ("②", 30)]) + \
 """<h2><span class="n">3</span>季節風の図を読み取ろう</h2>
<div class="dgrid">""" + danmen(True, "図1") + danmen(False, "図2") + "</div>" + \
 q("(1)", "冬の季節風のようすを表しているのは、図1・図2のどちらですか。", [("", 14)]) + \
 q("(2)", "図2の季節風は、どちら側に雨を多く降らせますか。「日本海側」「太平洋側」から選びなさい。", [("", 30)])

P3 = band("4　海流と季節風の地図", "") + f"""
<div class="mapwrap one">{map_kairyu()}<div class="mcap">矢印A〜Dは海流、太い矢印ア・イは季節風を表しています。</div></div>
""" + \
 q("(1)", "A〜Dの海流の名前を書きなさい。", [("A", 32), ("B", 32), ("C", 32), ("D", 32)]) + \
 q("(2)", "A〜Dのうち、寒流をすべて選び、記号で答えなさい。", [("", 24)]) + \
 q("(3)", "BとDの海流には、それぞれ別のよび名があります。漢字2字で書きなさい。", [("B", 22), ("D", 22)]) + \
 q("(4)", "ア・イのうち、冬の季節風はどちらですか。また、冬の季節風がふいてくる方位を書きなさい。", [("記号", 14), ("方位", 22)])

P4 = band("5　日本の自然災害の地図", "") + f"""
<div class="mapwrap"><div><div class="mt">地図1　気候による自然災害</div>{map_saigai()}<div class="mcap">A〜Eは、ある自然災害が起こりやすい地域。Xは風の向き。</div></div>
<div><div class="mt">地図2　地震と火山</div>{map_jishin()}<div class="mcap">1〜3は大きな地震の震源やおもな被害地、P〜Rは火山、Zは海底の地形。</div></div></div>
""" + \
 q("(1)", "地図1のA〜Eで起こりやすい自然災害を、次から選んで書きなさい。<div class='choice'>冷害　雪害　干害　霜害　風水害</div>", [("A", 20), ("B", 20), ("C", 20), ("D", 20), ("E", 20)]) + \
 q("(2)", "地図1のXの風を何といいますか。ひらがな3字で書きなさい。", [("", 24)]) + \
 q("(3)", "Bの地域で、道路の雪をとかすために、道路から地下水を出す設備を何といいますか。", [("", 34)]) + \
 q("(4)", "Cの地域で、水不足にそなえて昔からつくられてきた池を何といいますか。", [("", 28)]) + \
 q("(5)", "地図2の1〜3で起きた大震災の名前を書きなさい。（1＝1923年、2＝1995年、3＝2011年）", [("1", 34), ("2", 38), ("3", 34)]) + \
 q("(6)", "地図2のP〜Rのうち、1991年に火砕流が発生した火山を選び、その火山の名前も書きなさい。", [("記号", 14), ("名前", 38)]) + \
 q("(7)", "地図2のZにそって、近い将来起こると予測されている巨大地震を何といいますか。", [("", 40)])

P5 = band("6　自然災害についての問題", "") + \
 q("(1)", "日本は、太平洋をとりまく造山帯に属しているため、火山や地震が多い国です。この造山帯を何といいますか。", [("", 46)]) + \
 q("(2)", "地震のあとにおし寄せ、入り組んだリアス海岸で特に被害が大きくなる災害は何ですか。", [("", 24)]) + \
 q("(3)", "台風が海岸部を通るときに、海面が上昇して海水が陸地に入りこむ現象を何といいますか。", [("", 24)]) + \
 q("(4)", "地図2の1の大震災で、命を失った人の多くは、建物の下じきになったことよりも何によるものでしたか。", [("", 24)]) + \
 q("(5)", "大震災のうち、死者・行方不明者が18000人以上にのぼり、戦後最大の災害となったものはどれですか。", [("", 38)]) + \
 q("(6)", "2000年に火山が噴火して、全島民が島の外へ避難したのはどこですか。", [("", 28)]) + \
 q("(7)", "自然災害が起きたときの被害の範囲や、避難場所・避難経路などを地図に示したものを何といいますか。", [("", 38)])

ANS = [
 ("1　雨温図", ["(1) ア＝①（高知）　イ＝⑤（札幌）　ウ＝④（岡山）　エ＝②（上越）　オ＝⑥（那覇）　カ＝③（松本）",
        "(2) オ　　(3) イ",
        "(4) 冬の北西の季節風が、日本海をわたるときに水分をふくみ、山地にぶつかって雪や雨を降らせるから。",
        "(5) 冬の気温（1月の平均気温が0℃くらいまで下がり、ウより冬の寒さがきびしい）"]),
 ("2　宮古市と秋田市", ["(1) X　　(2) ① 千島海流（親潮）　② やませ"]),
 ("3　季節風の図", ["(1) 図1　　(2) 太平洋側"]),
 ("4　海流と季節風", ["(1) A＝対馬海流　B＝日本海流　C＝リマン海流　D＝千島海流",
        "(2) C・D　　(3) B＝黒潮　D＝親潮　　(4) ア・北西"]),
 ("5　自然災害の地図", ["(1) A＝冷害　B＝雪害　C＝干害　D＝霜害　E＝風水害　　(2) やませ",
        "(3) 消雪パイプ　　(4) ため池",
        "(5) 1＝関東大震災　2＝阪神・淡路大震災　3＝東日本大震災",
        "(6) P・雲仙普賢岳　　(7) 南海トラフ巨大地震（南海トラフ地震）"]),
 ("6　自然災害", ["(1) 環太平洋造山帯　(2) 津波　(3) 高潮　(4) 火災　(5) 東日本大震災　(6) 三宅島　(7) ハザードマップ"]),
]
P6 = band("解答　日本の気候と自然災害", "各問の配点は自由に") + "".join(
    f'<h2><span class="n">{n.split("　")[0]}</span>{n.split("　")[1]}</h2><ul class="ans">' + "".join(f"<li>{E(x)}</li>" for x in xs) + "</ul>" for n, xs in ANS) + \
 """<div class="foot">雨温図は気象庁の平年値（1991〜2020年）をもとに作図。上越は高田の観測所の値。地図は地球地図日本（国土地理院）をもとに作成し、海流・季節風・地域の範囲はおおよその位置を示す。<br>
（ ）の中は書いてあってもなくても正解。2(2)①は「親潮」でも正解。5(5)の2は「阪神淡路大震災」でも正解。</div>"""

# ───────── ふりがな（各ページで最初に出たときだけ）
src = io.open(os.path.join(ROOT, "jp9pyw1wu4", "index.html"), encoding="utf-8").read()
i = src.index("const RUBY={") + len("const RUBY={"); j = src.index("};", i)
RUBY = {k: v for k, v in re.findall(r'"([^"]+)":"([^"]+)"', src[i:j]) if k != v and len(k) >= 2}
RUBY.update({"雨温図": "うおんず", "降水量": "こうすいりょう", "季節風": "きせつふう", "緯度": "いど", "奥羽山脈": "おううさんみゃく",
             "宮古市": "みやこし", "那覇": "なは", "上越": "じょうえつ", "札幌": "さっぽろ", "瀬戸内": "せとうち", "影響": "えいきょう",
             "梅雨": "つゆ", "冷害": "れいがい", "雪害": "せつがい", "干害": "かんがい", "霜害": "そうがい", "風水害": "ふうすいがい",
             "震源": "しんげん", "噴火": "ふんか", "火砕流": "かさいりゅう", "造山帯": "ぞうざんたい", "避難": "ひなん", "経路": "けいろ",
             "範囲": "はんい", "海岸": "かいがん", "上昇": "じょうしょう", "下じき": "したじき", "方位": "ほうい", "寒流": "かんりゅう",
             "震災": "しんさい", "行方不明者": "ゆくえふめいしゃ", "設備": "せつび", "巨大": "きょだい", "予測": "よそく", "海底": "かいてい",
             "地下水": "ちかすい", "全島民": "ぜんとうみん"})
KEYS = sorted(RUBY, key=len, reverse=True)
RE = re.compile("|".join(re.escape(k) for k in KEYS))
def add_ruby(h):
    seen, out, skip = set(), [], 0
    for part in re.split(r"(<[^>]+>)", h):
        if part.startswith("<"):
            if part.startswith("<svg"): skip += 1
            if part.startswith("</svg"): skip -= 1
            out.append(part); continue
        if skip or not part: out.append(part); continue
        res, last = [], 0
        for mt in RE.finditer(part):
            w = mt.group(0)
            if w in seen: continue
            seen.add(w); res += [part[last:mt.start()], f"<ruby>{w}<rt>{RUBY[w]}</rt></ruby>"]; last = mt.end()
        res.append(part[last:]); out.append("".join(res))
    return "".join(out)

CSS = """
@page { size: A4; margin: 9mm 11mm 8mm; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Hiragino Sans", "Hiragino Kaku Gothic ProN", sans-serif; color: #111; font-size: 10.3pt; line-height: 1.75; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
.band { background: #12306a; color: #fff; display: flex; align-items: baseline; justify-content: space-between; padding: 2.8mm 5mm; margin-bottom: 1.6mm; }
.band h1 { margin: 0; font-size: 15pt; font-weight: 800; letter-spacing: .03em; line-height: 1.4; }
.band .pt { font-size: 9.5pt; font-weight: 700; }
.meta { display: flex; gap: 4mm; margin: 1mm 0 1mm; align-items: stretch; }
.meta .note { flex: 1; font-size: 9.2pt; line-height: 1.5; }
.box { border: 1.4pt solid #111; display: flex; align-items: center; }
.box span { background: #111; color: #fff; font-weight: 700; font-size: 9pt; padding: 0 2.4mm; align-self: stretch; display: flex; align-items: center; }
.name { width: 60mm; height: 10mm; } .score { width: 32mm; height: 10mm; }
.score b { margin-left: auto; padding-right: 2mm; font-size: 9pt; }
h2 { font-size: 11.5pt; margin: 2.4mm 0 1mm; padding: .3mm 0; border-bottom: 1.6pt solid #111; font-weight: 800; }
h2 .n { display: inline-block; background: #111; color: #fff; padding: 0 2.2mm; margin-right: 2mm; }
.lead2 { font-size: 9.4pt; margin: .6mm 0 1mm; }
.ugrid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1mm 3mm; margin: 1mm 0 1.5mm; }
.ugrid.two { grid-template-columns: repeat(2, 62mm); justify-content: center; gap: 8mm; }
.ug { width: 100%; height: auto; display: block; }
.dgrid { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin: 1mm 0; }
.dm { width: 100%; height: auto; border: .6pt solid #9aa3b5; }
.qq { display: flex; gap: 2mm; margin: 1.6mm 0; break-inside: avoid; }
.qn { font-weight: 900; min-width: 8mm; }
.qt { flex: 1; }
.choice { font-size: 9.4pt; border: .6pt solid #9aa3b5; padding: .4mm 2mm; margin: .8mm 0; display: inline-block; }
.abs { display: flex; flex-wrap: wrap; gap: 1.5mm 3mm; margin-top: 1mm; }
.ab { display: inline-flex; align-items: center; }
.ab em { font-style: normal; font-weight: 800; margin-right: 1mm; }
.ab i { display: inline-block; height: 9mm; border: 1.1pt solid #111; }
.mapwrap { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; margin: 1mm 0 1mm; }
.mapwrap.one { grid-template-columns: 1fr; justify-items: center; }
.mapwrap.one .map { width: 118mm; }
.map { width: 100%; height: auto; display: block; }
.mt { font-weight: 800; font-size: 10pt; color: #12306a; }
.mcap { font-size: 8.6pt; color: #333; line-height: 1.45; margin-top: .6mm; }
rt { font-size: 5.4pt; color: #333; font-weight: 400; }
ul.ans { margin: .6mm 0 1.6mm; padding-left: 5mm; } ul.ans li { margin: .3mm 0; font-weight: 600; }
.foot { margin-top: 3mm; font-size: 8.4pt; color: #444; line-height: 1.6; }
"""

pages = [P1, P2, P3, P4, P5, P6]
body = "".join(f'<div class="page">{add_ruby(p) if p is not P6 else p}</div>' for p in pages)
doc = f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
os.makedirs(OUT, exist_ok=True)
with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
    f.write(doc); tmp = f.name
pdf = os.path.join(OUT, "地理プリント_日本の気候と自然災害_図の問題.pdf")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + tmp],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.unlink(tmp)
print(pdf)
