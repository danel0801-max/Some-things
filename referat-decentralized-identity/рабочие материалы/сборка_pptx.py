"""Собирает презентацию.pptx (16:9) без сторонних библиотек."""
import math
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "презентация.pptx"

W, H = 12192000, 6858000
IN = 914400
NAVY, TEAL, AMBER, INK, MUTED, PANEL, LINE, WHITE = "1F2A44", "0F766E", "B45309", "1E293B", "64748B", "F1F5F9", "CBD5E1", "FFFFFF"
TEAL_LIGHT, AMBER_LIGHT = "CCE7E4", "FBE7D3"
FONT = "Arial"
TOTAL = 11

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')


def e(v):
    return int(round(v * IN))


class Slide:
    def __init__(self, bg=WHITE):
        self.bg = bg
        self.items = []
        self.nid = 2

    def _id(self):
        self.nid += 1
        return self.nid

    # ---------- текст ----------
    @staticmethod
    def para(text, size=18, bold=False, color=INK, align="l", bullet=False, before=0, italic=False):
        runs = text if isinstance(text, list) else [(text, {})]
        rx = ""
        for t, st in runs:
            sz = st.get("size", size)
            b = st.get("bold", bold)
            c = st.get("color", color)
            i = st.get("italic", italic)
            rx += (f'<a:r><a:rPr lang="ru-RU" sz="{int(sz * 100)}" b="{1 if b else 0}" i="{1 if i else 0}" dirty="0">'
                   f'<a:solidFill><a:srgbClr val="{c}"/></a:solidFill><a:latin typeface="{FONT}"/><a:cs typeface="{FONT}"/></a:rPr>'
                   f'<a:t>{escape(t)}</a:t></a:r>')
        if bullet:
            ppr = (f'<a:pPr marL="285750" indent="-285750" algn="{align}"><a:spcBef><a:spcPts val="{before * 100}"/></a:spcBef>'
                   f'<a:buClr><a:srgbClr val="{TEAL}"/></a:buClr><a:buFont typeface="Arial"/><a:buChar char="•"/></a:pPr>')
        else:
            ppr = f'<a:pPr algn="{align}"><a:spcBef><a:spcPts val="{before * 100}"/></a:spcBef><a:buNone/></a:pPr>'
        return f"<a:p>{ppr}{rx}<a:endParaRPr lang=\"ru-RU\" sz=\"{int(size * 100)}\"/></a:p>"

    def box(self, x, y, w, h, paras=None, fill=None, line=None, geom="rect", anchor="t", inset=0.08,
            line_w=1.0, dash=None, adj=None):
        sid = self._id()
        fill_x = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
        if line:
            d = f'<a:prstDash val="{dash}"/>' if dash else ""
            line_x = f'<a:ln w="{int(line_w * 12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill>{d}</a:ln>'
        else:
            line_x = "<a:ln><a:noFill/></a:ln>"
        av = f'<a:gd name="adj" fmla="val {adj}"/>' if adj is not None else ""
        body = "".join(paras) if paras else '<a:p><a:endParaRPr lang="ru-RU"/></a:p>'
        ins = e(inset)
        self.items.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Shape {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fill_x}{line_x}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{ins}" tIns="{ins}" rIns="{ins}" bIns="{ins}" anchor="{anchor}"><a:noAutofit/></a:bodyPr>'
            f'<a:lstStyle/>{body}</p:txBody></p:sp>')

    def text(self, x, y, w, h, paras, anchor="t", inset=0.0):
        self.box(x, y, w, h, paras, anchor=anchor, inset=inset)

    def line(self, x1, y1, x2, y2, color=MUTED, width=1.5, arrow=False, dash=None, head=False):
        sid = self._id()
        flip = ""
        if x2 < x1:
            flip += ' flipH="1"'
        if y2 < y1:
            flip += ' flipV="1"'
        d = f'<a:prstDash val="{dash}"/>' if dash else ""
        tail = '<a:tailEnd type="triangle" w="med" len="med"/>' if arrow else ""
        hd = '<a:headEnd type="triangle" w="med" len="med"/>' if head else ""
        self.items.append(
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{sid}" name="Line {sid}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm{flip}><a:off x="{e(min(x1, x2))}" y="{e(min(y1, y2))}"/>'
            f'<a:ext cx="{e(abs(x2 - x1))}" cy="{e(abs(y2 - y1))}"/></a:xfrm>'
            f'<a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{int(width * 12700)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>{d}{hd}{tail}</a:ln></p:spPr></p:cxnSp>')

    def polyline(self, pts, color=TEAL, width=3.0):
        sid = self._id()
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        wv, hv = e(x1 - x0), e(y1 - y0)
        path = "".join(
            (f'<a:moveTo><a:pt x="{e(px - x0)}" y="{e(py - y0)}"/></a:moveTo>' if i == 0 else
             f'<a:lnTo><a:pt x="{e(px - x0)}" y="{e(py - y0)}"/></a:lnTo>') for i, (px, py) in enumerate(pts))
        self.items.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Curve {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x0)}" y="{e(y0)}"/><a:ext cx="{wv}" cy="{hv}"/></a:xfrm>'
            f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
            f'<a:pathLst><a:path w="{wv}" h="{hv}" fill="none">{path}</a:path></a:pathLst></a:custGeom>'
            f'<a:noFill/><a:ln w="{int(width * 12700)}" cap="rnd"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:round/></a:ln>'
            f'</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="ru-RU"/></a:p></p:txBody></p:sp>')

    def xml(self):
        return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld {NS}><p:cSld>'
                f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{self.bg}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                + "".join(self.items) +
                '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


