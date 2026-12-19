"""Мини-движок: модель слайда -> .pptx (OOXML без сторонних библиотек).

Основан на движке презентации про децентрализованную идентичность; добавлены картинки (с обрезкой
«по заполнению»), стрелки на линиях и заметки докладчика. Координаты в дюймах, слайд 13.333 x 7.5 (16:9).
"""
import struct
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

IN = 914400
W, H = 12192000, 6858000

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')


def e(v):
    return int(round(v * IN))


def clr(c, alpha=None):
    a = f'<a:alpha val="{int(alpha * 100000)}"/>' if alpha is not None else ""
    return f'<a:srgbClr val="{c}">{a}</a:srgbClr>'


def P(runs, size=16, font="Arial", color="19213D", bold=False, italic=False, align="l", before=0, after=0,
      spc=0, line=1.0):
    """Абзац. runs: строка или список (текст, {переопределения})."""
    if isinstance(runs, str):
        runs = [(runs, {})]
    return dict(runs=runs, size=size, font=font, color=color, bold=bold, italic=italic, align=align,
                before=before, after=after, spc=spc, line=line)


def jpeg_size(path):
    data = Path(path).read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        seg = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + seg
    raise ValueError(f"не найден размер JPEG: {path}")


class Slide:
    def __init__(self, bg):
        self.bg = bg
        self.x = []
        self.nid = 2
        self.images = []   # (rId, путь)
        self.notes = ""

    def _id(self):
        self.nid += 1
        return self.nid

    @staticmethod
    def _para_xml(p):
        rx = ""
        for t, o in p["runs"]:
            sz, f = o.get("size", p["size"]), o.get("font", p["font"])
            b, i = o.get("bold", p["bold"]), o.get("italic", p["italic"])
            c, spc = o.get("color", p["color"]), o.get("spc", p["spc"])
            base = o.get("baseline")
            bl = f' baseline="{base}"' if base else ""
            rx += (f'<a:r><a:rPr lang="ru-RU" sz="{int(sz * 100)}" b="{int(b)}" i="{int(i)}" spc="{int(spc * 100)}"{bl} dirty="0">'
                   f'<a:solidFill>{clr(c)}</a:solidFill><a:latin typeface="{f}"/><a:cs typeface="{f}"/></a:rPr>'
                   f'<a:t>{escape(t)}</a:t></a:r>')
        algn = {"l": "l", "c": "ctr", "r": "r"}[p["align"]]
        ppr = (f'<a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="{int(p["line"] * 100000)}"/></a:lnSpc>'
               f'<a:spcBef><a:spcPts val="{int(p["before"] * 100)}"/></a:spcBef>'
               f'<a:spcAft><a:spcPts val="{int(p["after"] * 100)}"/></a:spcAft><a:buNone/></a:pPr>')
        return f'<a:p>{ppr}{rx}<a:endParaRPr lang="ru-RU" sz="{int(p["size"] * 100)}"/></a:p>'

    def shape(self, x, y, w, h, paras=None, fill=None, fill_alpha=None, line=None, lw=1.0, geom="rect", adj=None,
              anchor="t", inset=0.0, dash=None, rot=0, flip_h=False):
        sid = self._id()
        fx = f"<a:solidFill>{clr(fill, fill_alpha)}</a:solidFill>" if fill else "<a:noFill/>"
        if line:
            d = f'<a:prstDash val="{dash}"/>' if dash else ""
            lx = f'<a:ln w="{int(lw * 12700)}"><a:solidFill>{clr(line)}</a:solidFill>{d}</a:ln>'
        else:
            lx = "<a:ln><a:noFill/></a:ln>"
        av = f'<a:gd name="adj" fmla="val {adj}"/>' if adj is not None else ""
        body = "".join(self._para_xml(p) for p in paras) if paras else '<a:p><a:endParaRPr lang="ru-RU"/></a:p>'
        if isinstance(inset, tuple):
            li, ti, ri, bi = (e(v) for v in inset)
        else:
            li = ti = ri = bi = e(inset)
        an = {"t": "t", "m": "ctr", "b": "b"}[anchor]
        r = (f' rot="{int(rot * 60000)}"' if rot else "") + (' flipH="1"' if flip_h else "")
        self.x.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Shape {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm{r}><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fx}{lx}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{li}" tIns="{ti}" rIns="{ri}" bIns="{bi}" anchor="{an}" rtlCol="0">'
            f'<a:noAutofit/></a:bodyPr><a:lstStyle/>{body}</p:txBody></p:sp>')

    def text(self, x, y, w, h, paras, anchor="t"):
        self.shape(x, y, w, h, paras, anchor=anchor)

    def path(self, pts, color, width=1.0, dash=None, fill=None, closed=False):
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
        x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
        wv, hv = max(e(x1 - x0), 1), max(e(y1 - y0), 1)
        sid = self._id()
        seg = "".join((f'<a:moveTo><a:pt x="{e(px - x0)}" y="{e(py - y0)}"/></a:moveTo>' if i == 0 else
                       f'<a:lnTo><a:pt x="{e(px - x0)}" y="{e(py - y0)}"/></a:lnTo>') for i, (px, py) in enumerate(pts))
        if closed:
            seg += "<a:close/>"
        fx = f"<a:solidFill>{clr(fill)}</a:solidFill>" if fill else "<a:noFill/>"
        if color:
            d = f'<a:prstDash val="{dash}"/>' if dash else ""
            lx = f'<a:ln w="{int(width * 12700)}" cap="rnd"><a:solidFill>{clr(color)}</a:solidFill>{d}<a:round/></a:ln>'
        else:
            lx = "<a:ln><a:noFill/></a:ln>"
        self.x.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Path {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x0)}" y="{e(y0)}"/><a:ext cx="{wv}" cy="{hv}"/></a:xfrm>'
            f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
            f'<a:pathLst><a:path w="{wv}" h="{hv}"{"" if fill else " fill=\"none\""}>{seg}</a:path></a:pathLst>'
            f'</a:custGeom>{fx}{lx}</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="ru-RU"/></a:p></p:txBody></p:sp>')

    def line(self, x1, y1, x2, y2, color, width=1.0, dash=None, arrow=False):
        """Прямая как стандартный соединитель; arrow=True ставит наконечник в точке (x2, y2)."""
        sid = self._id()
        flip = (' flipH="1"' if x2 < x1 else "") + (' flipV="1"' if y2 < y1 else "")
        d = f'<a:prstDash val="{dash}"/>' if dash else ""
        tail = '<a:tailEnd type="triangle" w="med" len="med"/>' if arrow else ""
        self.x.append(
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{sid}" name="Line {sid}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm{flip}><a:off x="{e(min(x1, x2))}" y="{e(min(y1, y2))}"/>'
            f'<a:ext cx="{e(abs(x2 - x1))}" cy="{e(abs(y2 - y1))}"/></a:xfrm>'
            f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{int(width * 12700)}"><a:solidFill>{clr(color)}</a:solidFill>{d}{tail}</a:ln></p:spPr></p:cxnSp>')

    def image(self, path, x, y, w, h, focus=(0.5, 0.5)):
        """Картинка, заполняющая рамку; лишнее обрезается, focus — какая точка картинки остаётся в центре."""
        rid = f"rIdImg{len(self.images) + 1}"
        self.images.append((rid, Path(path)))
        iw, ih = jpeg_size(path)
        box, img = w / h, iw / ih
        l = t = r = b = 0
        if img > box:      # картинка шире рамки: режем по бокам
            keep = box / img
            cut = 1 - keep
            l = max(0.0, min(cut, focus[0] - keep / 2))
            r = cut - l
        else:              # картинка выше рамки: режем сверху и снизу
            keep = img / box
            cut = 1 - keep
            t = max(0.0, min(cut, focus[1] - keep / 2))
            b = cut - t
        sid = self._id()
        src = f'<a:srcRect l="{int(l * 100000)}" t="{int(t * 100000)}" r="{int(r * 100000)}" b="{int(b * 100000)}"/>'
        self.x.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="Picture {sid}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/>{src}<a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')

    def xml(self):
        return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld {NS}><p:cSld>'
                f'<p:bg><p:bgPr><a:solidFill>{clr(self.bg)}</a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                + "".join(self.x) + '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


# ---------- пакет ----------
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
OV = "application/vnd.openxmlformats-officedocument.presentationml"
EMPTY_GRP = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
             '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')
