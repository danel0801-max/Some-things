"""Самопроверка текста реферата по разделу 6 файла humanize.md.

Запуск: python3 проверка.py файл.md [файл2.md ...]
Заголовки (строки с #), плейсхолдер таблицы и ссылки вида [@ключ] из подсчета убираются.
"""
import re
import sys
import statistics

STOP = {
    # 3.1 вводные и связки
    "важно отметить": r"важно отметить", "стоит отметить": r"стоит отметить",
    "следует подчеркнуть": r"следует подчеркнуть", "необходимо учитывать": r"необходимо учитывать",
    "стоит упомянуть": r"стоит упомянуть", "примечательно": r"примечательно",
    "интересно": r"\bинтересн(о|ый|ым|ая)\b", "кроме того": r"кроме того", "более того": r"более того",
    "помимо этого": r"помимо этого", "вместе с тем": r"вместе с тем", "в свою очередь": r"в свою очередь",
    "при этом": r"при этом", "также (в начале)": r"(?:^|[.!?]\s+)также\b",
    "таким образом": r"таким образом", "в заключение": r"в заключение\b", "подводя итог": r"подводя итог",
    "в целом": r"\bв целом\b", "в конечном счете/итоге": r"в конечном (счете|итоге)", "по сути": r"\bпо сути\b",
    "на самом деле": r"на самом деле", "иными/другими словами": r"(иными|другими) словами",
    "то есть": r"\bто есть\b", "речь идет о": r"речь ид[её]т о", "суть в том": r"суть в том",
    "здесь важно": r"здесь важно", "причем": r"\bпричем\b", "впрочем": r"\bвпрочем\b",
    "в первую очередь": r"в первую очередь",
    # 3.1 пафос
    "играет ... роль": r"игра\w+ \w+ роль|игра\w+ роль", "неотъемлемой частью": r"неотъемлем\w+ част",
    "огромное/важнейшее значение": r"(огромное|важнейшее) значение", "трудно переоценить": r"трудно переоценить",
    "особую актуальность": r"особую актуальность", "все более актуальным": r"вс[её] более актуальн",
    "наглядным примером/ярким свидетельством": r"наглядн\w+ пример|ярк\w+ свидетельств",
    "подчеркивает важность": r"подчеркива\w+ важность", "новые возможности/горизонты": r"нов\w+ (возможност|горизонт)",
    "новый вектор": r"новый вектор", "на новый уровень": r"на новый уровень", "ключевой": r"\bключев\w+",
    "фундаментальный": r"фундаментальн\w+", "уникальный": r"\bуникальн\w+", "инновационный": r"инновационн\w+",
    "беспрецедентный": r"беспрецедентн\w+", "революционный": r"революционн\w+", "всесторонний": r"всесторонн\w+",
    "комплексный подход": r"комплексн\w+ подход", "широкий спектр": r"широк\w+ спектр", "многогранный": r"многогранн\w+",
    "динамично развивающийся": r"динамично развива", "стремительно меняющийся": r"стремительно меня",
    # 3.1 зачины
    "в современном мире": r"в современном мире", "в современных реалиях": r"в современных реалиях",
    "на сегодняшний день": r"на сегодняшний день", "в наши дни": r"в наши дни", "в эпоху": r"\bв эпоху\b",
    "в условиях стремительно": r"в условиях стремительно", "в последние годы": r"в последние годы",
    # 3.1 кальки
    "вызовы": r"\bвызов(ы|ов|ам|ами)\b", "ландшафт": r"ландшафт", "экосистема": r"экосистем",
    "нарратив": r"нарратив", "драйвер": r"драйвер", "фокусироваться": r"фокусир", "адресовать": r"адресова",
    "ключевые игроки": r"ключев\w+ игрок", "имеет смысл": r"имеет смысл", "сделать акцент": r"сдела\w+ акцент",
    "погрузиться/углубиться": r"погрузит|углубит", "бесшовный": r"бесшовн", "является свидетельством": r"явля\w+ свидетельств",
    "на ежедневной основе": r"на ежедневной основе", "играет роль в": r"игра\w+ роль в",
    # 3.1 канцелярит
    "является": r"\bявля(ется|ются|лся|лась|лось|лись)\b", "представляет собой": r"представля\w+ собой",
    "осуществляется/производится/реализуется": r"осуществля\w+|\bпроизводится\b|\bреализуется\b",
    "данный": r"\bданн(ый|ая|ое|ого|ой|ом|ую)\b", "в рамках": r"в рамках", "в целях": r"\bв целях\b",
    "посредством": r"посредством", "обусловлен": r"обусловл", "в контексте": r"в контексте",
    "с точки зрения": r"с точки зрения", "в отношении": r"в отношении", "оказывает влияние": r"оказыва\w+ \w*\s?влияни",
    # 3.1 ссылки на непонятно кого
    "эксперты считают/отмечают": r"эксперт\w* (считают|отмечают)", "исследования показывают": r"исследования показывают",
    "по мнению аналитиков/экспертов": r"по мнению (аналитиков|экспертов)", "многие специалисты": r"многие специалисты",
    "принято считать": r"принято считать", "как известно": r"как известно",
}

