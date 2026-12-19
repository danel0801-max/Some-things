# /// script
# dependencies = ["pymupdf>=1.24", "shapely>=2"]
# ///
"""Cache the brand artwork read from the brand-book PDF (logo.raw_artwork) as WKT in logo_cache.json,
so models can be built where PyMuPDF is not installed."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import logo
art = logo.raw_artwork()
out = Path(__file__).parent / "logo_cache.json"
out.write_text(json.dumps({k: v.wkt for k, v in art.items()}))
print("cached", {k: round(v.area, 1) for k, v in art.items()}, "->", out)