P = Slide.para
SW, SH = W / IN, H / IN  # 13.333 x 7.5 дюйма
ML = 0.6


def frame(s, n, tag, title):
    s.box(0, 0, 0.12, SH, fill=TEAL)
    s.text(ML, 0.38, 9, 0.3, [P(tag.upper(), size=11, bold=True, color=TEAL)])
    s.text(ML, 0.64, SW - 2 * ML, 0.75, [P(title, size=28, bold=True, color=NAVY)])
    s.line(ML, 7.0, SW - ML, 7.0, color=LINE, width=0.75)
    s.text(ML, 7.05, 8, 0.3, [P("Децентрализованная идентичность · Информационные технологии в менеджменте", size=10, color=MUTED)])
    s.text(SW - ML - 1.5, 7.05, 1.5, 0.3, [P(f"{n} / {TOTAL}", size=10, color=MUTED, align="r")])


slides = []

# 1. Титул
s = Slide(bg=NAVY)
s.box(0, 0, 0.12, SH, fill=TEAL)
s.text(0.9, 0.9, 7.6, 0.4, [P("АНАЛИТИЧЕСКИЙ ИССЛЕДОВАТЕЛЬСКИЙ ПРОЕКТ", size=13, bold=True, color="7DD3C7")])
s.text(0.9, 1.45, 7.4, 2.6, [P("Децентрализованная идентичность", size=40, bold=True, color=WHITE),
                             P("(Decentralized Identity) и ее применение в менеджменте и государственном управлении",
                               size=22, color="E2E8F0", before=10)])
s.text(0.9, 4.75, 7.4, 1.2, [P("Дисциплина «Информационные технологии в менеджменте»", size=15, color="CBD5E1"),
                             P("[Фамилия Имя Отчество], группа [номер]", size=15, color="CBD5E1", before=6),
                             P("[Город], 2026", size=15, color="CBD5E1", before=6)])
# мотив «треугольника доверия»
cx = [(10.0, 2.0), (11.9, 3.4), (9.6, 4.6)]
for (a, b), (c, d) in [(cx[0], cx[1]), (cx[1], cx[2]), (cx[2], cx[0])]:
    s.line(a, b, c, d, color="3B5B7A", width=2)
for (x, y), col, lab in zip(cx, ["7DD3C7", "F2B279", "7DD3C7"], ["Издатель", "Проверяющий", "Владелец"]):
    s.box(x - 0.42, y - 0.42, 0.84, 0.84, fill=NAVY, line=col, geom="ellipse", line_w=3)
    s.text(x - 1.0, y + 0.5, 2.0, 0.3, [P(lab, size=12, color="CBD5E1", align="ctr")])