HEDGE = r"\bмо(жет|гут)\b|\bспособ(ен|на|ны)\b|потенциально|в определенной степени|в некоторой мере|как правило|зачастую|в ряде случаев"

CLAUDE = {
    "стоит оговориться": r"стоит оговориться", "справедливости ради": r"справедливости ради",
    "честно говоря": r"честно говоря", "условно": r"\bусловно\b", "скорее": r"\bскорее\b",
    "в каком-то смысле": r"в каком-то смысле", "история про / это про": r"история про|\bэто про\b",
    "речь не о": r"речь не о", "заметно/ощутимо/существенно": r"\bзаметно\b|\bощутимо\b|\bсущественно\b",
    "здесь/тут + связка": r"(?:^|[.!?]\s+)(здесь|тут) ",
}

CONTRAST = {
    "не просто ... а": r"не просто[^.!?]{0,120}?,\s*а\b",
    "не только ... но и": r"не только[^.!?]{0,200}?но и",
    "не столько ... сколько": r"не столько[^.!?]{0,200}?сколько",
}

STARTERS = [
    "таким образом", "кроме того", "более того", "однако", "при этом", "также", "важно", "стоит", "следует",
    "во-первых", "во-вторых", "в-третьих", "в-четвертых", "в-пятых", "например", "так,", "в связи", "помимо",
    "вместе с тем", "в свою очередь", "итак", "поэтому", "но ", "зато", "правда,", "отсюда", "тем не менее",
    "в целом", "в частности", "впрочем", "причем", "иными словами", "то есть", "по сути", "несмотря",
    "примечательно", "интересно", "в результате", "в итоге", "кстати", "вдобавок", "наконец", "соответственно",
]


def load(path):
    raw = open(path, encoding="utf-8").read()
    lines = []
    lists = 0
    for ln in raw.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("[[TABLE"):
            continue
        if s.startswith("- "):
            lists += 1
            s = s[2:]
        lines.append(s)
    text = "\n".join(lines)
    text = re.sub(r"\[@[^\]]+\]", "[1]", text)
    return raw, text, lists


def sentences(text):
    t = text
    t = re.sub(r"\b([А-ЯЁA-Z])\.", r"\1§", t)  # инициалы
    for abbr in ["тыс.", "млн.", "млрд.", "т. д.", "т. е.", "т.д.", "т.е.", "др.", "см.", "с.", "г.", "гг.", "ст.", "п.", "№"]:
        t = t.replace(abbr, abbr.replace(".", "§"))
    parts = re.split(r"(?<=[.!?…])\s+(?=[«\"(А-ЯЁA-Z0-9])|\n+", t)
    return [p.replace("§", ".").strip() for p in parts if re.search(r"\w", p)]


def words(s):
    return re.findall(r"[\wЁё-]+", s)


