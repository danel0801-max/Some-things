"""Презентация «Децентрализованная идентичность» в стиле страниц паспорта.

Запуск: python3 сборка_презентации.py  ->  ../презентация.pptx и превью.html рядом со скриптом.
Каждый слайд — «страница документа»: бумага с защитной розеткой (своя у каждой страницы),
двойная линейка под заголовком, поля «РУС / ENG», штампы и машиночитаемая строка внизу.
"""
import math
import random
from pathlib import Path

from движок import P, Slide, rosette, ribbon, save_html, save_pptx

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "презентация.pptx"

PAPER, FIELD = "F4EFE3", "EAE2CF"
INK, BURG, BLUE, GOLD = "1D1B22", "7B1E2C", "2B4A9B", "C8A35A"
MUTED, MRZ, GUIL = "6B6355", "A0977F", "D5C9AE"
G, C, A = "Georgia", "Courier New", "Arial"
SW, SH = 13.333, 7.5
L, R = 0.75, 12.6
TOTAL = 12


# ---------- общие элементы ----------
def mrz(n, slug):
    a = "DI<ITM<DECENTRALIZED<<IDENTITY<<" + slug
    b = f"PAGE{n:02d}<OF<{TOTAL}<<W3C<DID<VC<<GARTNER<HYPE<CYCLE"
    a = (a + "<" * 90)[:90]
    b = (b + "<" * 90)[:84] + "<<2026"
    return a, b


def guilloche(s, n, cx=12.75, cy=0.5, rad=1.45, color=GUIL, lw=0.6):
    rnd = random.Random(n * 7 + 3)
    Rr, rr = rnd.choice([(9, 4), (11, 4), (13, 5), (10, 3), (12, 5), (14, 5)])
    d = rnd.uniform(2.2, 3.6)
    base = rad / (Rr - rr + d)
    for k, sc in enumerate([1.0, 0.8, 0.6]):
        s.path([rosette(cx, cy, Rr, rr, d * (1 - 0.12 * k), base * sc, steps=1100)], color, lw)


def band(s, y=6.6, color=GUIL):
    for i in range(5):
        s.path([ribbon(L, R, y, 0.085, 2.4, i * 2 * math.pi / 5)], color, 0.55)


def frame(s, n, ru, en, title, slug, title_w=10.4):
    guilloche(s, n)
    band(s)
    s.text(L, 0.42, 10, 0.3, [P([(f"{n:02d}", {"color": BURG}), (f"   {ru} / {en}", {})], 10.5, C, MUTED, bold=True, spc=1.5)])
    s.text(L, 0.74, title_w, 0.95, [P(title, 28, G, INK)], anchor="m")
    s.line(L, 1.78, R, 1.78, BURG, 1.4)
    s.line(L, 1.84, R, 1.84, BURG, 0.5)
    a, b = mrz(n, slug)
    s.text(L, 6.8, R - L + 0.4, 0.5, [P(a, 10.5, C, MRZ, spc=3), P(b, 10.5, C, MRZ, spc=3)])


def label(s, x, y, w, ru, en, color=MUTED, size=9.5):
    s.text(x, y, w, 0.25, [P(f"{ru} / {en}", size, C, color, bold=True, spc=1)])


def stamp(s, cx, cy, w, h, lines, rot=-8, color=BLUE, geom="roundRect", sizes=None, alpha=0.9):
    sizes = sizes or [12] * len(lines)
    s.shape(cx - w / 2, cy - h / 2, w, h, fill=None, line=color, lw=2.6, line_alpha=alpha, geom=geom, adj=9000, rot=rot)
    s.shape(cx - w / 2 + 0.07, cy - h / 2 + 0.07, w - 0.14, h - 0.14, fill=None, line=color, lw=0.8, line_alpha=alpha,
            geom=geom, adj=9000, rot=rot)
    s.shape(cx - w / 2, cy - h / 2, w, h, rot=rot, anchor="m",
            paras=[P(t, sz, C, color, bold=True, align="c", spc=1) for t, sz in zip(lines, sizes)])


def perforated(s, x, y, w, h, fill=FIELD):
    s.shape(x, y, w, h, fill=fill)
    s.line(x + 0.55, y + 0.12, x + 0.55, y + h - 0.12, MUTED, 0.9, dash="sysDot")


slides = []

