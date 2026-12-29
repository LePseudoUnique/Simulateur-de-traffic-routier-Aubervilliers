"""Compare, appel par appel, l'evaluate() d'origine (v62) et celui de la v65 dans les mêmes conditions."""
import sys, time, ast, importlib.util, os, collections
old, new, sautes, n_max = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); args = sys.argv[5:]
sp = importlib.util.spec_from_file_location("n", new); N = importlib.util.module_from_spec(sp); sys.modules["n"] = N; sp.loader.exec_module(N)
src = open(old, encoding="utf8").read(); t = ast.parse(src)
f = next(x for x in t.body if isinstance(x, ast.FunctionDef) and x.name == "evaluate"); f.name = "_evaluate_v62"
exec(compile(ast.Module([f], []), old, "exec"), N.__dict__)
ev, eo = N.evaluate, N._evaluate_v62; C = collections.Counter(); k = 0
def diff(a, b, p=""):
    if isinstance(a, dict):
        if set(a) != set(b): return [(p, "cles", len(a), len(b))]
        r = [] if (list(a) == list(b) or p == "usage_names" or p == "") else [(p, "ordre")]
        for x in a: r += diff(a[x], b[x], p if len(p) > 40 else f"{p}/{x}" if p else str(x))
        return r[:6]
    return [] if (a == b or (a != a and b != b)) else [(p, a, b)]
def wrap(*a, **kw):
    global k; k += 1
    if k <= sautes: return ev(*a, **kw)
    t0 = time.time(); y = ev(*a, **kw); t1 = time.time(); x = eo(*a, **kw); t2 = time.time()
    d = diff(x, y); C["new"] += t1 - t0; C["old"] += t2 - t1
    print(f"@@ {k} v62 {t2-t1:.2f}s v65 {t1-t0:.2f}s iters={kw.get('iters_override')} pk={kw.get('peak_hour')} rep={kw.get('republique_ow')} l15={kw.get('ligne_15')} trk={bool(kw.get('track_edges'))}", "IDENTIQUE" if not d else d, flush=True)
    if k >= sautes + n_max: print("@@ total", dict(C), flush=True); os._exit(0)
    return y
N.evaluate = wrap; N.main(args)
