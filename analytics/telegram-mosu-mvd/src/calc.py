import formulas, sys, os, numpy as np
xl=formulas.ExcelModel().loads(sys.argv[1]).finish()
sol=xl.calculate()
res={}
for k,v in sol.items():
    try: val=v.value[0,0] if hasattr(v,'value') else v
    except Exception: val=v
    res[k]=val
errs={k:v for k,v in res.items() if isinstance(v,(str,)) and str(v).startswith('#') or type(v).__name__ in ('XlError',)}
print('cells',len(res),'errors',len(errs)); print(list(errs.items())[:20])
import json; json.dump({str(k):str(v) for k,v in res.items()},open(sys.argv[2],"w"),ensure_ascii=False)