# ================= 1. Титул: «страница данных» =================
s = Slide(PAPER)
guilloche(s, 1, cx=2.35, cy=3.55, rad=1.95, color="DCCFB2", lw=0.55)
band(s, y=6.62)
s.text(L, 0.45, 11.5, 0.3, [P("ЦИФРОВАЯ ИДЕНТИЧНОСТЬ / DIGITAL IDENTITY   ·   АНАЛИТИЧЕСКИЙ ИССЛЕДОВАТЕЛЬСКИЙ ПРОЕКТ", 10.5, C, BURG, bold=True, spc=1.5)])
s.line(L, 0.86, R, 0.86, BURG, 1.4)
s.line(L, 0.92, R, 0.92, BURG, 0.5)
# «фото» -> отпечаток из гребней
px, py, pw, ph = 0.95, 1.45, 2.8, 3.55
s.shape(px, py, pw, ph, fill="EFE7D6", line=MUTED, lw=0.75)
cxp, cyp = px + pw / 2, py + ph / 2 + 0.1
ridges = []
for k in range(1, 15):
    rx, ry = 0.08 * k + 0.05, 0.105 * k + 0.06
    a0 = 0.35 + 0.23 * (k % 3)
    pts = []
    for i in range(121):
        t = a0 + (2 * math.pi - 0.75) * i / 120
        wob = 1 + 0.035 * math.sin(5 * t + k)
        pts.append((cxp + rx * wob * math.cos(t), cyp + ry * wob * math.sin(t) - 0.02 * k))
    ridges.append(pts)
s.path(ridges, BURG, 1.1, alpha=0.85)
s.text(px, py + ph + 0.08, pw, 0.25, [P("ВЛАДЕЛЕЦ ХРАНИТ САМ", 9, C, MUTED, bold=True, align="c", spc=1)])
# поля
x0 = 4.35
label(s, x0, 1.45, 6, "ТЕМА", "SUBJECT")
s.text(x0, 1.72, 8.2, 1.95, [P("Децентрализованная идентичность", 38, G, INK, line=0.95),
                              P("Decentralized Identity и ее применение в менеджменте и государственном управлении", 19, G, MUTED,
                                italic=True, before=8)])
fields = [(x0, 4.0, "ВЛАДЕЛЕЦ", "HOLDER", "[Фамилия Имя Отчество]"),
          (x0 + 4.3, 4.0, "ГРУППА", "GROUP", "[номер группы]"),
          (x0, 4.85, "ИЗДАТЕЛЬ", "ISSUER", "[Название университета], [факультет]"),
          (x0, 5.7, "ДИСЦИПЛИНА", "COURSE", "Информационные технологии в менеджменте"),
          (x0 + 6.0, 5.7, "ВЫДАНО", "ISSUED", "2026")]
for x, y, ru, en, v in fields:
    label(s, x, y, 5, ru, en)
    s.text(x, y + 0.26, 6.5, 0.4, [P(v, 17, G, INK)])
stamp(s, 11.55, 4.45, 1.75, 1.75, ["VERIFIED", "W3C VC 2.0", "15.05.2025"], rot=-12, geom="ellipse", sizes=[13, 10, 10])
a, b = mrz(1, "TITLE")
s.text(L, 6.8, R - L + 0.4, 0.5, [P(a, 10.5, C, MRZ, spc=3), P(b, 10.5, C, MRZ, spc=3)])
slides.append(s)

# ================= 2. Актуальность =================
s = Slide(PAPER)
frame(s, 2, "АКТУАЛЬНОСТЬ", "WHY NOW", "Сведения о нас лежат в чужих базах и утекают", "LEAKS")
cards = [("2024", "135 утечек", "около 710 млн", "записей о россиянах попали в открытый доступ", "Роскомнадзор"),
         ("2025", "118 утечек", "более 52 млн", "записей: утечек меньше, но они не прекратились", "Роскомнадзор"),
         ("2025", "в мире", "4,44 млн $", "средний ущерб компании от одной утечки, в США больше 10 млн $", "IBM")]
for i, (yr, sub, big, txt, src) in enumerate(cards):
    x, y, w, h = L + i * 3.98, 2.15, 3.78, 2.55
    perforated(s, x, y, w, h)
    s.text(x + 0.05, y, 0.45, h, [P(yr, 11, C, BURG, bold=True, align="c")], anchor="m", rot=0)
    s.text(x + 0.75, y + 0.2, w - 0.9, 0.3, [P(sub.upper(), 10, C, MUTED, bold=True, spc=1)])
    s.text(x + 0.75, y + 0.52, w - 0.9, 0.75, [P(big, 27, G, BURG if i < 2 else INK)])
    s.text(x + 0.75, y + 1.3, w - 0.9, 0.95, [P(txt, 14, G, INK)])
    s.text(x + 0.75, y + h - 0.38, w - 0.9, 0.3, [P("источник: " + src, 10, C, MUTED)])