slides.append(s)

# 2. Актуальность
s = Slide()
frame(s, 2, "Актуальность", "Данные хранятся в больших базах, и эти базы утекают")
cards = [
    ("135 утечек", "около 710 млн записей о россиянах попали в открытый доступ", "Роскомнадзор, 2024"),
    ("118 утечек", "52 млн записей попали в открытый доступ", "Роскомнадзор, 2025"),
    ("4,44 млн $", "средний ущерб от одной утечки в мире, в США больше 10 млн $", "IBM, 2025"),
    ("500 млн", "пользователей цифровых кошельков идентичности к 2026 году", "прогноз Gartner, 2024"),
]
cw, gap = 2.82, 0.2
for i, (big, txt, src) in enumerate(cards):
    x = ML + i * (cw + gap)
    accent = AMBER if i == 3 else TEAL
    s.box(x, 1.75, cw, 3.0, fill=PANEL, geom="roundRect", adj=6000)
    s.box(x, 1.75, cw, 0.09, fill=accent)
    s.text(x + 0.25, 2.05, cw - 0.5, 0.8, [P(big, size=32, bold=True, color=accent)])
    s.text(x + 0.25, 2.9, cw - 0.5, 1.3, [P(txt, size=15, color=INK)])
    s.text(x + 0.25, 4.25, cw - 0.5, 0.35, [P(src, size=11, color=MUTED)])
s.box(ML, 5.15, SW - 2 * ML, 1.45, fill=None, line=TEAL, geom="roundRect", adj=8000, line_w=1.5, inset=0.2, anchor="ctr", paras=[
    P([("Идея технологии. ", {"bold": True, "color": TEAL}),
       ("Удостоверения хранит сам человек в цифровом кошельке и показывает только нужное, "
        "поэтому компаниям не приходится держать у себя копии паспортов и дипломов.", {})], size=17)])
slides.append(s)

# 3. Цель и задачи
s = Slide()
frame(s, 3, "Цель и задачи", "Как устроена технология и оправданы ли ожидания")
s.text(ML, 1.6, SW - 2 * ML, 0.9, [P("Цель: разобраться, как устроена децентрализованная идентичность, где ее уже применяют "
                                     "в бизнесе и государственном управлении и насколько обоснованы ожидания аналитиков.", size=17)])
tasks = ["Описать устройство технологии и ее место на Цикле зрелости Gartner",
         "Сравнить подходы, методы и показатели исследователей и аналитиков",
         "Разобрать практику в госуправлении и бизнесе, включая Россию",
         "Оценить риски и сделать прогноз"]
for i, t in enumerate(tasks):
    col, row = i % 2, i // 2
    x = ML + col * 6.1
    y = 2.75 + row * 1.55
    s.box(x, y, 5.9, 1.3, fill=PANEL, geom="roundRect", adj=8000)
    s.box(x + 0.25, y + 0.33, 0.64, 0.64, fill=TEAL, geom="ellipse", anchor="ctr", inset=0,
          paras=[P(str(i + 1), size=20, bold=True, color=WHITE, align="ctr")])
    s.text(x + 1.15, y + 0.18, 4.55, 0.95, [P(t, size=16)], anchor="ctr")
s.text(ML, 6.0, SW - 2 * ML, 0.8, [P([("Объект: ", {"bold": True}), ("технологии управления цифровой идентичностью.   ", {}),
                                      ("Предмет: ", {"bold": True}), ("децентрализованная модель и ее влияние на управление в компаниях и в государстве.", {})],
                                     size=14, color=MUTED)])
slides.append(s)

