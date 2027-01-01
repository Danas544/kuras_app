#!/usr/bin/env python3
"""„Įpyliau čia“: nuo lango „Kuras LT“ iki įrašo „Knygelėje“.  python tests/test_ipyliau.py"""
import importlib.util
import json
import os
import subprocess
import time
import urllib.parse
import urllib.request

from fakes import *
from harness import HERE, Sources, Unit, check, finish
from screenkit import Screen

out = os.path.join(HERE, "build", "look"); os.makedirs(out, exist_ok=True)
f = Sources(); f.answer = {LT: lithuania(VILNIUS), OSM: osm([])}
u = Unit(f, link=True); s = Screen(u, True, out); today = int(time.time() // 86400)
fills = lambda: json.load(open(os.path.join(u.data, "fills.json"), encoding="utf-8"))["fills"]
def tap(keys): [s.tap("fill:key" + k) for k in keys]
s.until(lambda: s.find("allow")); s.tap("allow"); u.gps(54.6872, 25.2797); s.until(lambda: s.find("cheapest"))
check("be „Knygelės“ programa tai žino", u.get("state")["book"] is False)
share = lambda folder: json.load(open(os.path.join(folder, "share.json"), encoding="utf-8"))
it = [x for x in u.get("stations")["items"] if x["cheapest"]][0]; sh = share(u.data)
check("„Skydeliui“: pigiausia degalinė", sorted(sh) == sorted("v price m east north diesel at name".split()) and (sh["price"], sh["m"], sh["east"], sh["north"], sh["name"]) == (it["price"], it["m"], it["east"], it["north"], it["name"]), sh)
s.tap("cheapest"); s.until(lambda: s.find("go:fill")); s.wait(0.4); s.picture("ipyliau-degaline"); check("telpa", not s.narrow(), s.narrow())
it = s.core.property("chosen"); it = it.toVariant() if hasattr(it, "toVariant") else it
s.tap("go:fill"); s.until(lambda: s.find("fill:yes")); check("tuščio įrašyti neleidžia", not s.find("fill:yes").property("on"))
tap("38,256"); check("litrai, du skaičiai po kablelio", s.says("38,25 l"), s.texts())
ct = round(38250 * it["price"] / 10000); check("suma pagal kainą", s.says("%d,%02d €" % divmod(ct, 100)), (ct, s.texts()))
s.tap("fill:row2"); tap("84210"); s.wait(0.3); s.picture("ipyliau-puse"); check("rida", s.says("84 210 km"), s.texts()); check("telpa pusėje ekrano", not s.narrow(), s.narrow())
s.place(False); s.wait(0.4); s.picture("ipyliau-visas"); s.tap("fill:yes")
check("įrašyta", s.until(lambda: os.path.exists(os.path.join(u.data, "fills.json")) and len(fills()) == 1) and s.says("Įdiek „Knygelę“") and not s.find("fill:yes"), s.texts())
r = fills()[0]; check("teisingi skaičiai", (r["ml"], r["ct"], r["km"], r["f"]) == (38250, ct, 84210, 1) and abs(r["d"] - today) <= 1, r)
# suma ranka, be ridos, ne pilnas
s.tap("cheapest"); s.until(lambda: s.find("go:fill")); s.tap("go:fill"); s.until(lambda: s.find("fill:yes")); tap("10"); s.tap("fill:row1"); tap("15,5"); s.tap("fill:full"); s.tap("fill:yes")
check("sumą galima įrašyti pačiam", s.until(lambda: len(fills()) == 2) and (fills()[1]["ct"], fills()[1]["km"], fills()[1]["f"]) == (1550, 0, 0) and fills()[1]["id"] > r["id"], fills())
f0 = u.post("fill", day=today, ml=5000, ct=900, km=94210); check("rida, per didelė praeitai, perklausiama", not f0["ok"] and "does not fit" in f0["error"] and len(fills()) == 2, f0)
check("per maža taip pat, o neteisinga data atmetama", not u.post("fill", day=today, ml=5000, ct=900, km=84000)["ok"] and not u.post("fill", day=today - 400, ml=5000, ct=900)["ok"] and len(fills()) == 2)
s.tap("cheapest"); s.until(lambda: s.find("go:fill")); s.tap("go:fill"); s.until(lambda: s.find("fill:yes")); tap("20"); s.tap("fill:row2"); tap("94210"); s.tap("fill:yes")
check("ekrane: klausia", s.until(lambda: s.says("Rida labai skiriasi")) and s.find("fill:yes") and len(fills()) == 2, s.texts()); s.wait(0.3); s.picture("ipyliau-rida")
s.tap("fill:yes"); check("paspaudus dar kartą įrašo", s.until(lambda: len(fills()) == 3) and fills()[2]["km"] == 94210, fills())
check("netinkami skaičiai atmetami", not u.post("fill", day=today, ml=50, ct=100)["ok"] and not u.post("fill", day=today, ml=5000, ct=0)["ok"] and len(fills()) == 3)
for i in range(205): u.post("fill", day=today, ml=1000 + i, ct=100, name="A")
check("laikomi 200 naujausių", len(fills()) == 200 and fills()[-1]["ml"] == 1204)
u.kill(); u.start(); u.post("fill", day=today, ml=7777, ct=900); check("po paleidimo iš naujo seni lieka", len(fills()) == 200 and fills()[-2]["ml"] == 1204)

# „Knygelė“ tame pačiame diske
K = os.path.join(os.path.dirname(os.path.dirname(HERE)), "knygele_app", "programa"); svc = os.path.join(K, "build", "host", "booksvc.exe" if os.name == "nt" else "booksvc")
q = os.path.join(u.root, "HDD3", "Qt", "0x000000C8"); os.makedirs(os.path.join(q, "app")); open(os.path.join(q, "app", "Knygele.exe"), "w").close()
check("įdiegta „Knygelė“ pastebima", u.get("state")["book"] is True)
import socket
with socket.socket() as x: x.bind(("127.0.0.1", 0)); port = x.getsockname()[1]
def ask(m, path, **a):
    with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d/api/%s?%s" % (port, path, urllib.parse.urlencode(a)), method=m), timeout=10) as r: return json.loads(r.read())
def up():
    p = subprocess.Popen([svc, "--root", u.root, "--port", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        try: ask("GET", "log"); return p
        except OSError: time.sleep(0.05)
    raise SystemExit("„Knygelė“ neatsako")
def write(rows): json.dump({"v": 1, "fills": rows}, open(os.path.join(u.data, "fills.json"), "w"))
def row(i, d, ml, km, full=1, ct=5000, sv=0): return {"id": i, "d": today - d, "ml": ml, "ct": ct, "sv": sv, "km": km, "f": full, "n": "A"}
p = up()
try:
    write([row(100, 30, 40000, 50000), row(101, 20, 20000, 0, 0), row(102, 10, 30000, 51000, sv=120)])
    check("kol nėra ridos, nieko neima", ask("GET", "state", today=today)["records"] == 0)
    ask("POST", "km", km=51500, day=today); st = ask("GET", "state", today=today); check("paima visus tris", st["records"] == 3, st["records"])
    b = {}; [b.update({i["day"]: i for i in ask("GET", "records", today=today, year=y)["items"]}) for y in {time.gmtime((today - k) * 86400).tm_year for k in (0, 30)}]
    check("sąnaudos nuo bako iki bako: (20 + 30) l per 1000 km", b[today - 10]["use"] == 50 and b[today - 30]["use"] == 0 and b[today - 20]["use"] == 0, b)
    sh = share(os.path.join(q, "data"))
    check("„Skydeliui“: tikros sąnaudos ir terminai", sh["use0"] == 50 and "use1" not in sh and sh["day"] == today and sh["oil"] == 0 and set("v day rate oil oilKm oilDue oilUsed ta ins".split()) <= set(sh), sh)
    check("neįrašyta rida spėjama", b[today - 20]["about"] and 50000 < b[today - 20]["km"] < 51000, b)
    ask("GET", "state", today=today); check("antrą kartą neima", ask("GET", "state", today=today)["records"] == 3)
    ask("POST", "remove", id=b[today - 20]["id"]); p.kill(); p.wait(); p = up(); check("ištrintas negrįžta ir po paleidimo", ask("GET", "state", today=today)["records"] == 2)
    write([row(102, 10, 30000, 51000), row(103, 1, 30000, 515000), row(104, 1, 0, 51490), row(105, 0, 25000, 51520)]); st = ask("GET", "state", today=today)
    check("neįmanoma rida nesugadina knygelės, tuščias praleidžiamas", st["records"] == 4 and st["km"]["last"] == 51520, (st["records"], st["km"]))
    b = [i for y in (2026, 2027, 2028) for i in ask("GET", "records", today=today, year=y)["items"]]
    check("netinkama rida matoma prie įrašo", any(i["typed"] == 515000 and i["about"] for i in b), b)
    open(os.path.join(u.data, "fills.json"), "w").write('{"fills":['); check("sugadintas failas nekenkia", ask("GET", "state", today=today)["records"] == 4)
    os.remove(os.path.join(u.data, "fills.json")); check("ir dingęs", ask("GET", "state", today=today)["records"] == 4)
    # klaidinga rida, kuri dar įmanoma, ir jos ištrynimas
    def fresh():
        global p
        p.kill(); p.wait(); [os.remove(os.path.join(q, "data", n)) for n in os.listdir(os.path.join(q, "data")) if n.startswith("book")]; p = up()
    def recs(): return sorted((i for y in (2026, 2027, 2028) for i in ask("GET", "records", today=today, year=y)["items"] if i["k"] == "fuel" and i["day"]), key=lambda i: i["day"])
    fresh(); ask("POST", "km", km=52000, day=today - 40); write([row(200, 30, 40000, 62400), row(201, 20, 40000, 52900), row(202, 10, 40000, 53400)]); st = ask("GET", "state", today=today); r3 = recs()
    check("10 000 km klaida nepriimama, kitos lieka", [i["typed"] for i in r3] == [62400, 0, 0] and [i["km"] for i in r3[1:]] == [52900, 53400] and st["km"]["last"] == 53400 and r3[2]["use"] == 80, (r3, st["km"]))
    fresh(); ask("POST", "km", km=52000, day=today - 40); write([row(210, 30, 40000, 56400), row(211, 20, 40000, 52900), row(212, 10, 40000, 53400)]); ask("GET", "state", today=today); r3 = recs()
    check("mažesnė klaida priimama, kitos pažymėtos", [i["typed"] for i in r3] == [0, 52900, 53400], r3)
    p.kill(); p.wait(); p = up(); check("ir po paleidimo iš naujo", [i["typed"] for i in recs()] == [0, 52900, 53400])
    ask("POST", "remove", id=r3[0]["id"]); r3 = recs(); check("ją ištrynus, teisingos grįžta", [(i["km"], i["typed"]) for i in r3] == [(52900, 0), (53400, 0)] and ask("GET", "state", today=today)["km"]["last"] == 53400, r3)
    # laikrodis skubėjo
    fresh(); ask("POST", "km", km=52000, day=today - 40); ask("POST", "km", km=52500, day=today + 300); write([row(900000, -30, 40000, 52600), row(900001, 5, 40000, 53000)]); st = ask("GET", "state", today=today)
    check("būsimos dienos nekliudo", [i["typed"] for i in recs()] == [0, 52600] and st["km"]["last"] == 53000, (recs(), st["km"]))
    json.dump({"v": 1, "series": 7, "fills": [row(5, 1, 20000, 53100)]}, open(os.path.join(u.data, "fills.json"), "w")); check("naujas sąrašas su mažesniais numeriais paimamas", ask("GET", "state", today=today)["records"] == 3)
    ask("GET", "state", today=today); check("ir tik kartą", ask("GET", "state", today=today)["records"] == 3)
    fresh(); ask("POST", "km", km=51830, day=today); write([row(300, 0, 40000, 51800)]); st = ask("GET", "state", today=today); check("tos dienos didesnė rida nemažinama", st["km"]["last"] == 51830 and recs()[0]["km"] == 51800 and not recs()[0]["about"], (st["km"], recs()))
    fresh(); ask("POST", "km", km=51500, day=today); write([row(102, 10, 30000, 51000)]); ask("GET", "state", today=today)
    ask("POST", "done", k="oil", day=today - 30, km=50000); ask("GET", "state", today=today); so = share(os.path.join(q, "data")); check("ir tepalų likutis", so["oil"] == 1 and so["oilDue"] == today - 30 + 365 and 0 < so["oilUsed"] < 1000 and 13000 < so["oilKm"] < 15000, so)
    os.remove(os.path.join(q, "data", "book.json")); [os.remove(os.path.join(q, "data", n)) for n in os.listdir(os.path.join(q, "data")) if n.startswith("book")]
finally: p.kill(); p.wait()
u.kill(); open(os.path.join(u.data, "fills.json"), "w").write('{"v":1,"fills":[{"id":'); u.start(); u.post("fill", day=today, ml=7000, ct=900)
check("sugadintas sąrašas atidedamas, ne perrašomas", os.path.exists(os.path.join(u.data, "fills-old1.json")) and len(fills()) == 1 and json.load(open(os.path.join(u.data, "fills.json"), encoding="utf-8"))["series"] > 0)
u.end(); finish()