label(s, L, 5.0, 4, "ЦЕЛЬ РАБОТЫ", "PURPOSE", BURG)
s.text(L, 5.28, 8.3, 1.1, [P("Понять, как устроена децентрализованная идентичность, где ее уже применяют бизнес и государство "
                              "и сбылся ли прогноз Gartner о 500 млн пользователей кошельков к 2026 году", 16, G, INK)])
stamp(s, 11.0, 5.65, 2.55, 0.95, ["ПРОГНОЗ НА 2026", "500 000 000"], rot=-6, sizes=[10, 17])
slides.append(s)

# ================= 3. Три модели =================
s = Slide(PAPER)
frame(s, 3, "МОДЕЛИ", "MODELS", "Три способа доказать в сети, кто вы", "MODELS")
cols = [("Централизованная", "свой логин на каждом сайте",
         "Десятки паролей, а копии данных лежат в каждой базе. Утечка любой из них бьет по человеку."),
        ("Федеративная", "вход через Госуслуги, Сбер ID, Google",
         "Паролей меньше, но провайдер видит, где и когда вы входите, и его сбой отключает все сервисы."),
        ("Децентрализованная", "удостоверения в кошельке у человека",
         "Подпись проверяют без издателя, а показывают только нужное. Цена свободы: ключи хранит сам владелец.")]
for i, (t, sub, txt) in enumerate(cols):
    x, w = L + i * 3.98, 3.78
    hl = i == 2
    s.shape(x, 2.1, w, 4.25, fill="EFE5E2" if hl else FIELD, line=BURG if hl else None, lw=1.2)
    # мини-схема
    ox, oy = x + w / 2, 3.0
    if i == 0:
        for k in range(5):
            ang = -math.pi / 2 + k * 2 * math.pi / 5
            bx, by = ox + 1.05 * math.cos(ang), oy + 0.62 * math.sin(ang)
            s.line(ox, oy, bx, by, MUTED, 0.9)
            s.shape(bx - 0.17, by - 0.14, 0.34, 0.28, fill=PAPER, line=BURG, lw=1.0)
            s.text(bx - 0.17, by - 0.14, 0.34, 0.28, [P("ID", 7.5, C, BURG, bold=True, align="c")], anchor="m")
        s.shape(ox - 0.13, oy - 0.13, 0.26, 0.26, fill=INK, geom="ellipse")
    elif i == 1:
        s.line(ox - 1.2, oy, ox - 0.2, oy, MUTED, 1.0)
        s.shape(ox - 1.33, oy - 0.13, 0.26, 0.26, fill=INK, geom="ellipse")
        s.shape(ox - 0.22, oy - 0.22, 0.44, 0.44, fill=BURG, geom="ellipse")
        for k in range(4):
            by = oy - 0.6 + k * 0.4
            s.line(ox + 0.2, oy, ox + 1.05, by, MUTED, 0.9)
            s.shape(ox + 1.05, by - 0.1, 0.24, 0.2, fill=PAPER, line=MUTED, lw=0.9)
        s.text(ox - 0.7, oy + 0.3, 1.4, 0.3, [P("видит все входы", 9, C, BURG, bold=True, align="c")])
    else:
        s.shape(ox - 0.55, oy - 0.32, 0.62, 0.64, fill=PAPER, line=INK, lw=1.2, geom="roundRect", adj=15000)
        for k in range(3):
            s.shape(ox - 0.47, oy - 0.22 + k * 0.17, 0.46, 0.11, fill=[BURG, BLUE, MUTED][k])
        s.line(ox + 0.12, oy, ox + 0.95, oy, BLUE, 1.2, dash="dash")
        s.shape(ox + 0.95, oy - 0.14, 0.3, 0.28, fill=PAPER, line=BLUE, lw=1.0)
        s.text(ox - 0.9, oy + 0.38, 1.9, 0.3, [P("показать «18+»", 9, C, BLUE, bold=True, align="c")])
    s.text(x + 0.3, 3.95, w - 0.6, 0.45, [P(t, 18.5, G, BURG if hl else INK, bold=hl)])
    s.text(x + 0.3, 4.4, w - 0.6, 0.35, [P(sub, 11, C, MUTED, bold=True)])
    s.text(x + 0.3, 4.85, w - 0.6, 1.4, [P(txt, 14, G, INK)])
slides.append(s)