# 4. Как это работает
s = Slide()
frame(s, 4, "Как это работает", "Путь удостоверения от издателя до проверяющего")
nodes = {
    "issuer": (0.9, 3.05, 3.1, 1.25, "Издатель", "вуз или банк", TEAL),
    "holder": (5.1, 5.05, 3.1, 1.25, "Владелец", "кошелек на телефоне", AMBER),
    "verifier": (9.3, 3.05, 3.1, 1.25, "Проверяющая сторона", "работодатель, магазин", TEAL),
    "registry": (4.85, 1.55, 3.6, 1.05, "Реестр открытых ключей", "блокчейн или веб-домен (DID)", MUTED),
}
for k, (x, y, w, h, t, sub, col) in nodes.items():
    s.box(x, y, w, h, fill=WHITE, line=col, geom="roundRect", adj=12000, line_w=2.25, anchor="ctr",
          paras=[P(t, size=18, bold=True, color=NAVY, align="ctr"), P(sub, size=13, color=MUTED, align="ctr", before=2)])
# стрелки
s.line(3.4, 4.32, 5.1, 5.45, color=TEAL, width=2.25, arrow=True)
s.text(1.75, 4.95, 3.2, 0.6, [P("1. выдает подписанное удостоверение (VC)", size=13, color=INK)])
s.line(8.2, 5.45, 9.9, 4.32, color=AMBER, width=2.25, arrow=True)
s.text(8.85, 5.0, 3.6, 0.6, [P("2. предъявляет только нужное, например «18+»", size=13, color=INK)])
s.line(3.4, 3.05, 4.85, 2.25, color=MUTED, width=1.5, arrow=True, dash="dash")
s.text(1.0, 2.15, 3.2, 0.6, [P("публикует свой открытый ключ", size=13, color=MUTED, align="r")])
s.line(9.9, 3.05, 8.45, 2.25, color=MUTED, width=1.5, arrow=True, dash="dash")
s.text(9.15, 2.15, 3.4, 0.6, [P("3. сверяет подпись без звонка издателю", size=13, color=MUTED)])
s.text(ML, 6.45, SW - 2 * ML, 0.45, [P("Стандарты W3C: DID 1.0 (2022) и Verifiable Credentials 2.0 (2025). Издатель не узнает, кому и когда показали удостоверение.",
                                       size=13, color=MUTED, align="ctr")])
slides.append(s)

# 5. Три модели
s = Slide()
frame(s, 5, "Модели цифровой идентичности", "Чем децентрализованная модель отличается от привычных")
cols = [
    ("Централизованная", "Своя учетная запись на каждом сайте",
     ["Десятки паролей и копии данных в каждой базе", "Утечка из любой базы бьет по человеку"], MUTED, PANEL),
    ("Федеративная", "Вход через Госуслуги или Google",
     ["Паролей меньше, но поставщик видит, куда и когда входит человек", "Сбой поставщика отключает все сервисы"], MUTED, PANEL),
    ("Децентрализованная", "Удостоверения в кошельке у человека",
     ["Подпись проверяется без издателя", "Издатель не видит, где предъявили удостоверение", "Можно показать «18+» без даты рождения", "Ключи можно потерять вместе с телефоном"], TEAL, "E6F4F2"),
]
cw = 3.9
for i, (t, sub, pts, col, bg) in enumerate(cols):
    x = ML + i * (cw + 0.22)
    s.box(x, 1.7, cw, 4.85, fill=bg, geom="roundRect", adj=5000)
    s.box(x, 1.7, cw, 0.1, fill=col)
    s.text(x + 0.3, 1.98, cw - 0.6, 0.5, [P(t, size=21, bold=True, color=NAVY if col == MUTED else TEAL)])
    s.text(x + 0.3, 2.55, cw - 0.6, 0.75, [P(sub, size=15, color=MUTED)])
    s.text(x + 0.3, 3.45, cw - 0.6, 2.9, [P(p, size=16, bullet=True, before=10) for p in pts])
slides.append(s)

# 6. Hype Cycle
s = Slide()
frame(s, 6, "Цикл зрелости Gartner", "Путь от моды на блокчейн к практике")
bx, by, bw, bh = 1.0, 1.75, 11.3, 3.75


def hype(t):
    return 0.95 * math.exp(-((t - 0.24) / 0.085) ** 2) + 0.55 / (1 + math.exp(-(t - 0.66) / 0.075)) + 0.05


pts = []
for i in range(121):
    t = i / 120
    pts.append((bx + t * bw, by + bh - hype(t) / 1.05 * bh))
