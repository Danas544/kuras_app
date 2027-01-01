#!/usr/bin/env python3
"""Ekranai Lietuvoje, su tikru kainos/lt.json, jei jis yra; paveikslėliai build/look.  python tests/test_lietuva_ekranas.py"""
import hashlib
import json
import os

from fakes import *
from harness import HERE, Sources, Unit, check, finish
from screenkit import QPointF, Screen

out = os.path.join(HERE, "build", "look"); os.makedirs(out, exist_ok=True)
real = os.path.join(os.path.dirname(HERE), "kainos", "lt.json")
data = json.load(open(real, encoding="utf-8")) if os.path.exists(real) else lithuania(VILNIUS)
f = Sources(); f.answer = {LT: data, OSM: osm([(1, 54.690, 25.281, {"amenity": "charging_station", "name": "Ignitis ON", "socket:type2": "2"})])}
u = Unit(f, link=True); s = Screen(u, True, out)
KNOWN = "319b4259d6e6daf0b1cdb0f5f7ae1914d3c1371cff4101d6a5461bfd9329c95f"
def drawn(c, text):
    """the squares of the code as lines of 0 and 1, hashed"""
    c.setProperty("text", text); v = c.property("code"); v = v.toVariant() if hasattr(v, "toVariant") else v; m = [["0"] * int(v["size"]) for _ in range(int(v["size"]))]
    for r in v["runs"]:
        for i in range(int(r["w"])): m[int(r["y"])][int(r["x"]) + i] = "1"
    return hashlib.sha256("\n".join("".join(r) for r in m).encode()).hexdigest()