# ================= 4. Как работает =================
s = Slide(PAPER)
frame(s, 4, "УСТРОЙСТВО", "HOW IT WORKS", "Три роли и одна подпись", "ROLES")
NW = 2.95
nodes = [(L, 2.2, "ИЗДАТЕЛЬ", "ISSUER", "вуз, банк, госорган", "выпускает удостоверение и подписывает его"),
         (L + 2.55, 4.3, "ВЛАДЕЛЕЦ", "HOLDER", "кошелек в смартфоне", "сам решает, кому и что показать"),
         (L + 5.1, 2.2, "ПРОВЕРЯЮЩИЙ", "VERIFIER", "магазин, работодатель", "сверяет подпись по открытому ключу издателя")]
for x, y, ru, en, who, what in nodes:
    s.shape(x, y, NW, 1.7, fill=FIELD)
    label(s, x + 0.18, y + 0.14, 2.7, ru, en, BURG)
    s.text(x + 0.18, y + 0.42, 2.7, 0.35, [P(who, 14.5, G, INK, bold=True)])
    s.text(x + 0.18, y + 0.8, 2.6, 0.85, [P(what, 12.5, G, INK)])
s.line(L + 1.2, 3.9, L + 2.55, 4.75, BURG, 1.6)
s.line(L + 5.5, 4.75, L + 6.6, 3.9, BLUE, 1.6, dash="dash")
s.text(L, 4.45, 2.0, 0.3, [P("1 · выдает", 11, C, BURG, bold=True, align="r")])
s.text(L + 6.75, 4.1, 1.6, 0.3, [P("2 · предъявляет", 11, C, BLUE, bold=True)])
s.line(L + NW, 2.75, L + 5.1, 2.75, MUTED, 0.9, dash="sysDot")
s.text(L + NW, 2.3, 5.1 - NW, 0.45, [P("3 · издателю не звонят", 9.5, C, MUTED, bold=True, align="c")])
# справа: удостоверение с выборочным раскрытием
cx0, cy0 = 9.05, 2.2
s.shape(cx0, cy0, 3.55, 2.75, fill="FBF8F1", line=INK, lw=1.0, geom="roundRect", adj=6000)
s.text(cx0 + 0.22, cy0 + 0.15, 3.2, 0.3, [P("VERIFIABLE CREDENTIAL", 10, C, BURG, bold=True, spc=1)])
rows = [("ВОЗРАСТ", "18+", INK), ("ДАТА РОЖДЕНИЯ", None, None), ("АДРЕС", None, None), ("ПОДПИСЬ", "проверена", BLUE)]
for k, (lab, val, col) in enumerate(rows):
    yy = cy0 + 0.6 + k * 0.5
    s.text(cx0 + 0.22, yy, 1.6, 0.3, [P(lab, 9, C, MUTED, bold=True)])
    if val:
        s.text(cx0 + 1.85, yy - 0.06, 1.6, 0.35, [P(val, 15, G, col, bold=True)])
    else:
        s.shape(cx0 + 1.85, yy, 1.45, 0.2, fill=INK)
s.text(cx0, cy0 + 2.85, 3.55, 0.5, [P("Выборочное раскрытие: факт есть, лишних данных нет", 11.5, G, MUTED, italic=True, align="c")])
# стандарты
s.shape(L, 6.0, R - L, 0.5, fill=None)
s.text(L, 6.05, R - L, 0.4, [P([("СТАНДАРТЫ W3C  ", {"font": C, "bold": True, "color": BURG, "size": 10.5}),
                                ("DID 1.0 — рекомендация с 19.07.2022   ·   Verifiable Credentials 2.0 — с 15.05.2025", {})],
                               13, G, INK)])
slides.append(s)

# ================= 5. Hype Cycle =================
s = Slide(PAPER)
frame(s, 5, "ЦИКЛ ЗРЕЛОСТИ", "HYPE CYCLE", "За пять лет от новинки до склона просвещения", "GARTNER")
bx, by, bw, bh = 1.0, 2.05, 11.4, 2.65


def hype(t):
    return 0.95 * math.exp(-((t - 0.22) / 0.085) ** 2) + 0.55 / (1 + math.exp(-(t - 0.66) / 0.075)) + 0.05


def hp(t, off=0.0):
    return bx + t * bw, by + bh - hype(t) / 1.05 * bh + off


for k in range(5):
    s.path([[hp(i / 160, (k - 2) * 0.035) for i in range(161)]], BURG if k == 2 else GUIL, 2.4 if k == 2 else 0.7)
