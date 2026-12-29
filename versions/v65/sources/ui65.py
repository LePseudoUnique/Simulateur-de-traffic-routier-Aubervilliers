"""Page v65 : celle de la v64, seul le numéro de version change. usage : ui65.py ui_base_v64.html ui.html"""
import sys, re
u = open(sys.argv[1], encoding="utf8").read()
u, n = re.subn(r"(<title>Simulateur Aubervilliers, version )\d+", r"\g<1>65", u)
assert n == 1
open(sys.argv[2], "w", encoding="utf8").write(u)