def look(name): s.wait(0.3); s.picture(name); check(name + ": niekas neišlenda už ekrano", not s.narrow(), s.narrow())
s.until(lambda: s.find("allow")); look("lt-pradzia"); s.tap("allow"); u.gps(54.6872, 25.2797)
check("abi kortelės", s.until(lambda: s.find("cheapest")), s.texts()); look("lt-puse"); s.place(False); look("lt-visas")
check("98 nesiūlomas, nes Lietuvoje jo kainų nėra", not s.find("bar:Tik 98") and s.find("bar:95 benzinas"))
check("parašyta, kurios dienos kainos", s.says("Šiandienos kainos") or s.says(" d. kainos"), s.texts())
s.tap("bar:Dyzelinas"); check("dyzelinas", s.until(lambda: u.get("stations")["diesel"] and s.find("cheapest"))); look("lt-dyzelinas")
s.tap("bar:Įkrovimas"); check("įkrovimo vietos", s.until(lambda: s.says("Ignitis ON")), s.texts()); check("prie jų žvaigždučių nėra", not s.find("star:0") and not s.find("tab:Favourites")); look("lt-ikrovimas"); s.tap("bar:95 benzinas"); s.wait(0.5)
s.tap("settings"); s.wait(0.4); look("lt-nustatymai"); check("numatytas pilnas bakas, o užsienio raktų Lietuvoje nerodo", s.says("Pilnas XC60 T8 bakas") and not s.says("raktai"), s.texts()); s.tap("back")
first = lambda: s.until(lambda: u.get("stations")["priced"]) and u.get("stations")["items"][0]
was = first(); s.tap("star:2"); check("žvaigždutė perkelia degalinę į viršų", s.until(lambda: first()["fav"] and s.says("Kitos")) and s.find("row:0"), first()); s.tap("tab:Favourites"); s.wait(0.5); look("lt-megstamos"); check("mėgstamų skiltyje tik ji", s.find("row:0") and not s.find("row:1"))
s.tap("star:0"); check("dar kartą palietus nebe mėgstama", s.until(lambda: not first()["fav"] and s.says("Paliesk žvaigždutę")), s.texts()); look("lt-megstamu-nera"); s.tap("Rodyti degalines"); s.wait(0.4)
s.tap("tab:Discounts"); s.until(lambda: s.says("Viada")); s.tap("off+:Viada"); s.tap("off+:Viada"); c = lambda: [x["off"] for x in u.get("chains")["chains"] if x["name"] == "Viada"]
check("nuolaida po centą", s.until(lambda: c() == [20] and s.says("\u22122 ct")), c()); look("lt-nuolaidos"); check("ir ji įskaičiuota", all(i["off"] == (20 if i["name"] == "Viada" else 0) for i in u.get("stations")["items"]) and all(round(1000 * [x for x in data["s"] if x["i"] == i["id"]][0]["b"]) - 20 == i["price"] for i in u.get("stations")["items"] if i["name"] == "Viada")); s.tap("off-:Viada"); s.tap("off-:Viada"); s.until(lambda: c() == [0])
b = s.find("off+:Viada"); [b.clicked.emit() for _ in range(6)]; check("šeši greiti paspaudimai yra šeši centai", s.until(lambda: c() == [60]) and s.says("\u22126 ct"), c()); b = s.find("off-:Viada"); [b.clicked.emit() for _ in range(6)]; s.until(lambda: c() == [0])
s.tap("tab:Around"); s.wait(0.6); look("lt-aplink"); near_ = lambda: [abs(m.mapToItem(m.parentItem().parentItem(), QPointF(m.width() / 2, m.height() / 2)).y()) for m in [i for i in s.items() if i.objectName().startswith("spot:")]]; check("kainos stovi prie savo taškų", max(near_()) <= 70, near_()); n = lambda: [i for i in s.items() if i.objectName().startswith("spot:")]; check("aplink: kainos ant žemėlapio", len(n()) > 3, len(n()))
boxes = [(p.x(), p.y(), i.width(), i.height()) for i in n() for p in [i.mapToScene(QPointF(0, 0))]]; check("jos viena kitos nedengia", not any(p < q and a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3] for p, a in enumerate(boxes) for q, b in enumerate(boxes)), boxes)
count = lambda: len([1 for i in s.items() if i.metaObject().className() == "QQuickRectangle" and i.width() == 14 and i.height() == 14]) + len(n()); ten = count(); s.tap("bar:25 km"); check("25 km vaizde degalinių daugiau", s.until(lambda: s.core.property("farKm") == 25) and (s.wait(0.6) or count() > ten), (ten, count())); look("lt-aplink-toli")
s.tap("bar:2 km"); s.wait(0.6); look("lt-aplink-arti"); its = [(i["price"], k) for k, i in enumerate(u.get("stations")["items"]) if i["price"] and i["m"] <= 2040]; m = s.find("spot:%d" % min(its)[1]); away = m.mapToItem(m.parentItem().parentItem(), QPointF(m.width() / 2, m.height() / 2)).y(); check("pigiausios kaina yra prie jos taško", s.says("1 km") and abs(away) <= 70, away); s.tap(n()[0].objectName()); check("palietus kainą atsidaro degalinė", s.find("go:yes")); s.tap("go:no"); s.tap("tab:Prices"); s.wait(0.4)
s.tap("cheapest"); c = s.find("qr"); got = s.core.property("chosen"); got = got.toVariant() if hasattr(got, "toVariant") else got
to = "%.5f,%.5f" % (got["lat"] / 1e6, got["lon"] / 1e6)
check("ta vieta yra kainų sąraše", any(x["n"] == got["name"] and "%.5f,%.5f" % (x["y"], x["x"]) == to for x in data["s"]), (got["name"], to))
check("kodas atidaro Waze su degalinės vieta", c.property("text") == "https://waze.com/ul?ll=" + to + "&navigate=yes", c.property("text")); look("lt-vesti")
s.tap("bar:Google"); check("arba Google Maps", c.property("text") == "https://www.google.com/maps/dir/?api=1&destination=" + to and c.property("text").startswith("https://www.google.com/"), c.property("text")); look("lt-vesti-google")
s.place(True); s.wait(0.3); box = s.find("go:no"); check("telpa ir į pusę ekrano", box.mapToScene(QPointF(0, box.height())).y() < 84 + 576 and c.property("unit") >= 6, c.property("unit")); look("lt-vesti-puse");
check("kodas toks pat, kokį duoda biblioteka qrcode (L, kaukė 2)", drawn(c, "https://waze.com/ul?ll=54.68720,25.27970&navigate=yes") == KNOWN, "pasikeitė qml/Qr.qml")
s.tap("star"); check("mėgstama ir iš degalinės lango", s.until(lambda: s.find("star").property("icon") == "star_on" and first()["fav"])); s.tap("off+:" + got["name"]); check("nuolaida ir iš degalinės lango", s.until(lambda: s.says("be nuolaidos")), s.texts()); s.tap("go:no"); s.place(False)
kaunas = [x for x in data["s"] if x["a"].endswith("Kaunas") and x.get("b") and x["n"] == "Viada"]; kaunas = kaunas[0] if kaunas else None
if kaunas:
    u.post("discount", chain=got["name"], off=0); u.post("favourite", id=int(got["id"]), on=0); u.post("favourite", id=kaunas["i"], on=1); s.tap("tab:Favourites"); s.until(lambda: s.says(kaunas["a"])); s.wait(0.4); s.tap("row:0")
    s.tap("star"); check("toli esančią nuėmus, jos langas tai rodo", s.until(lambda: s.find("star").property("icon") == "star_outline" and not first()["fav"]), s.texts()); s.tap("off+:Viada"); check("ir nuolaida jame matoma", s.until(lambda: s.says("be nuolaidos")), s.texts())
    s.tap("star"); check("ir vėl įsimenama", s.until(lambda: s.find("star").property("icon") == "star_on" and first()["fav"]), s.texts()); s.core.setProperty("toast", "Bandymas"); s.wait(0.2); t = [i for i in s.items() if i.property("text") == "Bandymas"][0]; check("pranešimas neuždengia mygtukų", t.mapToScene(QPointF(0, 0)).y() < s.find("go:yes").mapToScene(QPointF(0, 0)).y() - 60)
    s.core.setProperty("toast", ""); s.tap("go:no")
check("QML be įspėjimų", not s.warnings, s.warnings[:6])
u.end()
finish()
