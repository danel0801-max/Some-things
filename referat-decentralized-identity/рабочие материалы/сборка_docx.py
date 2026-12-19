"""Собирает реферат_итог.docx из итог.md без сторонних библиотек.

Оформление по методичке: Times New Roman 14, интервал 1,15, отступ 1,25 см, по ширине,
интервалы между абзацами 0, названия разделов прописными по центру, пустая строка после,
номер страницы внизу по центру, на титуле номера нет. Поля по humanize.md: 30/15/20/20 мм.
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
SRC = HERE / "итог.md"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "реферат_итог.docx"

ACCESS = "(дата обращения: 15.12.2026)"
BIB = {
    "rkn": f"В России в 2025 году количество утечек персональных данных снизилось до 118 [Электронный ресурс] // WWW1.RU. – 2026. – 22 янв. – Режим доступа: https://www1.ru/news/2026/01/22/v-rossii-v-2025-godu-kolicestvo-utecek-personalnyx-dannyx-snizilos-do-118.amp.html {ACCESS}.",
    "ibm": f"IBM Report: 13% of Organizations Reported Breaches of AI Models or Applications, 97% of Which Reported Lacking Proper AI Access Controls [Электронный ресурс] // IBM Newsroom. – 2025. – 30 July. – Режим доступа: https://newsroom.ibm.com/2025-07-30-ibm-report-13-of-organizations-reported-breaches-of-ai-models-or-applications,-97-of-which-reported-lacking-proper-ai-access-controls {ACCESS}.",
    "g2021": f"Gartner Identifies Key Emerging Technologies Spurring Innovation Through Trust, Growth and Change [Электронный ресурс] // Gartner Newsroom. – 2021. – 23 Aug. – Режим доступа: https://www.gartner.com/en/newsroom/press-releases/2021-08-23-gartner-identifies-key-emerging-technologies-spurring-innovation-through-trust-growth-and-change {ACCESS}.",
    "g2024": f"Gartner Predicts At Least 500 Million Smartphone Users Will Be Using a Digital Identity Wallet by 2026 [Электронный ресурс] // Gartner Newsroom. – 2024. – 24 Sept. – Режим доступа: https://www.gartner.com/en/newsroom/press-releases/2024-09-24-gartner-predicts-at-least-500-million-smartphone-users-will-be-using-a-digital-identity-wallet-by-2026 {ACCESS}.",
    "hype": f"Gartner Hype Cycle [Электронный ресурс] // Gartner, Inc. – Режим доступа: https://www.gartner.com/en/research/methodologies/gartner-hype-cycle {ACCESS}.",
    "did": f"Decentralized Identifiers (DIDs) v1.0. Core architecture, data model, and representations [Электронный ресурс] : W3C Recommendation 19 July 2022 / M. Sporny, D. Longley, M. Sabadello [et al.]. – Режим доступа: https://www.w3.org/TR/did-core/ {ACCESS}.",
    "vc": f"Verifiable Credentials Data Model v2.0 [Электронный ресурс] : W3C Recommendation 15 May 2025 / M. Sporny [et al.]. – Режим доступа: https://www.w3.org/TR/2025/REC-vc-data-model-2.0-20250515/ {ACCESS}.",
    "ms2023": f"Hype Cycle for Digital Identity, 2023 [Электронный ресурс] // Microsoft Worldwide Public Sector Blog. – Режим доступа: https://wwps.microsoft.com/blog/digital-identity-gartner {ACCESS}.",
    "kosmos": f"2026 Gartner Hype Cycle for Digital Identity: Lessons for CISOs and Security Leaders [Электронный ресурс] // 1Kosmos. – 2026. – Режим доступа: https://www.1kosmos.com/resources/blog/gartner-hype-cycle-digital-identity-2026-insights {ACCESS}.",
    "cameron": f"Cameron K. The Laws of Identity [Электронный ресурс] / Microsoft Corporation. – 2005. – May. – Режим доступа: https://msdn.microsoft.com/en-us/library/ms996456.aspx {ACCESS}.",
    "allen": f"Allen C. The Path to Self-Sovereign Identity [Электронный ресурс] // Life With Alacrity. – 2016. – 25 Apr. – Режим доступа: http://www.lifewithalacrity.com/2016/04/the-path-to-self-soverereign-identity.html {ACCESS}.",
    "muhle": "Mühle A., Grüner A., Gayvoronskaya T., Meinel C. A survey on essential components of a self-sovereign identity // Computer Science Review. – 2018. – Vol. 30. – P. 80–86. – DOI: 10.1016/j.cosrev.2018.10.002.",
    "preuk": "Preukschat A., Reed D. Self-Sovereign Identity: Decentralized digital identity and verifiable credentials. – Shelter Island : Manning, 2021. – 504 p.",
    "schardong": "Schardong F., Custódio R. Self-Sovereign Identity: A Systematic Review, Mapping and Taxonomy // Sensors. – 2022. – Vol. 22, № 15. – Art. 5641. – DOI: 10.3390/s22155641.",
    "vasekin": "Васекин А.С. Цифровой суверенитет личности: социологический анализ : дис. … канд. социол. наук : 5.4.4. – М., 2025. – 167 с.",
    "karyuk": "Карюк Н.Н. Самосуверенная цифровая идентичность: автономия субъекта и новые формы уязвимости в блокчейн-среде // Межконфессиональная миссия. – 2026. – Т. 15, № 4 (93). – С. 97–109.",
    "imarc": f"Decentralized Identity Market Report [Электронный ресурс] / IMARC Group // MarketResearch.com. – Режим доступа: https://www.marketresearch.com/IMARC-v3797/Decentralized-Identity-44357606 {ACCESS}.",
    "gvr": f"Decentralized Identity Market To Reach $258.18 Billion By 2033 [Электронный ресурс] // Grand View Research. – Режим доступа: https://www.grandviewresearch.com/press-release/global-decentralized-identity-market {ACCESS}.",
    "mordor": f"Decentralized Identity Market Size and Share [Электронный ресурс] // Mordor Intelligence. – Режим доступа: https://www.mordorintelligence.com/industry-reports/decentralized-identity-market {ACCESS}.",
    "fbi": f"Decentralized Identity Market [Электронный ресурс] // Fortune Business Insights. – Режим доступа: https://www.fortunebusinessinsights.com/decentralized-identity-market-115123 {ACCESS}.",
    "eidas": f"Regulation (EU) 2024/1183 of the European Parliament and of the Council of 11 April 2024 amending Regulation (EU) No 910/2014 as regards establishing the European Digital Identity Framework // Official Journal of the European Union. – 2024. – 30 Apr. – Режим доступа: https://eur-lex.europa.eu/eli/reg/2024/1183/oj {ACCESS}.",
    "eideasy": f"Kiiler K. EU Digital Identity Wallets as of December 14, 2026: Status Snapshot [Электронный ресурс] // eID Easy. – 2026. – 14 Dec. – Режим доступа: https://www.eideasy.com/blog/eu-digital-identity-wallets-december-2026 {ACCESS}.",
    "_euronews": f"Would you trust one app with all your digital identity? [Электронный ресурс] // Euronews. – 2026. – 15 Sept. – Режим доступа: https://www.euronews.com/2026/09/15/would-you-trust-one-app-with-all-your-digital-identity {ACCESS}.",
    "bhutan": f"Bhutan to anchor its national digital identity system on Ethereum [Электронный ресурс] // The Block. – 2025. – 13 Oct. – Режим доступа: https://www.theblock.co/post/374480/bhutan-migrates-national-digital-id-system-ethereum {ACCESS}.",
    "swiss": f"e-ID Act [Электронный ресурс] // The Swiss Federal Council. – Режим доступа: https://www.admin.ch/gov/en/start/documentation/votes/20250928/e-id-act.html {ACCESS}.",
    "swiss2": f"E-ID-Gesetz an der Urne angenommen [Электронный ресурс] // E-ID / Federal Office of Justice. – 2025. – Режим доступа: https://www.eid.admin.ch/en/e-id-gesetz-an-der-urne-angenommen-e {ACCESS}.",
    "gosuslugi": f"На «Госуслугах» подвели итоги 16 лет работы: почти 120 млн пользователей [Электронный ресурс] // Hi-Tech Mail. – 2025. – Режим доступа: https://hi-tech.mail.ru/news/139301-na-gosuslugah-podveli-itogi-16-let-raboty-pochti-120-mln-polzovatelej/ {ACCESS}.",
    "fz572": f"Об осуществлении идентификации и (или) аутентификации физических лиц с использованием биометрических персональных данных, о внесении изменений в отдельные законодательные акты Российской Федерации и признании утратившими силу отдельных положений законодательных актов Российской Федерации : федер. закон от 29.12.2022 № 572-ФЗ // Официальный интернет-портал правовой информации. – Режим доступа: http://pravo.gov.ru {ACCESS}.",
    "ebs": f"Биометрия зашагала по стране [Электронный ресурс] // ComNews. – 2026. – 12 янв. – Режим доступа: https://www.comnews.ru/content/243113/2026-01-12/2026-w03/1008/biometriya-zashagala-strane {ACCESS}.",
    "max": f"В мессенджере Max появился «Цифровой ID». Зачем это нужно [Электронный ресурс] // РБК. – 2025. – 15 сент. – Режим доступа: https://www.rbc.ru/life/news/68c81a329a7947bda9518efd {ACCESS}.",
    "perek": f"Торговая сеть «Перекресток» подключила сервис подтверждения возраста через мессенджер MAX на всех кассах самообслуживания [Электронный ресурс] // ComNews. – 2025. – 22 дек. – Режим доступа: https://www.comnews.ru/content/243106/2025-12-22/2025-w52/1010/torgovaya-set-perekrestok-podklyuchila-servis-podtverzhdeniya-vozrasta-cherez-messendzher-max-vsekh-kassakh-samoobsluzhivaniya {ACCESS}.",
    "x5pilot": f"Х5 запустила пилот по подтверждению возраста через MAX в магазинах «Пятерочка» и «Перекресток» [Электронный ресурс] // Retail.ru. – 2025. – 23 сент. – Режим доступа: https://www.retail.ru/news/kh5-zapustila-pilot-po-podtverzhdeniyu-vozrasta-cherez-max-v-magazinakh-pyatyero-23-sentyabrya-2025-269377/ {ACCESS}.",
    "linkedin": f"Introducing a new way to verify your workplace on LinkedIn with Microsoft Entra Verified ID [Электронный ресурс] // Microsoft Entra Blog. – 2023. – 12 Apr. – Режим доступа: https://techcommunity.microsoft.com/t5/microsoft-entra-blog/introducing-a-new-way-to-verify-your-workplace-on-linkedin-with/ba-p/3627349 {ACCESS}.",
    "apple": f"Apple puts passports on iPhone, Apple Watch for TSA lines [Электронный ресурс] // Axios. – 2025. – 12 Nov. – Режим доступа: https://www.axios.com/2025/11/12/apple-digital-id-tsa-airport-security {ACCESS}.",
    "_iso": "ISO/IEC 18013-5:2021. Personal identification – ISO-compliant driving licence – Part 5: Mobile driving licence (mDL) application. – Geneva : ISO, 2021.",
    "fz420": f"О внесении изменений в Кодекс Российской Федерации об административных правонарушениях : федер. закон от 30.11.2024 № 420-ФЗ // Официальный интернет-портал правовой информации. – Режим доступа: http://pravo.gov.ru {ACCESS}.",
    "sovrin": f"Sovrin Foundation MainNet Ledger Shutdown Likely on or before March 31, 2025 [Электронный ресурс] // Sovrin Foundation. – 2025. – 8 Feb. – Режим доступа: https://sovrin.org/sovrin-foundation-mainnet-ledger-shutdown-likely-on-or-before-march-31-2025/ {ACCESS}.",
    "entra": f"Frequently Asked Questions (FAQ) for Microsoft Entra Verified ID [Электронный ресурс] // Microsoft Learn. – Режим доступа: https://learn.microsoft.com/en-us/entra/verified-id/verifiable-credentials-faq {ACCESS}.",
    "world": f"Indonesia suspends World, Kenya says delete biometric data [Электронный ресурс] // Biometric Update. – 2025. – May. – Режим доступа: https://www.biometricupdate.com/202505/indonesia-suspends-world-kenya-says-delete-biometric-data {ACCESS}.",
}

TABLE1 = {
    "caption": "Таблица 1 – Оценки объема мирового рынка децентрализованной идентичности",
    "header": ["Агентство", "Оценка на 2025 год, млрд долл.", "Прогноз, млрд долл.", "Год прогноза"],
    "rows": [
        ["IMARC Group", "1,87", "нет в открытом доступе", "–"],
        ["Grand View Research", "3,65", "258,18", "2033"],
        ["Mordor Intelligence", "4,89", "58,74", "2031"],
        ["Fortune Business Insights", "11,28", "501,44", "2034"],
    ],
    "note": "Источник: составлено автором по данным [@imarc; @gvr; @mordor; @fbi].",
    "widths": [3300, 2200, 2100, 1755],  # сумма = ширина текста 9355 twips (165 мм)
}

TITLE = "Децентрализованная идентичность (Decentralized Identity) и ее применение в менеджменте и государственном управлении"

# ---------- XML-помощники ----------
W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')


def run(text, bold=False, size=None, caps=False):
    rpr = ""
    if bold:
        rpr += "<w:b/><w:bCs/>"
    if caps:
        rpr += "<w:caps/>"
    if size:
        rpr += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    rpr = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(text="", style=None, align=None, first=None, left=None, bold=False, size=None,
         keep_next=False, page_break=False, line=None, runs=None, after=None, before=None):
    ppr = ""
    if style:
        ppr += f'<w:pStyle w:val="{style}"/>'
    if keep_next:
        ppr += "<w:keepNext/>"
    if page_break:
        ppr += "<w:pageBreakBefore/>"
    if line or after is not None or before is not None:
        attrs = ""
        if before is not None:
            attrs += f' w:before="{before}"'
        if after is not None:
            attrs += f' w:after="{after}"'
        if line:
            attrs += f' w:line="{line}" w:lineRule="auto"'
        ppr += f"<w:spacing{attrs}/>"
    if first is not None or left is not None:
        ppr += f'<w:ind w:left="{left or 0}" w:firstLine="{first or 0}"/>'
    if align:
        ppr += f'<w:jc w:val="{align}"/>'
    body = runs if runs is not None else (run(text, bold=bold, size=size) if text else "")
    return f"<w:p><w:pPr>{ppr}</w:pPr>{body}</w:p>"


# ---------- ссылки ----------
order = []


def number_refs(text):
    def repl(m):
        out = []
        for part in m.group(1).split(";"):
            part = part.strip()
            mm = re.match(r"@(\w+)(.*)", part)
            key, tail = mm.group(1), mm.group(2)
            if key not in BIB:
                raise SystemExit(f"Нет источника: {key}")
            if key not in order:
                order.append(key)
            out.append(f"{order.index(key) + 1}{tail}")
        return "[" + "; ".join(out) + "]"
    return re.sub(r"\[(@[^\]]+)\]", repl, text)


# ---------- тело ----------
def build_body():
    src = SRC.read_text(encoding="utf-8").splitlines()
    parts = []
    headings = []  # (level, text) для оглавления
    prev = None
    for raw in src:
        s = raw.strip()
        if not s:
            continue
        if s.startswith("# "):
            t = s[2:].strip()
            headings.append((1, t))
            parts.append(para(t, style="Heading1"))
            parts.append(para("", keep_next=True))
            prev = "h1"
        elif s.startswith("## "):
            t = s[3:].strip()
            headings.append((2, t))
            if prev not in ("h1",):
                parts.append(para("", keep_next=True))
            parts.append(para(t, style="Heading2"))
            parts.append(para("", keep_next=True))
            prev = "h2"
        elif s == "[[TABLE1]]":
            parts.append(table_xml())
            prev = "table"
        else:
            parts.append(para(number_refs(s)))
            prev = "p"
    return parts, headings


def table_xml():
    t = TABLE1
    xml = [para(t["caption"], first=0, keep_next=True, align="left")]
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in t["widths"])
    border = ('<w:tblBorders>' + "".join(
        f'<w:{b} w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        for b in ("top", "left", "bottom", "right", "insideH", "insideV")) + '</w:tblBorders>')
    rows = []
    for i, row in enumerate([t["header"]] + t["rows"]):
        cells = []
        for j, (val, w) in enumerate(zip(row, t["widths"])):
            align = "left" if j == 0 else "center"
            p = para(val, first=0, align=align, line=240, bold=(i == 0), keep_next=(i == 0))
            cells.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>{p}</w:tc>')
        trpr = "<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" if i == 0 else "<w:trPr><w:cantSplit/></w:trPr>"
        rows.append(f"<w:tr>{trpr}{''.join(cells)}</w:tr>")
    xml.append(
        f'<w:tbl><w:tblPr><w:tblW w:w="{sum(t["widths"])}" w:type="dxa"/>{border}'
        f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
        f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid>{"".join(rows)}</w:tbl>')
    xml.append(para(number_refs(t["note"]), first=0))
    return "".join(xml)


def title_page():
    c = "center"
    out = [
        para("[НАЗВАНИЕ УНИВЕРСИТЕТА]", align=c, first=0, bold=True),
        para("[Название факультета]", align=c, first=0),
        para("[Название кафедры]", align=c, first=0),
    ]
    out += [para("", first=0)] * 6
    out += [
        para("Дисциплина «Информационные технологии в менеджменте»", align=c, first=0),
        para("", first=0),
        para("АНАЛИТИЧЕСКИЙ ИССЛЕДОВАТЕЛЬСКИЙ ПРОЕКТ", align=c, first=0, bold=True),
        para("(реферат)", align=c, first=0),
        para("", first=0),
        para("на тему", align=c, first=0),
        para(f"«{TITLE}»", align=c, first=0, bold=True),
    ]
    out += [para("", first=0)] * 6
    left = 4253  # 7,5 см
    out += [
        para("Выполнил(а):", first=0, left=left, align="left"),
        para("студент(ка) группы [номер группы]", first=0, left=left, align="left"),
        para("[Фамилия Имя Отчество]", first=0, left=left, align="left"),
        para("", first=0),
        para("Проверил(а):", first=0, left=left, align="left"),
        para("[должность, ученая степень]", first=0, left=left, align="left"),
        para("[Фамилия И.О. преподавателя]", first=0, left=left, align="left"),
    ]
    out += [para("", first=0)] * 5
    out.append(para("[Город] 2026", align=c, first=0))
    return out


def toc(headings):
    """Поле оглавления с заранее заполненными строками (номера страниц обновит Word)."""
    out = [para("СОДЕРЖАНИЕ", style="TOCHeading", page_break=True), para("", first=0)]
    entries = []
    for i, (lvl, text) in enumerate(headings):
        style = "TOC1" if lvl == 1 else "TOC2"
        r = ""
        if i == 0:
            r += ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
                  '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
                  '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
        r += run(text) + '<w:r><w:tab/></w:r>' + run("")
        if i == len(headings) - 1:
            r += '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        entries.append(para(style=style, runs=r))
    return out + entries


def document_xml():
    body, headings = build_body()
    headings.append((1, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ"))
    bib = [para("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", style="Heading1"), para("", keep_next=True)]
    for i, key in enumerate(order, 1):
        bib.append(para(f"{i} {BIB[key]}", align="left"))
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter1"/>'
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="567" w:footer="567" w:gutter="0"/>'
            '<w:titlePg/></w:sectPr>')
    allp = title_page() + toc(headings) + body + bib
    unused = sorted(set(BIB) - set(order))
    if unused:
        print("В тексте не упомянуты:", unused)
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W_NS}><w:body>'
            + "".join(allp) + sect + "</w:body></w:document>")


STYLES = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {W_NS}>
<w:docDefaults>
 <w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
  <w:sz w:val="28"/><w:szCs w:val="28"/><w:lang w:val="ru-RU" w:eastAsia="ru-RU" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>
 <w:pPrDefault><w:pPr><w:widowControl/><w:spacing w:before="0" w:after="0" w:line="276" w:lineRule="auto"/>
  <w:ind w:firstLine="709"/><w:jc w:val="both"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
 <w:pPr><w:keepNext/><w:keepLines/><w:pageBreakBefore/><w:spacing w:before="0" w:after="0"/><w:ind w:firstLine="0"/><w:jc w:val="center"/><w:outlineLvl w:val="0"/></w:pPr>
 <w:rPr><w:b/><w:bCs/><w:caps/><w:color w:val="000000"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
 <w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="0" w:after="0"/><w:ind w:firstLine="709"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr>
 <w:rPr><w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOCHeading"><w:name w:val="TOC Heading"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
 <w:pPr><w:keepNext/><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr><w:rPr><w:b/><w:bCs/><w:caps/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/>
 <w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9345"/></w:tabs><w:ind w:left="0" w:right="567" w:hanging="0" w:firstLine="0"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/>
 <w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9345"/></w:tabs><w:ind w:left="284" w:right="567" w:firstLine="0"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Footer"><w:name w:val="footer"/><w:basedOn w:val="Normal"/>
 <w:pPr><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr><w:rPr><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/><w:rPr><w:color w:val="000000"/></w:rPr></w:style>
<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/>
 <w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>'''

FOOTER = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W_NS}>'
          '<w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr>'
          '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
          '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>2</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
          '</w:p></w:ftr>')

SETTINGS = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings {W_NS}>'
            '<w:defaultTabStop w:val="709"/><w:characterSpacingControl w:val="doNotCompress"/>'
            '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>'
            '</w:settings>')

CT = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>'''

RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>'''

DOC_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
<Relationship Id="rIdSettings" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
<Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>'''

CORE = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>{escape(TITLE)}</dc:title><dc:language>ru-RU</dc:language>
<dcterms:created xsi:type="dcterms:W3CDTF">2026-12-16T00:00:00Z</dcterms:created></cp:coreProperties>'''

APP = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office Word</Application></Properties>'''


def main():
    doc = document_xml()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/settings.xml", SETTINGS)
        z.writestr("word/footer1.xml", FOOTER)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("docProps/core.xml", CORE)
        z.writestr("docProps/app.xml", APP)
    print("Готово:", OUT, "| источников:", len(order))


if __name__ == "__main__":
    main()