s.line(bx, by + bh, bx + bw, by + bh, color=LINE, width=1)
s.line(bx, by - 0.1, bx, by + bh, color=LINE, width=1)
s.text(bx + 0.12, by - 0.2, 2.0, 0.3, [P("ожидания", size=12, color=MUTED)])
s.polyline(pts, color=NAVY, width=3.5)
phases = [(0.0, 0.17, "Технологический\nтриггер"), (0.17, 0.33, "Пик завышенных\nожиданий"), (0.33, 0.55, "Впадина\nразочарования"),
          (0.55, 0.80, "Склон\nпросвещения"), (0.80, 1.0, "Плато\nпродуктивности")]
for a, b, lab in phases:
    s.text(bx + a * bw, by + bh + 0.1, (b - a) * bw, 0.65, [P(l, size=12, color=MUTED, align="ctr") for l in lab.split("\n")])
marks = [(0.175, "2021", "Hype Cycle for Emerging Technologies: группа «инженерия доверия»", None, None, 1.75, "r"),
         (0.315, "2023", "Hype Cycle for Digital Identity: технология прошла пик", 0.35, -0.2, 3.1, "l"),
         (0.70, "2026", "по пересказу вендоров: склон просвещения", -0.2, -1.2, 3.1, "l")]
for t, yr, txt, dx, dy, tw, al in marks:
    px, py = bx + t * bw, by + bh - hype(t) / 1.05 * bh
    s.box(px - 0.14, py - 0.14, 0.28, 0.28, fill=AMBER, line=WHITE, geom="ellipse", line_w=2)
    if dx is None:
        tx, ty = px - 0.25 - tw, py - 1.35
    else:
        tx, ty = px + dx, py + dy
    s.text(tx, ty, tw, 1.2, [P(yr, size=16, bold=True, color=AMBER, align=al), P(txt, size=12, color=INK, align=al)])
s.box(ML, 6.33, SW - 2 * ML, 0.55, fill=PANEL, geom="roundRect", adj=15000, anchor="ctr", inset=0.15, paras=[
    P("Метод Gartner экспертный, полные отчеты платные: положение в 2023 и 2026 годах известно по цитатам компаний рынка", size=13, color=MUTED, align="ctr")])
slides.append(s)

# 7. Подходы и рынок
s = Slide()
frame(s, 7, "Обзор исследований", "Подходы к изучению и разброс рыночных оценок")
appr = [("Нормативный", "Кэмерон (2005), Аллен (2016): какой должна быть идентичность"),
        ("Технический", "Мюле и др. (2018), Преукшат и Рид (2021), Шардонг и Кустодио (2022): архитектура"),
        ("Аналитический", "Gartner, маркетинговые агентства: зрелость и объем рынка"),
        ("Социогуманитарный", "Васекин (2025), Карюк (2026): риски для личности и ее зависимость от инфраструктуры")]
y = 1.7
for name, desc in appr:
    s.box(ML, y, 0.08, 0.9, fill=TEAL)
    s.text(ML + 0.25, y - 0.02, 5.6, 0.95, [P(name, size=16, bold=True, color=NAVY), P(desc, size=13, color=INK, before=2)])
    y += 1.12
# диаграмма
gx, gy, gw = 7.15, 1.95, 4.6
s.text(gx - 0.1, 1.55, 5.8, 0.4, [P("Объем рынка в 2025 году, млрд $", size=14, bold=True, color=NAVY)])
data = [("IMARC", 1.87), ("Grand View", 3.65), ("Mordor", 4.89), ("Fortune BI", 11.28)]
for i, (lab, v) in enumerate(data):
    yy = gy + 0.25 + i * 0.85
    s.text(gx - 0.1, yy, 1.45, 0.5, [P(lab, size=13, color=INK, align="r")], anchor="ctr")
    bwid = v / 11.28 * (gw - 0.9)
    s.box(gx + 1.5, yy + 0.07, bwid, 0.38, fill=AMBER if i == 3 else TEAL)
    s.text(gx + 1.6 + bwid, yy, 0.9, 0.5, [P(f"{v:.2f}".replace(".", ","), size=13, bold=True, color=INK)], anchor="ctr")
