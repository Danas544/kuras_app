#!/usr/bin/env python3
"""The service against stand-ins for every source.  python tests/test_service.py [part of a name ...]"""
import os
import re
import sys
import time

from fakes import *
from harness import Sources, Unit, check, finish

TESTS = {}
def test(f): TESTS[f.__name__] = f; return f


def start(answers, place, link=False, **sets):
    f = Sources(); f.answer = answers
    u = Unit(f, link=link)
    if place: u.place(place)
    for k, v in sets.items(): u.post("set", key=k, value=v)
    u.post("online", on=1)
    return f, u


def marked(g, what): return next((i for i in g["items"] if i[what]), {"name": None, "price": 0})


@test
def asks_first():
    f = Sources(); f.answer = {OSM: osm(BRISBANE)}
    u = Unit(f); u.place("brisbane")
    for _ in range(8): u.get("state"); time.sleep(0.1)
    check("nothing goes online before the user says yes", not f.asked, f.asked)
    u.post("online", on=1); u.stations(); check("and after it does", f.hosts() == [OSM], f.hosts())
    lat, lon = re.search(r"around:\d+,([-\d.]+),([-\d.]+)", f.asked[0][1]["data"]).groups()
    check("the position is sent rounded to 0.01 degree", (lat, lon) == ("-27.47", "153.03"), (lat, lon))
    u.end()


@test
def lietuva():
    f, u = start({LT: lithuania(VILNIUS)}, "vilnius", link=True); g = u.stations(lambda g: g["priced"])
    names = [i["name"] for i in g["items"]]
    check("Lithuania: petrol, the cheapest", marked(g, "cheapest")["name"] == "Pigi Toliau" and marked(g, "cheapest")["price"] == 1599, marked(g, "cheapest"))
    check("the nearest", marked(g, "nearest")["name"] == "Artima Brangi", marked(g, "nearest"))
    check("a price of three weeks ago is not the cheapest, and one without petrol is not listed", "Tik Dyzelinas" not in names, names)
    check("in euros, with who it is from", g["currency"] == "EUR" and "LEA" in g["credit"], g["credit"])
    check("letters survive", any("Žalgirio" in i["addr"] for i in g["items"]))
    path = f.asked[1][0]; check("where the car is is not in the question", path == "/raw.githubusercontent.com/Danas544/kuras_app/main/kainos/lt.json" and not f.asked[1][1] and f.hosts()[0] == LEA, f.asked[:2])
    check("the screen knows the country", u.get("state")["cc"] == "LT")
    u.post("set", key="grade", value="diesel"); g = u.stations(lambda g: g["diesel"] and g["loaded"]); check("diesel", marked(g, "cheapest")["price"] == 2049, marked(g, "cheapest"))
    u.post("set", key="grade", value="98"); g = u.stations(lambda g: g["no98"]); check("98: said that there is none, and 95 shown", marked(g, "cheapest")["price"] == 1599, marked(g, "cheapest"))
    u.post("set", key="grade", value="95"); u.stations(lambda g: g["priced"]); n = len(f.asked); u.post("place", name="Kaunas", lat=54899, lon=23900)
    g = u.stations(lambda g: marked(g, "nearest")["name"] == "Kauno Pigiausia"); check("Kaunas from the same list, without asking again", marked(g, "cheapest")["price"] == 1549 and len(f.asked) == n, (marked(g, "cheapest"), len(f.asked) - n))
    u.kill(); f.status[LT] = 500; u.start(); g = u.stations(lambda g: g["loaded"]); check("the list is there at once after a restart", g["priced"] and marked(g, "nearest")["name"] == "Kauno Pigiausia", marked(g, "nearest"))
    u.end()