def analyse(path):
    raw, text, lists = load(path)
    low = text.lower().replace("ё", "е")
    res = {}
    stop_hits = {k: len(re.findall(v, low, flags=re.M)) for k, v in STOP.items()}
    stop_hits = {k: v for k, v in stop_hits.items() if v}
    special = {k: stop_hits.get(k, 0) for k in ("является", "данный")}
    stop_total = sum(v for k, v in stop_hits.items() if k not in ("является", "данный"))
    contrast = {k: len(re.findall(v, low)) for k, v in CONTRAST.items()}
    claude = {k: len(re.findall(v, low, flags=re.M)) for k, v in CLAUDE.items()}
    claude = {k: v for k, v in claude.items() if v}
    chars = len(text)
    dashes = text.count("—")
    sents = sentences(text)
    lens = [len(words(s)) for s in sents]
    starters = [s for s in sents if any(s.lower().replace("ё", "е").startswith(st) for st in STARTERS)]
    markup = {
        "* или **": text.count("*"), "#": text.count("#"), "---": text.count("---"),
        "стрелки/галочки": len(re.findall(r"[→✓✔➜•]", text)),
        "эмодзи": len(re.findall(r"[\U0001F300-\U0001FAFF☀-➿]", text)),
        "плейсхолдеры [": len(re.findall(r"\[(?!\d)", text)),
        "лапки \"": text.count('"'),
    }
    paras = [p for p in text.split("\n") if p.strip()]
    para_lens = [len(sentences(p)) for p in paras]
    return dict(
        path=path, words=sum(lens), chars=chars, sentences=len(sents),
        mean=statistics.mean(lens), sd=statistics.pstdev(lens), mn=min(lens), mx=max(lens),
        short=sum(1 for x in lens if x <= 8), long=sum(1 for x in lens if x >= 30),
        stop_total=stop_total, stop_hits=stop_hits, special=special, contrast=contrast, claude=claude,
        hedges=len(re.findall(HEDGE, low)), dashes=dashes, dash_per_1000=dashes / chars * 1000,
        starter_share=len(starters) / len(sents), starters=starters, markup=markup,
        yo=raw.count("ё") + raw.count("Ё"), lists=lists, paragraphs=len(paras),
        para_sent_mean=statistics.mean(para_lens), para_sent_sd=statistics.pstdev(para_lens),
        para_sent_min=min(para_lens), para_sent_max=max(para_lens),
    )


def report(r):
    print(f"\n=== {r['path']} ===")
    print(f"Слов: {r['words']}, знаков: {r['chars']}, предложений: {r['sentences']}, абзацев: {r['paragraphs']}")
    print(f"Длина предложения: среднее {r['mean']:.1f}, ст. откл. {r['sd']:.1f}, мин {r['mn']}, макс {r['mx']}; "
          f"коротких (<=8) {r['short']}, длинных (>=30) {r['long']}")
    print(f"Предложений в абзаце: среднее {r['para_sent_mean']:.1f}, ст. откл. {r['para_sent_sd']:.1f}, "
          f"мин {r['para_sent_min']}, макс {r['para_sent_max']}")
    print(f"Стоп-лист 3.1 (без «является»/«данный»): {r['stop_total']}  -> {r['stop_hits']}")
    print(f"«является»: {r['special']['является']}, «данный»: {r['special']['данный']}")
    print(f"Противопоставления: {r['contrast']}")
    print(f"Привычки Claude (3.7): {r['claude']}")
    print(f"Хеджирование: {r['hedges']}")
    print(f"Длинные тире: {r['dashes']} ({r['dash_per_1000']:.2f} на 1000 знаков)")
    print(f"Доля предложений со связки в начале: {r['starter_share']:.1%}")
    print(f"Разметка: {r['markup']}; пунктов списков: {r['lists']}; букв ё: {r['yo']}")


# ---------- дополнительные маркеры (второй проход: разделы 3.2, 3.4, 3.7) ----------
TRIPLE_ITEM = r"[\w«»\-№]+(?: [\w«»\-№]+){0,2}"
TRIPLE = re.compile(rf"({TRIPLE_ITEM}), ({TRIPLE_ITEM}),? (?:и|или) ({TRIPLE_ITEM})")
ORDINAL_OPEN = r"^(по (первой|второй|третьей|четвертой) задаче|во-первых|во-вторых|в-третьих|в-четвертых|второй риск|третий риск|наконец)"
AUTHOR = r"на наш взгляд|по мнению автора|нам кажется|\bавтор\b|\bмы\b|наша оценка|наша общая"