s.line(bx, by + bh + 0.05, bx + bw, by + bh + 0.05, MUTED, 0.75)
phases = [(0.0, 0.15, "ТРИГГЕР"), (0.15, 0.33, "ПИК ОЖИДАНИЙ"), (0.33, 0.55, "ВПАДИНА"), (0.55, 0.8, "СКЛОН ПРОСВЕЩЕНИЯ"),
          (0.8, 1.0, "ПЛАТО")]
for a, b, lab in phases:
    s.text(bx + a * bw, by + bh + 0.12, (b - a) * bw, 0.3, [P(lab, 9.5, C, MUTED, bold=True, align="c", spc=0.5)])
marks = [(0.16, "2021", "Emerging Technologies: группа «Инженерия доверия», рядом с NFT и DeFi", -0.95, -0.2),
         (0.37, "2023", "Digital Identity: пик ожиданий пройден, по данным Microsoft", 0.2, -0.5),
         (0.69, "2026", "Digital Identity: склон просвещения, по данным 1Kosmos", -0.95, -0.5)]
for k, (t, yr, txt, dx, dy) in enumerate(marks):
    px_, py_ = hp(t)
    s.shape(px_ - 0.13, py_ - 0.13, 0.26, 0.26, fill=PAPER, line=BLUE, lw=2.2, geom="ellipse")
    s.text(px_ + dx, py_ + dy, 0.8, 0.4, [P(yr, 18, G, BLUE, bold=True)])
    lx = L + k * 3.98
    s.text(lx, 5.15, 0.75, 0.4, [P(yr, 15, G, BLUE, bold=True)])
    s.text(lx + 0.75, 5.17, 3.0, 0.7, [P(txt, 12, G, INK)])
s.shape(L, 5.95, R - L, 0.5, fill=FIELD, anchor="m", inset=0.15, paras=[
    P([("ОГОВОРКА  ", {"font": C, "bold": True, "color": BURG, "size": 10}),
       ("отчеты Gartner платные: 2023 и 2026 годы известны по пересказам компаний, которые сами продают такие решения", {})],
      12.5, G, INK)])
slides.append(s)

# ================= 6. Подходы и рынок =================
s = Slide(PAPER)
frame(s, 6, "ИССЛЕДОВАНИЯ", "LITERATURE", "Четыре подхода и рынок без общей мерки", "APPROACHES")
appr = [("НОРМАТИВНЫЙ", "Кэмерон 2005, Аллен 2016", "какой должна быть идентичность: 7 законов, 10 принципов"),
        ("ТЕХНИЧЕСКИЙ", "Мюле 2018, Преукшат и Рид 2021, Шардонг 2022", "архитектура, кошельки, рамки доверия"),
        ("АНАЛИТИЧЕСКИЙ", "Gartner, маркетинговые агентства", "зрелость и объем рынка"),
        ("СОЦИОГУМАНИТАРНЫЙ", "Васекин 2025, Карюк 2026", "риски для личности: контроль, новая уязвимость")]
for k, (t, who, what) in enumerate(appr):
    y = 2.1 + k * 1.02
    s.line(L, y + 0.05, L, y + 0.85, BURG, 2.5)
    s.text(L + 0.2, y, 5.6, 0.3, [P(t, 10.5, C, BURG, bold=True, spc=1)])
    s.text(L + 0.2, y + 0.28, 5.6, 0.3, [P(who, 14, G, INK, bold=True)])
    s.text(L + 0.2, y + 0.58, 5.6, 0.3, [P(what, 12.5, G, MUTED)])
gx = 7.05
label(s, gx, 2.1, 5.5, "ОБЪЕМ РЫНКА В 2025 ГОДУ, МЛРД $", "MARKET", BURG)
data = [("IMARC Group", 1.87), ("Grand View Research", 3.65), ("Mordor Intelligence", 4.89), ("Fortune Business Insights", 11.28)]
for k, (lab, v) in enumerate(data):
    y = 2.5 + k * 0.72
    s.text(gx, y, 2.5, 0.3, [P(lab, 11, G, INK)])
    bwid = v / 11.28 * 3.6
    # штриховка вместо заливки
    s.shape(gx, y + 0.3, bwid, 0.26, fill=FIELD, line=BURG if k == 3 else MUTED, lw=0.9)
    hatch = [[(gx + j * 0.09, y + 0.56), (gx + j * 0.09 + 0.18, y + 0.3)] for j in range(int(bwid / 0.09) - 1)]
    s.path(hatch, BURG if k == 3 else MUTED, 0.6)
    s.text(gx + bwid + 0.12, y + 0.24, 1.0, 0.35, [P(f"{v:.2f}".replace(".", ","), 14, G, INK, bold=True)])