@test
def gyvos():
    V = "Vilniaus m. sav."; rows = [("AB Orlen  Baltics Retail", V, "Vilnius, Žalgirio g. 1, 06118", 54.6880, 25.2800, 1.799, 2.199, 0), ("UAB Viada LT", V, "Vilnius, Parko g. 3A, LT-06118", 54.7100, 25.3000, 1.599, None, 30),
        ("UAB „Sena“", V, "Kalnujų k. 1, 60191", 54.6900, 25.2700, 1.399, 1.899, 70)]
    f, u = start({LEA: lea(rows), LT: lithuania(VILNIUS)}, "vilnius", link=True); g = u.stations(lambda g: g["priced"]); by = {i["name"]: i for i in g["items"]}
    check("live: only the agency is asked, and not where the car is", f.hosts() == [LEA] and f.asked[0][0] == "/" + LEA + "/api/v1/public/prices/latest" and not f.asked[0][1], f.asked)
    check("names and addresses as in the spare list", [(n, by[n]["addr"]) for n in ("Orlen", "Viada", "Sena")] == [("Orlen", "Žalgirio g. 1, Vilnius"), ("Viada", "Parko g. 3A, Vilnius"), ("Sena", "Kalnujų k. 1")], by)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "kainos")); import kainos
    check("and the same number", by["Orlen"]["id"] == kainos.number_of(("AB Orlen Baltics Retail", V, "Vilnius, Žalgirio g. 1, 06118")), by["Orlen"])
    check("a price set a month ago still holds and is the cheapest, one of 70 days is not", marked(g, "cheapest")["name"] == "Viada" and by["Viada"]["when"] > time.time() - 60 and by["Sena"]["when"] < time.time() - 60 * 86400, by)
    rows[0] = rows[0][:5] + (1.499,) + rows[0][6:]; f.answer[LEA] = lea(rows); u.post("refresh"); g = u.stations(lambda g: marked(g, "cheapest")["price"] == 1499); check("a changed price is there after a refresh", marked(g, "cheapest")["name"] == "Orlen", g["items"][:3])
    u.post("set", key="grade", value="diesel"); g = u.stations(lambda g: g["diesel"] and g["loaded"]); check("diesel, and not where there is none", marked(g, "nearest")["name"] == "Orlen" and "Viada" not in [i["name"] for i in g["items"]], g["items"][:3])
    u.post("set", key="grade", value="95"); u.stations(lambda g: g["priced"] and not g["diesel"])
    for what, bad in (("an answer cut short", lea(rows, 5)), ("another kind of answer", {"error": "x"})):
        f.answer[LEA] = bad; n = len(f.asked); u.post("refresh"); u.until(lambda s: len(f.asked) >= n + 2); g = u.stations(lambda g: marked(g, "cheapest")["name"] == "Pigi Toliau"); check(what + ": the spare list", f.hosts()[n:n + 2] == [LEA, LT], f.hosts()[n:])
    u.end()


@test
def savos():
    f, u = start({LT: lithuania(VILNIUS)}, "vilnius", link=True); g = u.stations(lambda g: g["priced"]); by = lambda g, n: [i for i in g["items"] if i["name"] == n][0]
    check("a full tank is what is reckoned with", u.get("state")["settings"]["fill"] == "50", u.get("state")["settings"])
    check("no favourites or discounts to begin with", not any(i["fav"] or i["off"] for i in g["items"]), g["items"])
    u.post("discount", chain="Artima Brangi", off=250); g = u.stations(lambda g: by(g, "Artima Brangi")["off"]); a = by(g, "Artima Brangi")
    check("a discount is taken off, and can make a station the cheapest", (a["price"], a["off"], a["cheapest"], a["best"]) == (1549, 250, True, True) and marked(g, "base")["saves"] == 0, a)
    check("no other chain gets it", by(g, "Pigi Toliau")["price"] == 1599 and not by(g, "Pigi Toliau")["off"], g["items"])
    check("what cannot be a discount is refused", not u.post("discount", chain="Artima Brangi", off=301)["ok"] and not u.post("discount", chain="", off=10)["ok"] and not u.post("discount", chain="Artima Brangi")["ok"])
    c = u.get("chains")["chains"]; check("the chains: small ones only when they have a discount", [(x["name"], x["count"], x["off"]) for x in c] == [("Artima Brangi", 1, 250)], c)
    k = 9; u.post("favourite", id=k, on=1); g = u.stations(lambda g: g["items"][0]["fav"]); check("a favourite is the first, however far", g["items"][0]["name"] == "Kauno Pigiausia" and g["items"][0]["m"] > 80000, g["items"][0])
    check("and is not the cheapest here", not g["items"][0]["cheapest"] and marked(g, "cheapest")["name"] == "Artima Brangi", g["items"][0])
    u.post("set", key="mode", value="charge"); f.answer[OSM] = osm([(9, 54.6881, 25.2801, {"amenity": "charging_station", "name": "Kita"})]); g = u.stations(lambda g: g["loaded"] and g["items"]); check("the number of a station is of one source only", not g["items"][0]["fav"], g["items"]); u.post("set", key="mode", value="fuel")
    u.kill(); u.start(); g = u.stations(lambda g: g["priced"]); check("both are there after a restart", g["items"][0]["fav"] and by(g, "Artima Brangi")["off"] == 250, g["items"][:2])
    u.post("favourite", id=k, on=0); u.post("discount", chain="Artima Brangi", off=0); g = u.stations(lambda g: not g["items"][0]["fav"]); check("and can be taken away", not any(i["off"] for i in g["items"]) and not u.get("chains")["chains"], g["items"])
    p = os.path.join(u.data, "settings.json"); u.kill(); s = open(p, encoding="utf-8").read(); open(p, "w", encoding="utf-8").write(s.replace('"tank":1,', "").replace('"fill":"50"', '"fill":"40"')); u.start(); check("40 litres that nobody chose become the tank", u.get("state")["settings"]["fill"] == "50")
    u.post("set", key="fill", value="40"); u.kill(); u.start(); check("40 litres that were chosen stay", u.get("state")["settings"]["fill"] == "40")
    u.kill(); open(os.path.join(u.data, "mine.json"), "w").write("{broken"); u.start(); check("a broken file does no harm", u.get("state")["version"] and not u.get("chains")["chains"]); u.end()