def extra_metrics(text):
    low = text.lower().replace("ё", "е")
    body = re.sub(r"\[\d[^\]]*\]", "", text)
    colons = [m for m in re.finditer(r":", body)]
    triples = []
    for m in TRIPLE.finditer(body):
        before = body[max(0, m.start() - 2):m.start()]
        if before.endswith(", "):
            continue  # часть длинного перечня
        if any(re.match(r"(что|где|кто|когда|куда|как|чтобы|если|котор|а |но |зато)", g.lower()) for g in m.groups()):
            continue  # придаточные, а не перечень
        triples.append(m.group(0))
    paras = [x for x in text.split("\n") if x.strip()]
    punch = []
    for para in paras:
        ss = sentences(para)
        if len(ss) >= 3 and len(words(ss[-1])) <= 10:
            punch.append(ss[-1])
    return dict(
        colons=len(colons), colons_per_1000=len(colons) / len(body) * 1000,
        a_ne=len(re.findall(r",\s*(?:а|но) не\b", low)),
        triples=triples, pochti=len(re.findall(r"\bпочти\b", low)),
        ordinal=sum(1 for x in paras if re.match(ORDINAL_OPEN, x.lower().replace("ё", "е"))),
        punch=punch, author=len(re.findall(AUTHOR, low)),
    )


def report_extra(path):
    _, text, _ = load(path)
    x = extra_metrics(text)
    print(f"Двоеточия: {x['colons']} ({x['colons_per_1000']:.2f} на 1000 знаков)")
    print(f"Противопоставления «, а не / , но не»: {x['a_ne']}")
    print(f"Тройки перечислений: {len(x['triples'])}")
    for t in x["triples"]:
        print("   -", t)
    print(f"«почти»: {x['pochti']}; абзацев с порядковым зачином: {x['ordinal']}; авторских оборотов: {x['author']}")
    print(f"Абзацы, которые заканчиваются короткой фразой (<=10 слов): {len(x['punch'])}")
    for t in x["punch"]:
        print("   -", t)


# ---------- структура предложений (разделы 3.2 и 4.1) ----------
PREPS = {"в", "на", "по", "с", "для", "к", "из", "при", "от", "до", "за", "под", "после", "через", "у", "о"}


def structure_metrics(text):
    import collections
    paras = [x for x in text.split("\n") if x.strip()]
    sents = [s for x in paras for s in sentences(x)]
    L = [len(words(s)) for s in sents]
    n = len(L)
    band = lambda x: "≤8" if x <= 8 else "9–14" if x <= 14 else "15–25" if x <= 25 else "26–34" if x <= 34 else "35+"
    buckets = collections.Counter(band(x) for x in L)
    run = best = 0
    for x in L:
        run = run + 1 if 12 <= x <= 25 else 0
        best = max(best, run)
    jumps = sum(1 for a, c in zip(L, L[1:]) if abs(a - c) >= 12) / (n - 1)
    firsts = [words(s)[0].lower() for s in sents if words(s)]
    first_counts = collections.Counter(firsts)
    same_start = sum(1 for a, c in zip(firsts, firsts[1:]) if a == c)
    return dict(n=n, buckets={k: buckets[k] for k in ["≤8", "9–14", "15–25", "26–34", "35+"]}, run=best, jumps=jumps,
                prep_share=sum(1 for f in firsts if f in PREPS) / n, v_starts=first_counts.get("в", 0),
                distinct=len(first_counts) / n, same_start=same_start, top=first_counts.most_common(5))


def report_structure(path):
    _, text, _ = load(path)
    x = structure_metrics(text)
    n = x["n"]
    print("Длины предложений:", ", ".join(f"{k}: {v} ({v / n:.0%})" for k, v in x["buckets"].items()))
    print(f"Самая длинная серия подряд из предложений 12–25 слов: {x['run']}")
    print(f"Соседние пары с разницей в длине от 12 слов: {x['jumps']:.0%}")
    print(f"Начинаются с предлога: {x['prep_share']:.0%}; с «В»: {x['v_starts']}; "
          f"разных первых слов на предложение: {x['distinct']:.2f}; соседних с одинаковым первым словом: {x['same_start']}")
    print("Частые первые слова:", x["top"])


if __name__ == "__main__":
    for p in sys.argv[1:]:
        report(analyse(p))
        report_extra(p)
        report_structure(p)
