"""Мини-движок: одна модель слайда -> .pptx (OOXML без библиотек) и HTML-превью для проверки глазами.

Координаты в дюймах, слайд 13.333 x 7.5 (16:9). Шрифты только стандартные для Windows и macOS:
Georgia, Courier New, Arial.
"""
import math
import zipfile
from xml.sax.saxutils import escape

IN = 914400
W_IN, H_IN = 13.333, 7.5
W, H = 12192000, 6858000
PX = 96  # пикселей на дюйм в превью

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')


def e(v):
    return int(round(v * IN))


def clr(c, alpha=None):
    a = f'<a:alpha val="{int(alpha * 100000)}"/>' if alpha is not None else ""
    return f'<a:srgbClr val="{c}">{a}</a:srgbClr>'


def css_clr(c, alpha=None):
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return f"rgba({r},{g},{b},{1 if alpha is None else alpha})"


FONTS_CSS = {"Georgia": "Georgia, serif", "Courier New": "'Courier New', monospace", "Arial": "Arial, sans-serif"}


def P(runs, size=16, font="Georgia", color="1D1B22", bold=False, italic=False, align="l", before=0, after=0,
      spc=0, line=1.0):
    """Абзац. runs: строка или список (текст, {переопределения})."""
    if isinstance(runs, str):
        runs = [(runs, {})]
    return dict(runs=runs, size=size, font=font, color=color, bold=bold, italic=italic, align=align,
                before=before, after=after, spc=spc, line=line)