@test
def toli():
    near = [(2 * i + 1, 54.6872 + 0.0006 * i, 25.2797, "Arti %d" % i, 1.7, 1.8, 0) for i in range(100)]; far = [(2 * i + 1001, 54.8990 + 0.001 * i, 23.9, "Kaune %d" % i, 1.4, 1.5, 0) for i in range(41)]
    f, u = start({LT: lithuania(near + far + [(5001, 54.8400, 25.2797, "Už 17 km", 1.2, 1.5, 0)])}, "vilnius", link=True); g = u.stations(lambda g: g["priced"]); names = lambda g: [i["name"] for i in g["items"]]
    check("a hundred stations within the radius: all are listed", len(g["items"]) == 100, len(g["items"]))
    w = u.get("stations", km=25); check("farther out when that is asked for, with the same cheapest", "Už 17 km" in names(w) and not marked(w, "cheapest")["name"].startswith("Už") and "Už 17 km" not in names(u.get("stations", km=2)), names(w)[:3])
    ok = [u.post("favourite", id=s[0], on=1)["ok"] for s in far]; g = u.get("stations"); check("40 favourites and no more, and they take no place from the others", ok == [True] * 40 + [False] and len(g["items"]) == 140, (ok.count(True), len(g["items"])))
    u.end()


@test
def dingusi():
    f, u = start({LT: lithuania(VILNIUS)}, "vilnius", link=True); g = u.stations(lambda g: g["priced"]); by = lambda g, n: ([i for i in g["items"] if i["name"] == n] or [None])[0]
    u.post("set", key="grade", value="diesel"); g = u.stations(lambda g: g["diesel"] and g["loaded"]); u.post("favourite", id=7, on=1)
    u.post("set", key="grade", value="95"); g = u.stations(lambda g: not g["diesel"] and g["priced"]); a = by(g, "Tik Dyzelinas")
    check("a favourite without this fuel is still there, without a price", a and a["fav"] and a["price"] == 0 and a["addr"] and not (a["nearest"] or a["cheapest"] or a["best"]), a)
    check("and one can still drive to it", u.post("go", lat=a["lat"], lon=a["lon"])["ok"]); u.kill(); u.start(); g = u.stations(lambda g: g["priced"]); check("also after a restart", by(g, "Tik Dyzelinas") and by(g, "Tik Dyzelinas")["fav"], g["items"][:2])
    m = os.path.join(u.data, "mine.json"); u.kill(); good = open(m, encoding="utf-8").read(); open(m + ".tmp", "w", encoding="utf-8").write(good); open(m, "w").write("{broken"); u.start(); g = u.stations(lambda g: g["priced"]); check("a broken file: the one beside it is read", by(g, "Tik Dyzelinas") is not None, u.log()[-300:])
    u.post("favourite", id=7, on=0); g = u.stations(lambda g: not by(g, "Tik Dyzelinas")); check("and it can be taken away", by(g, "Tik Dyzelinas") is None); check("a number that is nowhere is refused", not u.post("favourite", id=123457, on=1)["ok"])
    u.post("set", key="mode", value="charge"); f.answer[OSM] = osm([(9, 54.6881, 25.2801, {"amenity": "charging_station", "name": "Kita"})]); g = u.stations(lambda g: g["loaded"] and g["items"]); check("a source without lasting numbers gives none", all(i["id"] == 0 for i in g["items"]), g["items"]); u.end()
    f, u = start({WA: wa(WA95, WA98)}, "perth, australia"); g = u.stations(); check("numbers made from names fit, and are accepted", all(0 < i["id"] < 2 ** 31 and u.post("favourite", id=i["id"], on=1)["ok"] for i in g["items"]), g["items"]); u.end()