s.box(gx - 0.1, 5.65, 5.65, 0.95, fill=AMBER_LIGHT, geom="roundRect", adj=12000, anchor="ctr", inset=0.15, paras=[
    P("Агентства по-разному очерчивают рынок, а число выданных и предъявленных удостоверений публикуют лишь отдельные государственные проекты.", size=13, color=INK)])
slides.append(s)

# 8. Государство
s = Slide()
frame(s, 8, "Государственное управление", "Государства внедряют технологию активнее бизнеса")
gov = [("Евросоюз", "eIDAS 2.0 (2024): каждая страна дает гражданам кошелек к 24.12.2026",
        "Италия открыла IT-Wallet 4 декабря, Германия планирует запуск 2 января 2027"),
       ("Бутан", "Национальная система SSI для ~800 тыс. жителей",
        "За два года система дважды сменила платформу и с 2025 года переезжает на Ethereum"),
       ("Швейцария", "Закон о государственном e-ID принят 28.09.2025: 50,39% «за»",
        "Первый вариант с частными выпускающими компаниями отклонили в 2021 году"),
       ("Россия", "Госуслуги ~120 млн пользователей, ЕБС ~9 млн (2025)",
        "«Цифровой ID» в MAX с сентября 2025 года показывает продавцу только нужное, выпускает и проверяет его государство")]
for i, (t, a, b) in enumerate(gov):
    col, row = i % 2, i // 2
    x = ML + col * 6.1
    y = 1.7 + row * 2.6
    accent = AMBER if t == "Россия" else TEAL
    s.box(x, y, 5.9, 2.35, fill=PANEL, geom="roundRect", adj=6000)
    s.box(x, y + 0.3, 0.09, 1.75, fill=accent)
    s.text(x + 0.35, y + 0.2, 5.3, 0.5, [P(t, size=20, bold=True, color=NAVY)])
    s.text(x + 0.35, y + 0.75, 5.3, 1.5, [P(a, size=15, color=INK), P(b, size=13, color=MUTED, before=8)])
slides.append(s)

# 9. Бизнес
s = Slide()
frame(s, 9, "Бизнес и менеджмент", "Где технология полезна компаниям")
biz = [("Банки и KYC", "Клиент один раз получает удостоверение и предъявляет его в другой организации без повторной проверки документов. Пока в основном пилоты."),
       ("Управление персоналом", "С 2023 года LinkedIn подтверждает место работы удостоверением сотрудника из Microsoft Entra Verified ID."),
       ("Розница", "X5: проверка возраста через «Цифровой ID» в MAX, с декабря 2025 года на всех кассах самообслуживания «Перекрестка»."),
       ("Информационная безопасность", "Gartner советует выдавать кошельки сотрудникам, чтобы упростить прием на работу и восстановление доступа.")]
for i, (t, d) in enumerate(biz):
    y = 1.65 + i * 1.02
    s.box(ML, y, 0.62, 0.62, fill=TEAL_LIGHT, geom="ellipse", anchor="ctr", inset=0,
          paras=[P(str(i + 1), size=18, bold=True, color=TEAL, align="ctr")])
    s.text(ML + 0.9, y - 0.06, 3.3, 0.8, [P(t, size=17, bold=True, color=NAVY)], anchor="ctr")
    s.text(ML + 4.25, y - 0.1, 7.9, 0.9, [P(d, size=14, color=INK)], anchor="ctr")
s.box(ML, 5.85, SW - 2 * ML, 0.95, fill=TEAL, geom="roundRect", adj=12000, anchor="ctr", inset=0.2, paras=[
    P([("Для менеджмента. ", {"bold": True}), ("Компания, которая не хранит лишние персональные данные, меньше тратит на их защиту. "
       "В России с 30.05.2025 за повторную утечку грозит оборотный штраф (420-ФЗ).", {})], size=15, color=WHITE)])
slides.append(s)

