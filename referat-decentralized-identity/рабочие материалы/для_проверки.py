"""Готовит текст выступления к проверке: убирает пометки слайдов и жирный шрифт вопросов."""
import re, sys
src, dst = sys.argv[1], sys.argv[2]
out = []
for ln in open(src, encoding="utf-8"):
    s = ln.rstrip("\n")
    s = re.sub(r"^\*\*\(Слайд \d+\)\*\*\s*", "", s)
    s = re.sub(r"^\*\*(.+?)\*\*$", r"\1", s)
    if s.startswith("На защиту отводится"):
        continue  # служебная пометка для читателя, не текст доклада
    out.append(s)
open(dst, "w", encoding="utf-8").write("\n".join(out) + "\n")