@test
def lietuva_visa():
    rows = [(2 * i + 1, 54.0 + (i % 40) * 0.05, 21.5 + (i // 40) * 0.2, "Degalinė %d" % i, 1.5 + (i * 37 % 400) / 1000, 2.0, 0) for i in range(1000)]
    f, u = start({LT: lithuania(rows)}, "vilnius"); t = time.time(); g = u.stations(lambda g: g["priced"], 20)
    check("a thousand stations: all fit, and quickly", "1000 stations from lt" in u.log() and time.time() - t < 10, u.log()[-300:])
    t = time.time(); u.get("stations"); check("and are sorted in no time", time.time() - t < 1, time.time() - t)
    f.answer[LT] = {"format": 1, "s": []}; u.post("refresh"); u.until(lambda s: s["error"]); g = u.get("stations"); check("an empty list does not replace the good one", g["priced"] and len(g["items"]) > 3, len(g["items"]))
    u.end()


@test
def perth():
    f, u = start({WA: wa(WA95, WA98)}, "perth, australia")
    g = u.stations()
    check("cheapest and nearest are different stations and marked", marked(g, "cheapest")["name"] == "Cheap Far" and marked(g, "nearest")["name"] == "Near Dear", g["items"])
    check("prices are thousandths, of the right grade", marked(g, "cheapest")["price"] == 1795 and marked(g, "nearest")["price"] == 1999 and marked(g, "nearest")["grade"] == 95, g["items"])
    check("cheaper but outside the radius does not count", all(i["name"] != "Too Far" for i in g["items"]), g["items"])
    check("sorted by price", [i["price"] for i in g["items"]] == [1795, 1899, 1999], g["items"])
    check("only one of each mark", sum(i["cheapest"] for i in g["items"]) == 1 == sum(i["nearest"] for i in g["items"]))
    check("markup in addresses is read", "&" in g["items"][0]["addr"] and "&amp;" not in g["items"][0]["addr"], g["items"][0])
    u.post("set", key="sort", value="near"); g = u.stations(); check("sorted by distance", [i["m"] for i in g["items"]] == sorted(i["m"] for i in g["items"]) and g["items"][0]["nearest"], g["items"])
    u.post("set", key="grade", value="98"); g = u.stations(); check("98 only: another cheapest, and none without 98", marked(g, "cheapest")["name"] == "Only 98" and len(g["items"]) == 2 and all(i["grade"] == 98 for i in g["items"]), g["items"])
    check("a wrong setting is refused", not u.post("set", key="grade", value="91")["ok"])
    n = len(f.asked); [(u.get("state"), time.sleep(0.1)) for _ in range(10)]; check("it is not asked again and again", len(f.asked) == n)
    u.kill(); f.status[WA] = 500; u.start(); g = u.stations(); check("the list outlives a restart", marked(g, "cheapest")["name"] == "Only 98", g)
    u.end()


@test
def worth():
    rows = [("Near", -31.9525, 115.8605, 200.0), ("Middle", -31.9700, 115.8605, 185.0), ("Far", -32.0320, 115.8605, 183.0)]
    f, u = start({WA: wa(rows, [])}, None, link=True); u.until(lambda s: u.linked()["gps_want"]); u.gps(-31.9525, 115.8605)
    def cost(i, fill, use): return i["price"] * (fill + i["m"] / 1000 * 1.3 * 2 * use / 100)
    for fill, use in ((40, 8), (10, 8), (70, 4), (10, 20)):
        u.post("set", key="fill", value=fill); u.post("set", key="use", value=use); g = u.stations(); by = {i["name"]: i for i in g["items"]}
        lowest = min(g["items"], key=lambda i: cost(i, fill, use))["name"]
        check("%d L at %d L/100 km: the best value is %s" % (fill, use, lowest), marked(g, "best")["name"] == lowest and all(abs(i["saves"] - (cost(by["Near"], fill, use) - cost(i, fill, use))) <= 3 for i in g["items"]), g["items"])
    u.post("set", key="fill", value=40); u.post("set", key="use", value="auto"); stamp = u.get("state")["stamp"]
    for says, use in ((0, 8), (125, 12.5)):
        u.uses(says); u.until(lambda s: s["car_use"] == says); g = u.stations(); far = marked(g, "cheapest")
        check("from the trip computer: %g" % use, abs(far["saves"] - (cost(marked(g, "nearest"), 40, use) - cost(far, 40, use))) <= 3, far)
    check("and the screen is told", u.get("state")["stamp"] != stamp)
    u.post("set", key="fill", value=40); u.post("set", key="use", value=8); g = u.stations(); check("the cheapest need not be the best value", marked(g, "cheapest")["name"] == "Far" and marked(g, "best")["name"] == "Middle" and marked(g, "base")["name"] == "Near", g["items"])
    check("going to the nearest saves nothing", marked(g, "nearest")["saves"] == 0); check("nonsense is refused", not u.post("set", key="use", value="0")["ok"]); u.end()


@test
def navigate():
    f, u = start({WA: wa([("Near", -31.9525, 115.8605, 200.0), ("Far", -32.0320, 115.8605, 183.0)], [])}, None, link=True); u.until(lambda s: u.linked()["gps_want"]); u.gps(-31.9525, 115.8605)
    i = marked(u.stations(), "cheapest"); check("nothing is sent by itself", u.linked()["nav_seq"] == 0 and u.get("state")["nav"] == "")
    check("only a station of the list", not u.post("go", lat=1000000, lon=1000000)["ok"] and not u.post("go")["ok"] and u.linked()["nav_seq"] == 0)
    check("a station is accepted", u.post("go", lat=i["lat"], lon=i["lon"])["ok"]); l = u.linked()
    check("thousandths of an arcsecond, for the view", (l["nav_lat"], l["nav_lon"]) == (round(-32.0320 * 3600000), round(115.8605 * 3600000)) and l["nav_seq"] and l["nav_seq"] % 2 == 0, l)
    a = u.get("state")["nav"]; u.took(1); b = u.get("state")["nav"]; u.post("go", lat=i["lat"], lon=i["lon"]); u.took(0); c = u.get("state")["nav"]; check("what came of it", (a, b, c) == ("waiting", "sent", "refused"), (a, b, c))
    check("not in the log", "32.03" not in u.log() and "115.8" not in u.log()); u.end()


@test
def paris():
    near = [(i, 48.85 + i * 1e-4, 2.35, 2.2, 2.3, 3600, 3600) for i in range(1, 121)]
    rows = near + [(500, 48.90, 2.38, 1.7, None, 7200, 0), (501, 48.87, 2.35, 1.2, None, 30 * 86400, 0), (502, 48.86, 2.36, None, 1.9, 0, 86400 * 2)]
    f, u = start({FR: france(rows)}, "paris, france")
    g = u.stations()
    c = marked(g, "cheapest"); check("the cheapest is found though 100 others are nearer", c["name"] == "500 Rue X" and c["price"] == 1700, c)
    check("a price of a month ago is not the cheapest", not any(i["cheapest"] for i in g["items"] if i["price"] == 1200))
    check("the age of a price is that of its grade", all(abs(time.time() - i["when"] - 172800) < 100 for i in g["items"] if i["grade"] == 98 and i["price"] == 1900), g["items"][:3])
    check("euro", g["currency"] == "EUR" and g["priced"]); u.end()


@test
def berlin():
    f, u = start({DE: germany([("Shut", 52.525, 13.411, 1.50, 1.4, False), ("Aral", 52.53, 13.42, 1.72, 1.1, True), ("Jet", 52.54, 13.43, 1.69, 1.2, True), ("NoE5", 52.524, 13.41, False, 1.0, True)]), OSM: osm([(9, 52.52, 13.41, {"amenity": "fuel", "name": "Map"})])}, "berlin")
    g = u.stations(); check("without a key: the map, and it says whose key is lacking", g["lacking"] == "Tankerkoenig" and g["key"] == "de" and not g["priced"] and DE not in f.hosts(), g)
    d = os.path.join(u.root, "UH0"); os.mkdir(d); open(os.path.join(d, "fuel-keys.txt"), "w").write("# mine\r\nDE = 00000000-0000-0000-0000-000000000002\r\n")
    g = u.stations(lambda g: g["priced"], 15); check("a key from a stick is taken and used", marked(g, "cheapest")["name"] == "Jet" and marked(g, "nearest")["name"] == "Aral", g["items"])
    check("closed ones get no mark, E10 is never premium", all(i["name"] != "NoE5" for i in g["items"]) and any(i["name"] == "Shut" and i["open"] == 2 for i in g["items"]), g["items"])
    u.post("set", key="grade", value="98"); g = u.stations(); check("98 where it is not told: 95, and said so", g["no98"] and g["items"][0]["grade"] == 95, g)
    check("the key is not in the log", "0000-0000" not in u.log(), u.log()); u.end()


@test
def queensland():
    sites = [(11, "BP City", -27.470, 153.03), (12, "Shell West", -27.48, 153.00), (13, "Out", -27.46, 153.02)]
    f, u = start({QLD: qld(sites, [(11, 2, 1500), (11, 5, 1999), (11, 8, 2099), (12, 8, 1899), (13, 5, 9999), (12, 12, 1400)]), OSM: osm(BRISBANE)}, "brisbane")
    u.stations(); d = os.path.join(u.root, "UH0"); os.mkdir(d); open(os.path.join(d, "fuel-keys.txt"), "w").write("qld=abcdef01-2345\n")
    g = u.stations(lambda g: g["priced"], 15); check("regular and E10 are never taken, sold out is none", [(i["name"], i["price"], i["grade"]) for i in g["items"]] == [("Shell West", 1899, 98), ("BP City", 1999, 95)], g["items"])
    h = [x[2].get("Authorization") for x in f.asked if QLD in x[0]]; check("the token goes in the header", h and set(h) == {"FPDAPI SubscriberToken=abcdef01-2345"}, h)
    check("and only to that server", all("Authorization" not in x[2] for x in f.asked if QLD not in x[0]))
    f.status[QLD] = 401; u.post("refresh"); s = u.until(lambda s: s["error"]); check("a refused key is told, and the old prices stay", "key" in s["error"] and u.get("stations")["priced"], s); u.end()


@test
def keys():
    sites = [(11, "BP City", -27.470, 153.03)]; K = "0a1b2c3d-1111-2222-3333-444455556666"
    f, u = start({QLD: qld(sites, [(11, 5, 1999)]), OSM: osm(BRISBANE)}, "brisbane"); u.stations()
    s = u.get("state"); check("whose key is needed here, and that there is none", s["key_here"] == "qld" and [k["have"] for k in s["keys"]] == [False] * 3, s["keys"])
    check("nonsense is refused", not any(u.post("key", name=n, value=v)["ok"] for n, v in (("xx", K), ("qld", "short"), ("qld", "abc def 12345"), ("qld", "a&b=c12345"))))
    f.status[QLD] = 401; u.post("key", name="qld", value=K); s = u.until(lambda s: s["key_try"]["result"] == "refused"); check("a wrong key: said so", s["key_try"] == {"key": "qld", "result": "refused"}, s["key_try"])
    del f.status[QLD]; u.post("key", name="qld", value=K + "7"); s = u.until(lambda s: s["key_try"]["result"] == "ok"); g = u.stations(lambda g: g["priced"]); check("a right one typed: prices at once", s["key_try"]["result"] == "ok" and g["priced"], (s, g))
    u.post("key", name="sa", value=K); check("one for elsewhere is kept for then", u.get("state")["key_try"] == {"key": "sa", "result": "saved"})
    u.post("key", name="qld", value=""); g = u.stations(lambda g: g["lacking"] and not g["priced"]); check("and it can be taken away", g["lacking"] and not u.get("state")["keys"][0]["have"], g["lacking"])
    d = os.path.join(u.root, "UH0"); os.mkdir(d); open(os.path.join(d, "readme.txt"), "w").write("ffffffff-1111-2222-3333-444455556666")
    open(os.path.join(d, "My Fuel KEY.txt.txt"), "wb").write(("Dear customer,\r\nYour token: %s.\r\nSee https://x.example/a?b=1\r\n" % K).encode("utf-16"))
    g = u.stations(lambda g: g["priced"], 15); h = [x[2].get("Authorization") for x in f.asked if QLD in x[0]]; check("a whole email on a stick will do, also from Notepad", g["priced"] and h[-1].endswith("=" + K), h[-1:])
    check("no key is in the log", "0a1b2c3d" not in u.log() and "ffffffff" not in u.log(), u.log()); u.end()


@test
def update():
    import shutil, subprocess, harness
    f, u = start({WA: wa(WA95, WA98)}, "perth"); u.stations(); old = harness.SVC; new = os.path.join(u.root, "newer.exe")
    b = open(old, "rb").read(); v = u.get("state")["version"].encode(); w = v[:-1] + b"X"; open(new, "wb").write(b.replace(v, w)); shutil.copymode(old, new)
    a = [new, "--root", u.root, "--port", str(u.port), "--server", f.url]; first = u.proc
    same = subprocess.Popen([old] + a[1:]); check("a second one of the same version leaves the first alone", same.wait(10) == 1 and first.poll() is None)
    u.proc = subprocess.Popen(a)
    for _ in range(100):
        time.sleep(0.1)
        try:
            if u.get("state")["version"].encode() == w: break
        except OSError: pass
    check("another version takes over from the one that runs", u.get("state")["version"].encode() == w and first.wait(5) is not None and u.stations()["priced"], u.log()[-300:]); u.end()


@test
def vienna():
    f, u = start({AT: austria([("Nah", 48.209, 16.373, None, True), ("Billig", 48.22, 16.38, 1.623, True), ("Zu", 48.2085, 16.3725, 1.5, False)])}, "vienna, austria")
    g = u.stations(); check("nearest without a price, cheapest with one", marked(g, "nearest")["name"] == "Nah" and marked(g, "nearest")["price"] == 0 and marked(g, "cheapest")["name"] == "Billig" and marked(g, "base")["name"] == "Billig" and "saves" not in marked(g, "nearest"), g["items"]); u.end()


@test
def world():
    f, u = start({OSM: osm(BRISBANE)}, "brisbane")
    g = u.stations(); names = [i["name"] for i in g["items"]]
    check("no prices: nothing is called the cheapest", not g["priced"] and not any(i["cheapest"] for i in g["items"]), g)
    check("private ones and those without premium are left out", names == ["Mystery Fuel", "Good Fuel"], names)
    check("the nearest, and the nearest with premium", marked(g, "nearest")["name"] == "Mystery Fuel" and marked(g, "sure")["name"] == "Good Fuel" and not marked(g, "nearest")["premium"], g["items"])
    f.answer[OSM] = osm([(1, 41.88, -87.63, {"amenity": "fuel", "name": "US", "fuel:octane_91": "yes"})]); u.place("chicago"); g = u.stations(lambda g: g["loaded"] and g["aki"])
    check("in North America 91 is premium", marked(g, "sure")["name"] == "US", g)
    f.answer[OSM] = osm([(5, 41.881, -87.63, {"amenity": "charging_station", "operator": "Volt", "socket:type2_combo": "2", "socket:type2_combo:output": "130 kW"})]); u.post("set", key="mode", value="charge")
    g = u.stations(lambda g: g["loaded"] and g["items"] and g["items"][0]["name"] == "Volt"); check("chargers with their plugs", marked(g, "nearest")["info"] == "CCS 130 kW" and "charging_station" in f.asked[-1][1]["data"], g["items"]); u.end()


@test
def diesel():
    f, u = start({WA: wa(WA95, WA98, WADIESEL, WABRAND), OSM: osm(BRISBANE)}, "perth, australia"); u.stations()
    def rows(g): return [(i["name"], i["price"], i["grade"]) for i in g["items"]]
    ready = lambda g: g["loaded"] and g["diesel"]
    check("petrol does not ask for diesel", all(x[1].get("Product") in ("2", "6") for x in f.asked), f.asked)
    u.post("set", key="grade", value="diesel"); g = u.stations(ready); check("diesel and premium diesel, the lower of the two, and no petrol", rows(g) == [("Cheap Far", 1985, 1), ("Only Brand", 2099, 2), ("Near Dear", 2199, 1)], g["items"])
    check("cheapest and nearest diesel", marked(g, "cheapest")["name"] == "Cheap Far" and marked(g, "nearest")["name"] == "Near Dear" and not g["no98"], g["items"])
    u.kill(); f.status[WA] = 500; u.start(); g = u.stations(ready); check("the diesel list outlives a restart as diesel", rows(g)[0] == ("Cheap Far", 1985, 1), g)
    u.post("set", key="grade", value="95"); g = u.stations(lambda g: g["loaded"] and not g["diesel"]); check("back to petrol while the source is down: never a diesel price, the map instead", not g["priced"] and all(not i["price"] for i in g["items"]), g)
    f.status[WA] = 200; u.post("refresh"); g = u.stations(lambda g: g["priced"]); check("then petrol prices again", marked(g, "cheapest")["price"] == 1795, g["items"])
    f.answer[FR] = france_diesel([(1, 48.851, 2.35, 1.95, 60), (2, 48.86, 2.36, 1.80, 60)]); u.post("set", key="grade", value="diesel"); u.place("paris, france")
    g = u.stations(lambda g: g["priced"] and g["currency"] == "EUR"); check("France", rows(g) == [("2 Rue X", 1800, 1), ("1 Rue X", 1950, 1)] and marked(g, "nearest")["name"] == "1 Rue X", g["items"])
    f.answer[AT] = austria([("Nah", 48.209, 16.373, 1.9, True), ("Billig", 48.22, 16.38, 1.8, True)], "DIE"); u.place("vienna, austria")
    g = u.stations(lambda g: g["priced"] and g["items"] and g["items"][0]["name"] == "Billig"); check("Austria", rows(g) == [("Billig", 1800, 1), ("Nah", 1900, 1)], g["items"])
    u.place("brisbane"); g = u.stations(lambda g: g["loaded"] and not g["priced"] and g["lacking"]); check("on the map: the nearest that says it sells diesel", marked(g, "sure")["name"] == "Good Fuel" and not marked(g, "sure")["info"], g["items"])
    f.answer[QLD] = qld([(11, "BP City", -27.470, 153.03), (12, "Shell West", -27.48, 153.00), (13, "Out", -27.46, 153.02)], [(11, 5, 1500), (11, 3, 2099), (11, 14, 2199), (12, 14, 1999), (13, 3, 9999)])
    u.post("key", name="qld", value="abcdef01-2345"); g = u.stations(lambda g: g["priced"]); check("Queensland", rows(g) == [("Shell West", 1999, 2), ("BP City", 2099, 1)], g["items"])
    f.answer[DE] = germany([("Aral", 52.53, 13.42, 1.72, 1.1, True)], 1.61); u.post("key", name="de", value="abcdef01-2345"); u.place("berlin"); g = u.stations(lambda g: g["priced"] and g["currency"] == "EUR"); check("Germany", rows(g) == [("Aral", 1610, 1)], g["items"])
    f.answer[OSM] = osm([(1, 41.88, -87.63, {"amenity": "fuel", "name": "None", "fuel:diesel": "no"}), (2, 41.882, -87.63, {"amenity": "fuel", "name": "Trucks", "fuel:HGV_diesel": "yes"}), (3, 41.89, -87.63, {"amenity": "fuel", "name": "Cars", "fuel:diesel": "yes"})])
    u.place("chicago"); g = u.stations(lambda g: g["loaded"] and g["aki"]); check("one without diesel is left out, one for lorries is not confirmed", [(i["name"], i["premium"]) for i in g["items"]] == [("Trucks", False), ("Cars", True)], g["items"]); u.end()


@test
def trouble():
    f, u = start({WA: wa(WA95, WA98), OSM: osm([(1, -31.95, 115.86, {"amenity": "fuel", "name": "Map"})])}, None); f.status[WA] = 503
    u.place("perth, australia"); g = u.stations(); s = u.get("state"); check("prices fail: the map instead, and the reason", not g["priced"] and marked(g, "nearest")["name"] == "Map" and "503" in s["error"], (g, s))
    f.status[WA] = 200; u.post("refresh"); g = u.stations(lambda g: g["priced"]); check("and prices once they are back", g["priced"] and u.get("state")["error"] == "", g)
    f.answer[WA] = "<rss><item>"; u.post("refresh"); s = u.until(lambda s: s["error"]); check("half an answer is not taken", "complete" in s["error"] and marked(u.get("stations"), "cheapest")["name"] == "Cheap Far", s); u.end()


@test
def driving():
    f, u = start({WA: wa(WA95, WA98)}, None, link=True)
    s = u.until(lambda s: u.linked()["gps_want"]); check("it waits for the car's position", s["car"] and not s["known"] and s["gps"] == "waiting" and not f.asked, s)
    u.gps(-31.9525, 115.8605); g = u.stations(); m = marked(g, "nearest")["m"]; check("distance in metres", 130 < m < 155, m)
    check("the place has a name", "Perth" in u.get("state")["name"], u.get("state"))
    n = len(f.asked); u.gps(-31.9905, 115.8905); g = u.stations(lambda g: marked(g, "nearest")["name"] == "Cheap Far"); check("driving on changes the nearest", marked(g, "nearest")["name"] == "Cheap Far" and marked(g, "nearest")["m"] < 100, g["items"])
    u.until(lambda s: len(f.asked) > n); check("and after 5 km they are asked for anew", len(f.asked) > n)
    check("the position is not in the log", "31.9" not in u.log() and "115.8" not in u.log(), u.log())
    u.units(1, 1, 1); s = u.until(lambda s: s["miles"]); check("miles as in the car", s["miles"], s); u.end()


want = sys.argv[1:]
for name, f in TESTS.items():
    if not want or any(w in name for w in want): f()
finish()