# 10. Риски
s = Slide()
frame(s, 10, "Недостатки и риски", "Главные риски связаны с организацией")
risks = [("Инфраструктура", "Сеть Sovrin, созданную для SSI, остановили в 2025 году, а Microsoft еще в 2023-м перешла с did:ion на did:web."),
         ("Ключи", "Если телефон потерян, а резервной копии нет, пропадают все удостоверения. Пожилым людям с этим сложнее."),
         ("Приватность", "Записи в публичном блокчейне не удаляются. Проект World, который сканирует радужку глаза, в 2025 году приостановили в Индонезии."),
         ("Доверие", "В Швейцарии против e-ID проголосовали 49,61%. В России вся инфраструктура у государства, и это усиливает опасения насчет контроля.")]
for i, (t, d) in enumerate(risks):
    col, row = i % 2, i // 2
    x = ML + col * 6.1
    y = 1.7 + row * 2.55
    s.box(x, y, 5.9, 2.3, fill=WHITE, line=LINE, geom="roundRect", adj=6000, line_w=1.25)
    s.box(x + 0.3, y + 0.3, 0.5, 0.5, fill=AMBER_LIGHT, geom="roundRect", adj=20000, anchor="ctr", inset=0,
          paras=[P("!", size=18, bold=True, color=AMBER, align="ctr")])
    s.text(x + 1.0, y + 0.27, 4.6, 0.55, [P(t, size=19, bold=True, color=NAVY)], anchor="ctr")
    s.text(x + 0.3, y + 0.95, 5.35, 1.3, [P(d, size=14, color=INK)])
slides.append(s)

# 11. Выводы
s = Slide()
frame(s, 11, "Выводы и прогноз", "Технология останется, но в упрощенном виде")
s.box(ML, 1.65, 5.9, 3.35, fill=PANEL, geom="roundRect", adj=5000, inset=0.3, paras=[
    P("Прогноз на 3–5 лет", size=18, bold=True, color=TEAL),
    P("Распределенный реестр уходит на второй план, на первом месте кошелек и выборочное раскрытие по стандартам W3C и ISO", size=15, bullet=True, before=10),
    P("Расти технология будет за счет государств: в ЕС через EUDI Wallet, в России через гибридную модель, где государство остается издателем", size=15, bullet=True, before=8)])
s.box(6.85, 1.65, 5.88, 3.35, fill="E6F4F2", geom="roundRect", adj=5000, inset=0.3, paras=[
    P("Позиция автора", size=18, bold=True, color=TEAL),
    P("Определение через DLT устарело, точнее говорить о контроле пользователя над своими удостоверениями", size=15, bullet=True, before=10),
    P("500 млн пользователей кошельков к 2026 году формально достижимы, но доля по-настоящему децентрализованных решений мала", size=15, bullet=True, before=8)])
s.text(ML, 5.2, SW - 2 * ML, 1.0, [
    P([("Открытые вопросы: ", {"bold": True, "color": NAVY}),
       ("кто отвечает за принятое поддельное удостоверение, как восстановить ключи без посредника, "
        "какую юридическую силу такие удостоверения имеют в России и что внедрение даст банкам и рознице.", {})], size=15, color=INK)])
s.text(ML, 6.3, SW - 2 * ML, 0.5, [P("Спасибо за внимание! Готов(а) ответить на вопросы.", size=18, bold=True, color=NAVY, align="ctr")])
slides.append(s)

assert len(slides) == TOTAL