stamp(s, 11.6, 3.05, 1.45, 1.05, ["РАЗБРОС", "×6"], rot=-9, color=BURG, sizes=[10, 24])
s.shape(gx, 5.45, R - gx, 0.95, fill=FIELD, anchor="m", inset=0.15, paras=[
    P("Агентства по-разному очерчивают рынок. Общее слабое место всех подходов — измерение: "
      "сколько удостоверений выдано и предъявлено, публикуют лишь отдельные государства", 12, G, INK)])
slides.append(s)

# ================= 7. Государство: «визовая страница» =================
s = Slide(PAPER)
frame(s, 7, "ГОСУДАРСТВО", "GOVERNMENT", "Государства ставят штампы раньше бизнеса", "VISAS")
gov = [("EU", ["EU · eIDAS 2.0", "СРОК", "24.12.2026"], "roundRect", -7, BLUE,
        "Каждая страна ЕС дает гражданам кошелек EUDI Wallet, с конца 2027 года банки обязаны его принимать. Италия запустила свой 4 декабря, Германия планирует 2 января 2027-го"),
       ("BT", ["BHUTAN", "≈800 000", "ЖИТЕЛЕЙ"], "ellipse", 8, BURG,
        "Национальная система на принципах SSI сменила три платформы: Hyperledger Indy, Polygon (08.2024), Ethereum (с 10.2025)"),
       ("CH", ["SCHWEIZ · e-ID", "50,39% ЗА", "28.09.2025"], "octagon", -4, BLUE,
        "Закон приняли со второй попытки: первый, где e-ID выдавали частные компании, отклонили в 2021 году. Хранение в приложении swiyu"),
       ("RU", ["РОССИЯ", "≈120 МЛН", "ГОСУСЛУГИ"], "roundRect", 6, BURG,
        "ЕБС около 9 млн человек. «Цифровой ID» в MAX показывает продавцу только «18+», но хранение и проверка у государства")]
