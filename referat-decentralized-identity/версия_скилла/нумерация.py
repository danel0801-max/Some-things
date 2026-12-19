"""Ключи [@key] → номера в порядке упоминания, таблица 1 и список источников (ГОСТ 7.1, номер без точки)."""
import importlib.util, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent
src_dir = here.parent / "рабочие материалы"
spec = importlib.util.spec_from_file_location("sb", src_dir / "сборка_docx.py"); sys.argv = [sys.argv[0]]
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
BIB = dict(m.BIB); BIB["iso"] = BIB.pop("_iso")
T = m.TABLE1
text = (here / "реферат_итог_ключи.md").read_text(encoding="utf-8")
table = "\n".join([T["caption"], "", "| " + " | ".join(T["header"]) + " |", "|" + "---|" * len(T["header"])]
                  + ["| " + " | ".join(r) + " |" for r in T["rows"]] + ["", T["note"]])
text = text.replace("[[TABLE1]]", table)
order = []
def repl(mm):
    out = []
    for part in mm.group(1).split(";"):
        k = re.match(r"@(\w+)(.*)", part.strip())
        key, tail = k.group(1), k.group(2)
        if key not in BIB: raise SystemExit("нет источника " + key)
        if key not in order: order.append(key)
        out.append(f"{order.index(key) + 1}{tail}")
    return "[" + "; ".join(out) + "]"
text = re.sub(r"\[(@[^\]]+)\]", repl, text).rstrip()
bib = "\n\n".join(f"{i} {BIB[k]}" for i, k in enumerate(order, 1))
(here / "реферат_итог.md").write_text(text + "\n\n# СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ\n\n" + bib + "\n", encoding="utf-8")
print("источников:", len(order), "| не использованы:", sorted(set(BIB) - set(order)))