class Slide:
    def __init__(self, bg):
        self.bg = bg
        self.x = []   # куски OOXML
        self.h = []   # куски HTML
        self.nid = 2

    def _id(self):
        self.nid += 1
        return self.nid

    # ---------- текст ----------
    @staticmethod
    def _para_xml(p):
        rx = ""
        for t, o in p["runs"]:
            sz, f = o.get("size", p["size"]), o.get("font", p["font"])
            b, i = o.get("bold", p["bold"]), o.get("italic", p["italic"])
            c, spc = o.get("color", p["color"]), o.get("spc", p["spc"])
            rx += (f'<a:r><a:rPr lang="ru-RU" sz="{int(sz * 100)}" b="{int(b)}" i="{int(i)}" spc="{int(spc * 100)}" dirty="0">'
                   f'<a:solidFill>{clr(c)}</a:solidFill><a:latin typeface="{f}"/><a:cs typeface="{f}"/></a:rPr>'
                   f'<a:t>{escape(t)}</a:t></a:r>')
        algn = {"l": "l", "c": "ctr", "r": "r"}[p["align"]]
        ppr = (f'<a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="{int(p["line"] * 100000)}"/></a:lnSpc>'
               f'<a:spcBef><a:spcPts val="{int(p["before"] * 100)}"/></a:spcBef>'
               f'<a:spcAft><a:spcPts val="{int(p["after"] * 100)}"/></a:spcAft><a:buNone/></a:pPr>')
        return f'<a:p>{ppr}{rx}<a:endParaRPr lang="ru-RU" sz="{int(p["size"] * 100)}"/></a:p>'

    @staticmethod
    def _para_html(p):
        spans = ""
        for t, o in p["runs"]:
            sz, f = o.get("size", p["size"]), o.get("font", p["font"])
            b, i = o.get("bold", p["bold"]), o.get("italic", p["italic"])
            c, spc = o.get("color", p["color"]), o.get("spc", p["spc"])
            spans += (f'<span style="font-family:{FONTS_CSS[f]};font-size:{sz}pt;font-weight:{700 if b else 400};'
                      f'font-style:{"italic" if i else "normal"};color:#{c};letter-spacing:{spc}pt">'
                      f'{escape(t)}</span>')
        al = {"l": "left", "c": "center", "r": "right"}[p["align"]]
        # PowerPoint «одинарный» интервал примерно 1.2 размера шрифта
        return (f'<p style="margin:{p["before"]}pt 0 {p["after"]}pt 0;text-align:{al};'
                f'line-height:{1.2 * p["line"]:.3f};font-size:{p["size"]}pt">{spans or "&nbsp;"}</p>')

    # ---------- фигуры ----------
    def shape(self, x, y, w, h, paras=None, fill=None, fill_alpha=None, line=None, lw=1.0, line_alpha=None,
              geom="rect", adj=None, rot=0, anchor="t", inset=0.0, dash=None):
        sid = self._id()
        fx = f"<a:solidFill>{clr(fill, fill_alpha)}</a:solidFill>" if fill else "<a:noFill/>"
        if line:
            d = f'<a:prstDash val="{dash}"/>' if dash else ""
            lx = f'<a:ln w="{int(lw * 12700)}"><a:solidFill>{clr(line, line_alpha)}</a:solidFill>{d}</a:ln>'
        else:
            lx = "<a:ln><a:noFill/></a:ln>"
        av = f'<a:gd name="adj" fmla="val {adj}"/>' if adj is not None else ""
        body = "".join(self._para_xml(p) for p in paras) if paras else '<a:p><a:endParaRPr lang="ru-RU"/></a:p>'
        ins = e(inset)
        an = {"t": "t", "m": "ctr", "b": "b"}[anchor]
        r = f' rot="{int(rot * 60000)}"' if rot else ""
        self.x.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Shape {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm{r}><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fx}{lx}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{ins}" tIns="{ins}" rIns="{ins}" bIns="{ins}" anchor="{an}" rtlCol="0">'
            f'<a:noAutofit/></a:bodyPr><a:lstStyle/>{body}</p:txBody></p:sp>')
        # HTML
        st = [f"left:{x * PX:.2f}px", f"top:{y * PX:.2f}px", f"width:{w * PX:.2f}px", f"height:{h * PX:.2f}px",
              f"padding:{inset * PX:.2f}px", "box-sizing:border-box", "display:flex", "flex-direction:column",
              "justify-content:" + {"t": "flex-start", "m": "center", "b": "flex-end"}[anchor]]
        if fill:
            st.append(f"background:{css_clr(fill, fill_alpha)}")
        if line:
            st.append(f"border:{lw * PX / 72:.2f}px {'dashed' if dash else 'solid'} {css_clr(line, line_alpha)}")
        if geom == "ellipse":
            st.append("border-radius:50%")
        elif geom == "roundRect":
            st.append(f"border-radius:{(adj or 16667) / 100000 * min(w, h) * PX:.1f}px")
        if rot:
            st.append(f"transform:rotate({rot}deg)")
        inner = "".join(self._para_html(p) for p in paras) if paras else ""
        self.h.append(f'<div class="s" style="{";".join(st)}">{inner}</div>')

    def text(self, x, y, w, h, paras, anchor="t", rot=0):
        self.shape(x, y, w, h, paras, anchor=anchor, rot=rot)

    def path(self, subpaths, color, width=1.0, alpha=None, fill=None, fill_alpha=None, closed=False, dash=None):
        """subpaths: список списков точек (x, y) в дюймах."""
        pts = [p for sp in subpaths for p in sp]
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
        x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
        wv, hv = max(e(x1 - x0), 1), max(e(y1 - y0), 1)
        sid = self._id()
        paths = ""
        for sp in subpaths:
            seg = "".join((f'<a:moveTo><a:pt x="{e(px - x0)}" y="{e(py - y0)}"/></a:moveTo>' if i == 0 else
                           f'<a:lnTo><a:pt x="{e(px - x0)}" y="{e(py - y0)}"/></a:lnTo>') for i, (px, py) in enumerate(sp))
            if closed:
                seg += "<a:close/>"
            paths += f'<a:path w="{wv}" h="{hv}"{"" if fill else " fill=\"none\""}>{seg}</a:path>'
        fx = f"<a:solidFill>{clr(fill, fill_alpha)}</a:solidFill>" if fill else "<a:noFill/>"
        if color:
            d = f'<a:prstDash val="{dash}"/>' if dash else ""
            lx = f'<a:ln w="{int(width * 12700)}" cap="rnd"><a:solidFill>{clr(color, alpha)}</a:solidFill>{d}<a:round/></a:ln>'
        else:
            lx = "<a:ln><a:noFill/></a:ln>"
        self.x.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Path {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x0)}" y="{e(y0)}"/><a:ext cx="{wv}" cy="{hv}"/></a:xfrm>'
            f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
            f'<a:pathLst>{paths}</a:pathLst></a:custGeom>{fx}{lx}</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="ru-RU"/></a:p></p:txBody></p:sp>')
        dd = " ".join(" ".join(("M" if i == 0 else "L") + f"{px * PX:.1f},{py * PX:.1f}" for i, (px, py) in enumerate(sp))
                      + (" Z" if closed else "") for sp in subpaths)
        stroke = f'stroke="{css_clr(color, alpha)}" stroke-width="{width * PX / 72:.2f}"' if color else 'stroke="none"'
        da = ' stroke-dasharray="6,4"' if dash else ""
        fl = css_clr(fill, fill_alpha) if fill else "none"
        self.h.append(f'<svg class="s" width="{W_IN * PX:.0f}" height="{H_IN * PX:.0f}" style="left:0;top:0">'
                      f'<path d="{dd}" fill="{fl}" {stroke}{da} stroke-linecap="round" stroke-linejoin="round"/></svg>')

    def line(self, x1, y1, x2, y2, color, width=1.0, dash=None, alpha=None):
        """Прямая как стандартный соединитель: его одинаково рисуют PowerPoint, Keynote и просмотрщики."""
        sid = self._id()
        flip = (' flipH="1"' if x2 < x1 else "") + (' flipV="1"' if y2 < y1 else "")
        d = f'<a:prstDash val="{dash}"/>' if dash else ""
        self.x.append(
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{sid}" name="Line {sid}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm{flip}><a:off x="{e(min(x1, x2))}" y="{e(min(y1, y2))}"/>'
            f'<a:ext cx="{e(abs(x2 - x1))}" cy="{e(abs(y2 - y1))}"/></a:xfrm>'
            f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{int(width * 12700)}"><a:solidFill>{clr(color, alpha)}</a:solidFill>{d}</a:ln></p:spPr></p:cxnSp>')
        da = ' stroke-dasharray="6,4"' if dash else ""
        self.h.append(f'<svg class="s" width="{W_IN * PX:.0f}" height="{H_IN * PX:.0f}" style="left:0;top:0">'
                      f'<line x1="{x1 * PX:.1f}" y1="{y1 * PX:.1f}" x2="{x2 * PX:.1f}" y2="{y2 * PX:.1f}" '
                      f'stroke="{css_clr(color, alpha)}" stroke-width="{width * PX / 72:.2f}"{da}/></svg>')

    # ---------- вывод ----------
    def xml(self):
        return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld {NS}><p:cSld>'
                f'<p:bg><p:bgPr><a:solidFill>{clr(self.bg)}</a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                + "".join(self.x) + '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')

    def html(self, n):
        return (f'<div class="slide" id="s{n}" style="background:#{self.bg}">' + "".join(self.h) + "</div>")


# ---------- узоры ----------
def rosette(cx, cy, R, r, d, scale=1.0, steps=900, turns=None):
    """Гипотрохоида: основа защитных розеток на банкнотах и паспортах."""
    g = math.gcd(int(R), int(r))
    turns = turns or int(r // g)
    pts = []
    for i in range(steps + 1):
        t = 2 * math.pi * turns * i / steps
        x = (R - r) * math.cos(t) + d * math.cos((R - r) / r * t)
        y = (R - r) * math.sin(t) - d * math.sin((R - r) / r * t)
        pts.append((cx + x * scale, cy + y * scale))
    return pts


def ribbon(x0, x1, yc, amp, k, phase, steps=260):
    pts = []
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i / steps
        u = (x - x0) / (x1 - x0)
        env = 0.55 + 0.45 * math.sin(math.pi * u)
        pts.append((x, yc + amp * env * math.sin(k * x + phase) * math.cos(0.37 * k * x - phase / 2)))
    return pts


# ---------- пакет ----------
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def rels(items):
    body = "".join(f'<Relationship Id="{i}" Type="{t if t.startswith("http") else REL + "/" + t}" Target="{tg}"/>'
                   for i, t, tg in items)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{body}</Relationships>')


def theme(colors, font):
    c = colors
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Passport">
<a:themeElements>
<a:clrScheme name="Passport"><a:dk1><a:srgbClr val="{c[0]}"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>
<a:dk2><a:srgbClr val="{c[1]}"/></a:dk2><a:lt2><a:srgbClr val="{c[2]}"/></a:lt2>
<a:accent1><a:srgbClr val="{c[1]}"/></a:accent1><a:accent2><a:srgbClr val="{c[3]}"/></a:accent2>
<a:accent3><a:srgbClr val="{c[4]}"/></a:accent3><a:accent4><a:srgbClr val="{c[5]}"/></a:accent4>
<a:accent5><a:srgbClr val="{c[2]}"/></a:accent5><a:accent6><a:srgbClr val="{c[4]}"/></a:accent6>
<a:hlink><a:srgbClr val="{c[3]}"/></a:hlink><a:folHlink><a:srgbClr val="{c[4]}"/></a:folHlink></a:clrScheme>
<a:fontScheme name="Passport"><a:majorFont><a:latin typeface="{font}"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>
<a:minorFont><a:latin typeface="{font}"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>
<a:fmtScheme name="Passport">
<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>
<a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>
<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>
<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>
</a:fmtScheme></a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>'''


EMPTY_TREE = ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
              '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree>')


def save_pptx(slides, out, title, theme_colors, font):
    n = len(slides)
    master = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster {NS}>'
              f'<p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>{EMPTY_TREE}</p:cSld>'
              '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
              'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
              '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
              '<p:txStyles><p:titleStyle><a:lvl1pPr><a:defRPr sz="3200"/></a:lvl1pPr></p:titleStyle>'
              '<p:bodyStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:bodyStyle>'
              '<p:otherStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:otherStyle></p:txStyles></p:sldMaster>')
    layout = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout {NS} type="blank" preserve="1">'
              f'<p:cSld name="Blank">{EMPTY_TREE}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    pres_rels = [("rId1", "slideMaster", "slideMasters/slideMaster1.xml")]
    pres_rels += [(f"rId{i + 2}", "slide", f"slides/slide{i + 1}.xml") for i in range(n)]
    pres_rels += [(f"rId{n + 2}", "presProps", "presProps.xml"), (f"rId{n + 3}", "viewProps", "viewProps.xml"),
                  (f"rId{n + 4}", "theme", "theme/theme1.xml"), (f"rId{n + 5}", "tableStyles", "tableStyles.xml")]
    sld_ids = "".join(f'<p:sldId id="{256 + i}" r:id="rId{i + 2}"/>' for i in range(n))
    presentation = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentation {NS} saveSubsetFonts="1">'
                    '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
                    f'<p:sldIdLst>{sld_ids}</p:sldIdLst><p:sldSz cx="{W}" cy="{H}"/><p:notesSz cx="6858000" cy="9144000"/>'
                    '</p:presentation>')
    ov = "application/vnd.openxmlformats-officedocument.presentationml"
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          f'<Override PartName="/ppt/presentation.xml" ContentType="{ov}.presentation.main+xml"/>'
          f'<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="{ov}.slideMaster+xml"/>'
          f'<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="{ov}.slideLayout+xml"/>'
          '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
          f'<Override PartName="/ppt/presProps.xml" ContentType="{ov}.presProps+xml"/>'
          f'<Override PartName="/ppt/viewProps.xml" ContentType="{ov}.viewProps+xml"/>'
          f'<Override PartName="/ppt/tableStyles.xml" ContentType="{ov}.tableStyles+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
          + "".join(f'<Override PartName="/ppt/slides/slide{i + 1}.xml" ContentType="{ov}.slide+xml"/>' for i in range(n))
          + '</Types>')
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels([
            ("rId1", "officeDocument", "ppt/presentation.xml"),
            ("rId2", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties", "docProps/core.xml"),
            ("rId3", "extended-properties", "docProps/app.xml")]))
        z.writestr("docProps/core.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties '
                   'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                   f'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(title)}</dc:title><dc:language>ru-RU</dc:language></cp:coreProperties>')
        z.writestr("docProps/app.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties '
                   'xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application></Properties>')
        z.writestr("ppt/presentation.xml", presentation)
        z.writestr("ppt/_rels/presentation.xml.rels", rels(pres_rels))
        z.writestr("ppt/slideMasters/slideMaster1.xml", master)
        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
                                                                         ("rId2", "theme", "../theme/theme1.xml")]))
        z.writestr("ppt/slideLayouts/slideLayout1.xml", layout)
        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]))
        z.writestr("ppt/theme/theme1.xml", theme(theme_colors, font))
        z.writestr("ppt/presProps.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentationPr {NS}/>')
        z.writestr("ppt/viewProps.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:viewPr {NS}><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>')
        z.writestr("ppt/tableStyles.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst '
                   'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>')
        for i, sl in enumerate(slides):
            z.writestr(f"ppt/slides/slide{i + 1}.xml", sl.xml())
            z.writestr(f"ppt/slides/_rels/slide{i + 1}.xml.rels", rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml")]))


def save_html(slides, out):
    css = (f"body{{margin:0;background:#555;font-family:Georgia}} .slide{{position:relative;width:{W_IN * PX:.0f}px;"
           f"height:{H_IN * PX:.0f}px;overflow:hidden;margin:0 auto 24px auto}} .s{{position:absolute}} p{{white-space:pre-wrap}}")
    body = "".join(s.html(i + 1) for i, s in enumerate(slides))
    out.write_text(f"<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>",
                   encoding="utf-8")