for k, (code, lines, geom, rot, col, txt) in enumerate(gov):
    cxs, cys = (L + 1.2 + (k % 2) * 6.05), (3.05 + (k // 2) * 2.2)
    stamp(s, cxs, cys, 2.15, 1.35 if geom != "ellipse" else 1.6, lines, rot=rot, color=col, geom=geom, sizes=[10, 17, 10])
    s.text(cxs + 1.4, cys - 0.95, 3.4 if k % 2 == 0 else 3.2, 1.9, [P(txt, 13, G, INK)], anchor="m")
slides.append(s)

# ================= 8. Бизнес: «посадочные талоны» =================
s = Slide(PAPER)
frame(s, 8, "БИЗНЕС", "BUSINESS", "Где технология уже экономит компаниям время и деньги", "BUSINESS", title_w=11.2)
biz = [("KYC", "БАНКИ", "Клиент получает удостоверение в одном банке и предъявляет в другом без повторной проверки документов. Пока это пилоты"),
       ("HR", "ПЕРСОНАЛ", "LinkedIn с апреля 2023 года подтверждает место работы удостоверением сотрудника от Microsoft Entra Verified ID"),
       ("18+", "РОЗНИЦА", "X5: пилот в «Пятерочке» и «Перекрестке» (09.2025), с декабря 2025 года все кассы самообслуживания «Перекрестка»"),
       ("TSA", "ТРАНСПОРТ", "С ноября 2025 года цифровое удостоверение на основе паспорта в Apple Wallet принимают более чем в 250 аэропортах США")]
for k, (code, area, txt) in enumerate(biz):
    x, y, w, h = L + (k % 2) * 6.0, 2.1 + (k // 2) * 2.1, 5.8, 1.85
    s.shape(x, y, w, h, fill=FIELD)
    s.line(x + 1.45, y + 0.12, x + 1.45, y + h - 0.12, MUTED, 0.9, dash="sysDot")
    s.shape(x + 1.33, y - 0.12, 0.24, 0.24, fill=PAPER, geom="ellipse")
    s.shape(x + 1.33, y + h - 0.12, 0.24, 0.24, fill=PAPER, geom="ellipse")
    s.text(x, y + 0.35, 1.45, 0.6, [P(code, 24, G, BURG, bold=True, align="c")])
    s.text(x, y + 1.05, 1.45, 0.3, [P(area, 9.5, C, MUTED, bold=True, align="c", spc=1)])
    s.text(x + 1.7, y + 0.15, w - 1.9, h - 0.3, [P(txt, 13.5, G, INK)], anchor="m")
slides.append(s)

# ================= 9. Что меняется =================
s = Slide(PAPER)
frame(s, 9, "ПОСЛЕДСТВИЯ", "IMPACT", "Данные переезжают от компании к человеку", "IMPACT")
s.text(L, 2.05, 3.0, 0.5, [P("КОМПАНИЯ", 14, C, MUTED, bold=True, spc=2)], anchor="m")
s.text(R - 3.0, 2.05, 3.0, 0.5, [P("ЧЕЛОВЕК", 14, C, BURG, bold=True, spc=2, align="r")], anchor="m")
for k in range(3):
    s.line(L + 2.2, 2.2 + k * 0.1, R - 2.0, 2.2 + k * 0.1, BURG if k == 1 else GUIL, 1.6 if k == 1 else 0.7)
s.path([[(R - 2.15, 2.12), (R - 1.92, 2.3), (R - 2.15, 2.48)]], BURG, 1.6)
cols = [("ЭКОНОМИКА И БИЗНЕС", "ECONOMY",
         ["Меньше лишних данных — меньше ущерб от утечки: в США в среднем больше 10 млн $ за случай",
          "В России с 30.05.2025 за повторную утечку грозит оборотный штраф"]),
        ("ОБЩЕСТВО", "SOCIETY",
         ["Человек сам решает, что показать: «18+» без даты рождения",
          "Но нужна цифровая грамотность, а она есть не у всех (Н.Н. Карюк)"]),
        ("ГОСУПРАВЛЕНИЕ", "GOVERNMENT",
         ["Государство становится издателем удостоверений: EUDI Wallet, швейцарский e-ID",
          "Россия добавляет выборочное раскрытие к централизованной модели"])]
for k, (ru, en, pts) in enumerate(cols):
    x, w = L + k * 3.98, 3.78
    s.shape(x, 2.8, w, 2.85, fill=FIELD)
    label(s, x + 0.25, 2.95, w - 0.4, ru, en, BURG, 10)
    s.text(x + 0.25, 3.35, w - 0.5, 2.25, [P(p, 15, G, INK, before=0 if j == 0 else 12) for j, p in enumerate(pts)])
s.text(L, 5.85, R - L, 0.55, [P([("ДЛЯ МЕНЕДЖМЕНТА  ", {"font": C, "bold": True, "color": BURG, "size": 10.5}),
                                ("чем меньше персональных данных хранит компания, тем меньше она тратит на их защиту и теряет при утечке", {})],
                               14, G, INK)], anchor="m")
slides.append(s)

# ================= 10. Риски =================
s = Slide(PAPER)
frame(s, 10, "РИСКИ", "RISKS", "Слабые места: сети, ключи и доверие людей", "RISKS")
risks = [("ИНФРАСТРУКТУРА", "Фонд Sovrin предупредил, что сеть для SSI, вероятно, закроется до 31.03.2025. Microsoft еще в 2023-м ушла с did:ion", True),
         ("КЛЮЧИ", "Потерянный смартфон без резервной копии — потерянные удостоверения. Восстановить без посредника пока нельзя", False),
         ("ПРИВАТНОСТЬ", "Блокчейн ничего не удаляет. Проект World, сканирующий радужку, в 2025 году остановили в Индонезии", False),
         ("НЕРАВЕНСТВО", "Самосуверенность требует цифровых навыков, которых у части людей нет", False),
         ("ДОВЕРИЕ", "В Швейцарии 49,61% голосовали против e-ID, хотя он бесплатный и необязательный", False)]
pos = [(L, 2.1, 3.85), (L + 4.03, 2.1, 3.85), (L + 8.06, 2.1, 3.79), (L, 4.3, 5.85), (L + 6.03, 4.3, 5.82)]
for (t, txt, ann), (x, y, w) in zip(risks, pos):
    h = 2.0
    s.shape(x, y, w, h, fill=FIELD)
    s.text(x + 0.25, y + 0.18, w - 0.5, 0.3, [P(t, 11, C, BURG, bold=True, spc=1.5)])
    s.text(x + 0.25, y + 0.55, w - 0.5, h - 0.65, [P(txt, 14.5, G, INK)])
    if ann:
        stamp(s, x + w - 1.0, y + h - 0.32, 1.75, 0.46, ["АННУЛИРОВАНО"], rot=-7, color=BURG, sizes=[10], alpha=0.85)
slides.append(s)

# ================= 11. Прогноз =================
s = Slide(PAPER)
frame(s, 11, "ПРОГНОЗ", "FORECAST", "Кошельков будет больше, блокчейна меньше", "FORECAST")
label(s, L, 2.1, 5, "ПРОГНОЗ GARTNER НА 2026 ГОД", "CLAIM", BURG)
s.text(L, 2.35, 5.4, 0.9, [P("500 000 000", 44, G, INK)])
s.text(L, 3.25, 5.0, 1.3, [P("пользователей кошельков. Проверить пока нельзя: итогов за 2026 год нет, "
                              "а с MAX и Apple Wallet цифра достижима, но настоящих децентрализованных решений среди них мало", 13.5, G, INK)])
stamp(s, 4.6, 5.25, 2.6, 0.85, ["НА ПРОВЕРКЕ", "ДАННЫХ ЗА 2026 НЕТ"], rot=-5, sizes=[14, 9.5])
label(s, 6.7, 2.1, 5.5, "ТЕНДЕНЦИИ НА 3–5 ЛЕТ", "TRENDS", BURG)
trends = [("01", "Кошельков станет больше, прежде всего за счет EUDI Wallet"),
          ("02", "Публичные блокчейны уступят место простым решениям вроде did:web"),
          ("03", "Суть технологии — хранение у пользователя и выборочное раскрытие по стандартам W3C и ISO"),
          ("04", "Россия придет к гибриду: государство-издатель плюс инструменты выборочного раскрытия")]
for k, (no, txt) in enumerate(trends):
    y = 2.45 + k * 0.93
    s.text(6.7, y, 0.7, 0.5, [P(no, 20, G, BURG)])
    s.text(7.45, y + 0.03, 5.15, 0.85, [P(txt, 13.5, G, INK)])
    if k < 3:
        s.line(7.45, y + 0.86, R, y + 0.86, GUIL, 0.75)
slides.append(s)

# ================= 12. Обложка: выводы =================
s = Slide(BURG)
for k, sc in enumerate([1.0, 0.78, 0.56]):
    s.path([rosette(11.3, 3.7, 13, 5, 3.1 * (1 - 0.1 * k), 2.6 / 11.1 * sc, steps=1300)], "9A3443", 0.7)
s.text(L, 0.45, 11, 0.3, [P("12   ВЫВОДЫ / CONCLUSION", 10.5, C, GOLD, bold=True, spc=1.5)])
s.line(L, 0.86, R, 0.86, GOLD, 1.4)
s.line(L, 0.92, R, 0.92, GOLD, 0.5)
s.text(L, 1.15, 8.4, 1.5, [P("Технология закрепится в упрощенном виде: государство как главный издатель, кошелек в смартфоне, "
                              "без обязательного блокчейна", 24, G, "F6EBD9")])
concl = [("ЧТО ЭТО", "пользователь хранит подписанные удостоверения и сам решает, кому их показать"),
         ("ГДЕ РАБОТАЕТ", "ЕС, Бутан, Швейцария; в бизнесе KYC, HR, проверка возраста"),
         ("ЧЕМ ОПАСНО", "закрытие сетей, потеря ключей, приватность, недоверие"),
         ("ПОЗИЦИЯ АВТОРА", "определять технологию через блокчейн уже неточно; точнее через контроль человека над данными")]
for k, (t, txt) in enumerate(concl):
    y = 2.95 + k * 0.72
    s.text(L, y, 2.4, 0.3, [P(t, 10.5, C, GOLD, bold=True, spc=1)])
    s.text(L + 2.45, y - 0.05, 6.3, 0.65, [P(txt, 14, G, "F6EBD9")])
s.text(L, 5.95, 8.4, 0.5, [P("Открытые вопросы: кто отвечает за принятое поддельное удостоверение и какую силу оно имеет в России",
                              12.5, G, "E3C9A8", italic=True)])
s.shape(9.95, 2.7, 2.7, 2.0, anchor="m", paras=[P("ВОПРОСЫ?", 30, G, GOLD, align="c"), P("QUESTIONS", 10.5, C, GOLD, bold=True, align="c", spc=3, before=4)])
a, b = mrz(12, "END")
s.text(L, 6.8, R - L + 0.4, 0.5, [P(a, 10.5, C, "B0707A", spc=3), P(b, 10.5, C, "B0707A", spc=3)])
slides.append(s)

assert len(slides) == TOTAL
save_pptx(slides, OUT, "Децентрализованная идентичность", [INK, BURG, PAPER, BLUE, MUTED, GOLD], G)
save_html(slides, HERE / "превью.html")
print("Готово:", OUT, "| слайдов:", len(slides))