# ---------- пакет ----------
THEME = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Referat">
<a:themeElements>
<a:clrScheme name="Referat"><a:dk1><a:srgbClr val="000000"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>
<a:dk2><a:srgbClr val="{NAVY}"/></a:dk2><a:lt2><a:srgbClr val="{PANEL}"/></a:lt2>
<a:accent1><a:srgbClr val="{TEAL}"/></a:accent1><a:accent2><a:srgbClr val="{AMBER}"/></a:accent2>
<a:accent3><a:srgbClr val="{MUTED}"/></a:accent3><a:accent4><a:srgbClr val="{NAVY}"/></a:accent4>
<a:accent5><a:srgbClr val="{TEAL_LIGHT}"/></a:accent5><a:accent6><a:srgbClr val="{AMBER_LIGHT}"/></a:accent6>
<a:hlink><a:srgbClr val="{TEAL}"/></a:hlink><a:folHlink><a:srgbClr val="{MUTED}"/></a:folHlink></a:clrScheme>
<a:fontScheme name="Referat"><a:majorFont><a:latin typeface="{FONT}"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>
<a:minorFont><a:latin typeface="{FONT}"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>
<a:fmtScheme name="Referat">
<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>
<a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>
<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>
<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>
</a:fmtScheme></a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>'''

EMPTY_TREE = ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
              '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree>')

MASTER = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster {NS}>'
          f'<p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>{EMPTY_TREE}</p:cSld>'
          '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
          'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
          '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
          '<p:txStyles><p:titleStyle><a:lvl1pPr><a:defRPr sz="3200"/></a:lvl1pPr></p:titleStyle>'
          '<p:bodyStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:bodyStyle>'
          '<p:otherStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:otherStyle></p:txStyles></p:sldMaster>')

LAYOUT = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout {NS} type="blank" preserve="1">'
          f'<p:cSld name="Blank">{EMPTY_TREE}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')

REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def rels(items):
    body = "".join(f'<Relationship Id="{i}" Type="{REL}/{t}" Target="{tg}"/>' for i, t, tg in items)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{body}</Relationships>')


def main():
    n = len(slides)
    pres_rels = [("rId1", "slideMaster", "slideMasters/slideMaster1.xml")]
    pres_rels += [(f"rId{i + 2}", "slide", f"slides/slide{i + 1}.xml") for i in range(n)]
    pres_rels += [(f"rId{n + 2}", "presProps", "presProps.xml"), (f"rId{n + 3}", "viewProps", "viewProps.xml"),
                  (f"rId{n + 4}", "theme", "theme/theme1.xml"), (f"rId{n + 5}", "tableStyles", "tableStyles.xml")]
    sld_ids = "".join(f'<p:sldId id="{256 + i}" r:id="rId{i + 2}"/>' for i in range(n))
    presentation = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentation {NS} saveSubsetFonts="1">'
                    '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
                    f'<p:sldIdLst>{sld_ids}</p:sldIdLst><p:sldSz cx="{W}" cy="{H}"/><p:notesSz cx="6858000" cy="9144000"/>'
                    '</p:presentation>')
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
          '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
          '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
          '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
          '<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>'
          '<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>'
          '<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
          + "".join(f'<Override PartName="/ppt/slides/slide{i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' for i in range(n))
          + '</Types>')
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels([("rId1", "officeDocument", "ppt/presentation.xml"),
                                        ("rId2", "../package/2006/relationships/metadata/core-properties", "docProps/core.xml"),
                                        ("rId3", "extended-properties", "docProps/app.xml")]).replace(
            f"{REL}/../package/2006/relationships/metadata/core-properties",
            "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties"))
        z.writestr("docProps/core.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Децентрализованная идентичность</dc:title><dc:language>ru-RU</dc:language></cp:coreProperties>')
        z.writestr("docProps/app.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application></Properties>')
        z.writestr("ppt/presentation.xml", presentation)
        z.writestr("ppt/_rels/presentation.xml.rels", rels(pres_rels))
        z.writestr("ppt/slideMasters/slideMaster1.xml", MASTER)
        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
                                                                         ("rId2", "theme", "../theme/theme1.xml")]))
        z.writestr("ppt/slideLayouts/slideLayout1.xml", LAYOUT)
        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]))
        z.writestr("ppt/theme/theme1.xml", THEME)
        z.writestr("ppt/presProps.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentationPr {NS}/>')
        z.writestr("ppt/viewProps.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:viewPr {NS}><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>')
        z.writestr("ppt/tableStyles.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>')
        for i, sl in enumerate(slides):
            z.writestr(f"ppt/slides/slide{i + 1}.xml", sl.xml())
            z.writestr(f"ppt/slides/_rels/slide{i + 1}.xml.rels", rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml")]))
    print("Готово:", OUT, "| слайдов:", n)


if __name__ == "__main__":
    main()
