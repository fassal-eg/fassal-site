"""Exit 0 if prices/products differ from the committed data (ignoring fetch times), else exit 1."""
import json, subprocess, sys
def norm(rows): return sorted([{k: v for k, v in r.items() if k != "fetched_at"} for r in rows], key=lambda r: r["id"], reverse=False)
try: old = json.loads(subprocess.check_output(["git", "show", "HEAD:data/verified.json"], stderr=subprocess.DEVNULL))
except Exception: old = []
new = json.load(open("data/verified.json"))
sys.exit(0 if norm(old) != norm(new) else 1)