CLRMAP = ('<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
          'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>')


def rels(items):
    body = "".join(f'<Relationship Id="{i}" Type="{t if t.startswith("http") else REL + "/" + t}" Target="{tg}"/>'
                   for i, t, tg in items)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{body}</Relationships>')


def theme(colors, font, name="Deck"):
    c = colors
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="{name}">
<a:themeElements>
<a:clrScheme name="{name}"><a:dk1><a:srgbClr val="{c[0]}"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>
<a:dk2><a:srgbClr val="{c[1]}"/></a:dk2><a:lt2><a:srgbClr val="{c[2]}"/></a:lt2>
<a:accent1><a:srgbClr val="{c[1]}"/></a:accent1><a:accent2><a:srgbClr val="{c[3]}"/></a:accent2>
<a:accent3><a:srgbClr val="{c[4]}"/></a:accent3><a:accent4><a:srgbClr val="{c[5]}"/></a:accent4>
<a:accent5><a:srgbClr val="{c[2]}"/></a:accent5><a:accent6><a:srgbClr val="{c[4]}"/></a:accent6>
<a:hlink><a:srgbClr val="{c[1]}"/></a:hlink><a:folHlink><a:srgbClr val="{c[3]}"/></a:folHlink></a:clrScheme>
<a:fontScheme name="{name}"><a:majorFont><a:latin typeface="{font}"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>
<a:minorFont><a:latin typeface="{font}"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>
<a:fmtScheme name="{name}">
<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>
<a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>
<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>
<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>
</a:fmtScheme></a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>'''


def _notes_master():
    sp_img = ('<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr>'
              '<p:nvPr><p:ph type="sldImg" idx="2"/></p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="381000" y="685800"/><a:ext cx="6096000" cy="3429000"/></a:xfrm>'
              '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="12700"><a:solidFill><a:prstClr val="black"/></a:solidFill></a:ln></p:spPr></p:sp>')
    sp_body = ('<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
               '<p:nvPr><p:ph type="body" sz="quarter" idx="3"/></p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="685800" y="4343400"/><a:ext cx="5486400" cy="4114800"/></a:xfrm>'
               '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr vert="horz" lIns="91440" tIns="45720" rIns="91440" bIns="45720" rtlCol="0"/>'
               '<a:lstStyle/><a:p><a:pPr lvl="0"/><a:r><a:rPr lang="ru-RU"/><a:t>Заметки</a:t></a:r></a:p></p:txBody></p:sp>')
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:notesMaster {NS}><p:cSld>'
            '<p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
            f'<p:spTree>{EMPTY_GRP}{sp_img}{sp_body}</p:spTree></p:cSld>{CLRMAP}'
            '<p:notesStyle><a:lvl1pPr marL="0" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
            '<a:defRPr sz="1200" kern="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/>'
            '<a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl1pPr></p:notesStyle></p:notesMaster>')


def _notes_slide(text):
    paras = "".join(f'<a:p><a:r><a:rPr lang="ru-RU" dirty="0"/><a:t>{escape(t)}</a:t></a:r></a:p>' if t.strip()
                    else '<a:p><a:endParaRPr lang="ru-RU"/></a:p>' for t in text.strip().split("\n"))
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:notes {NS}><p:cSld><p:spTree>{EMPTY_GRP}'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/>{paras}</p:txBody></p:sp>'
            '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')


def save_pptx(slides, out, title, theme_colors, font, author=""):
    n = len(slides)
    master = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster {NS}>'
              f'<p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg><p:spTree>{EMPTY_GRP}</p:spTree></p:cSld>'
              f'{CLRMAP}<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
              '<p:txStyles><p:titleStyle><a:lvl1pPr><a:defRPr sz="3200"/></a:lvl1pPr></p:titleStyle>'
              '<p:bodyStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:bodyStyle>'
              '<p:otherStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:otherStyle></p:txStyles></p:sldMaster>')
    layout = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout {NS} type="blank" preserve="1">'
              f'<p:cSld name="Blank"><p:spTree>{EMPTY_GRP}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    pres_rels = [("rId1", "slideMaster", "slideMasters/slideMaster1.xml")]
    pres_rels += [(f"rId{i + 2}", "slide", f"slides/slide{i + 1}.xml") for i in range(n)]
    pres_rels += [(f"rId{n + 2}", "presProps", "presProps.xml"), (f"rId{n + 3}", "viewProps", "viewProps.xml"),
                  (f"rId{n + 4}", "theme", "theme/theme1.xml"), (f"rId{n + 5}", "tableStyles", "tableStyles.xml"),
                  (f"rId{n + 6}", "notesMaster", "notesMasters/notesMaster1.xml")]
    sld_ids = "".join(f'<p:sldId id="{256 + i}" r:id="rId{i + 2}"/>' for i in range(n))
    presentation = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentation {NS} saveSubsetFonts="1">'
                    '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
                    f'<p:notesMasterIdLst><p:notesMasterId r:id="rId{n + 6}"/></p:notesMasterIdLst>'
                    f'<p:sldIdLst>{sld_ids}</p:sldIdLst><p:sldSz cx="{W}" cy="{H}"/><p:notesSz cx="6858000" cy="9144000"/>'
                    '<p:defaultTextStyle><a:lvl1pPr><a:defRPr lang="ru-RU"/></a:lvl1pPr></p:defaultTextStyle></p:presentation>')
    media = {}
    for sl in slides:
        for _, pth in sl.images:
            if pth not in media:
                media[pth] = f"image{len(media) + 1}.jpeg"
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Default Extension="jpeg" ContentType="image/jpeg"/>'
          f'<Override PartName="/ppt/presentation.xml" ContentType="{OV}.presentation.main+xml"/>'
          f'<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="{OV}.slideMaster+xml"/>'
          f'<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="{OV}.slideLayout+xml"/>'
          f'<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="{OV}.notesMaster+xml"/>'
          '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
          '<Override PartName="/ppt/theme/theme2.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
          f'<Override PartName="/ppt/presProps.xml" ContentType="{OV}.presProps+xml"/>'
          f'<Override PartName="/ppt/viewProps.xml" ContentType="{OV}.viewProps+xml"/>'
          f'<Override PartName="/ppt/tableStyles.xml" ContentType="{OV}.tableStyles+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
          + "".join(f'<Override PartName="/ppt/slides/slide{i + 1}.xml" ContentType="{OV}.slide+xml"/>' for i in range(n))
          + "".join(f'<Override PartName="/ppt/notesSlides/notesSlide{i + 1}.xml" ContentType="{OV}.notesSlide+xml"/>'
                    for i, sl in enumerate(slides) if sl.notes)
          + '</Types>')
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels([
            ("rId1", "officeDocument", "ppt/presentation.xml"),
            ("rId2", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties", "docProps/core.xml"),
            ("rId3", "extended-properties", "docProps/app.xml")]))
        z.writestr("docProps/core.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties '
                   'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                   f'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(title)}</dc:title>'
                   f'<dc:creator>{escape(author)}</dc:creator><dc:language>ru-RU</dc:language></cp:coreProperties>')
        z.writestr("docProps/app.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties '
                   'xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application></Properties>')
        z.writestr("ppt/presentation.xml", presentation)
        z.writestr("ppt/_rels/presentation.xml.rels", rels(pres_rels))
        z.writestr("ppt/slideMasters/slideMaster1.xml", master)
        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
                                                                         ("rId2", "theme", "../theme/theme1.xml")]))
        z.writestr("ppt/slideLayouts/slideLayout1.xml", layout)
        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]))
        z.writestr("ppt/notesMasters/notesMaster1.xml", _notes_master())
        z.writestr("ppt/notesMasters/_rels/notesMaster1.xml.rels", rels([("rId1", "theme", "../theme/theme2.xml")]))
        z.writestr("ppt/theme/theme1.xml", theme(theme_colors, font))
        z.writestr("ppt/theme/theme2.xml", theme(theme_colors, font, name="Notes"))
        z.writestr("ppt/presProps.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentationPr {NS}/>')
        z.writestr("ppt/viewProps.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:viewPr {NS}><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>')
        z.writestr("ppt/tableStyles.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst '
                   'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>')
        for pth, name in media.items():
            z.writestr(f"ppt/media/{name}", pth.read_bytes())
        for i, sl in enumerate(slides):
            z.writestr(f"ppt/slides/slide{i + 1}.xml", sl.xml())
            items = [("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml")]
            items += [(rid, "image", f"../media/{media[pth]}") for rid, pth in sl.images]
            if sl.notes:
                items.append(("rIdNotes", "notesSlide", f"../notesSlides/notesSlide{i + 1}.xml"))
                z.writestr(f"ppt/notesSlides/notesSlide{i + 1}.xml", _notes_slide(sl.notes))
                z.writestr(f"ppt/notesSlides/_rels/notesSlide{i + 1}.xml.rels",
                           rels([("rId1", "notesMaster", "../notesMasters/notesMaster1.xml"),
                                 ("rId2", "slide", f"../slides/slide{i + 1}.xml")]))
            z.writestr(f"ppt/slides/_rels/slide{i + 1}.xml.rels", rels(items))
