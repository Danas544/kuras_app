#!/usr/bin/env python3
"""Lietuvos degalų kainos automobiliui.

Paima dabar galiojančias kainas iš Lietuvos energetikos agentūros (LEA) ir įrašo mažą sąrašą lt.json. Automobilis kainas ima
tiesiai iš agentūros, o šį sąrašą – tik kai ji neatsako. Jei agentūros sąsaja neveikia, imamas jos kainų failas (xlsx).

    python kainos.py                    dabartinės kainos
    python kainos.py DK-20261229.xlsx   jau atsisiųstas failas

Vietos imamos iš Adresų registro (Registrų centras, CC BY 4.0) vieną kartą ir saugomos vietos.json. Reikia tik Python 3.10+.
"""
import collections
import datetime
import html
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = "https://api-degalukainos.ena.lt/api/v1/public/prices/latest"
PAGE = "https://www.ena.lt/dk-pr-pr-duomenys/"
REGISTER = "https://boundaries.biip.lt/v1/addresses/search?srid=4326&size=50"
AGENT = {"User-Agent": "kuras-app/1.0"}
FUELS = {"95 benzinas": "b", "dyzelinas": "d", "snd": "l"}
KEEP_DAYS = 14                     # senesnių kainų programa vis tiek neskaičiuoja
MIN_STATIONS = 500                 # mažiau reiškia, kad failas pasikeitė ar nepilnas: senas sąrašas paliekamas
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


class Problem(Exception):
    pass


def fetch(url, data=None, headers=None, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, {**AGENT, **(headers or {})}), timeout=60) as r:
                return r.read()
        except OSError as e:
            if k == tries - 1:
                raise Problem("nepavyko atsisiųsti %s: %s" % (url.split("?")[0], e))
            time.sleep(2 * (k + 1))


# ---- LEA realaus laiko kainos -------------------------------------------------------------------------------------

LIVE_FUELS = {"benzinas_95": "b", "dyzelinas": "d", "snd": "l"}
FORGOTTEN_DAYS = 60                # degalinės praneša tik pasikeitusią kainą, todėl ir seniau nustatyta tebegalioja; bet ne amžinai


def live_prices(answer, today=None):
    """tas pats, ką grąžina newest_prices, ir degalinių vietos"""
    today = today or datetime.date.today()
    now, fresh, where = excel_day(today), {}, {}
    try:
        for r in answer["data"]:
            s = (clean(r["company"]["name"]), clean(r["municipality"]), clean(r["address"]))
            prices = {}
            for fuel, p in (r["prices"] or {}).items():
                if fuel not in LIVE_FUELS or not p or not p.get("price") or not 0.3 < float(p["price"]) < 5:
                    continue
                if now - excel_day(datetime.date.fromisoformat(p["submitted_at"][:10])) <= FORGOTTEN_DAYS:
                    prices[LIVE_FUELS[fuel]] = (float(p["price"]), now)
            y, x = float(r["latitude"] or 0), float(r["longitude"] or 0)
            if prices and s[0] and s[2] and 53.8 < y < 56.6 and 20.8 < x < 27:
                fresh[s] = prices
                where[key(s)] = [round(y, 5), round(x, 5), 2]
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise Problem("LEA sąsajos atsakymas kitoks nei anksčiau: %r" % e)
    if len(fresh) < MIN_STATIONS:
        raise Problem("LEA sąsajoje tik %d degalinės" % len(fresh))
    return fresh, now, where


def file_prices(blob):
    fresh, last = newest_prices(read_rows(blob))
    return fresh, last, places(list(fresh))


# ---- LEA failas ---------------------------------------------------------------------------------------------------

def newest_link(page):
    """naujausio DK-YYYYMMDD.xlsx adresas puslapyje; nuoroda gali būti įdėta į „Office“ peržiūros adresą"""
    found = {}
    for text in (page, urllib.parse.unquote(html.unescape(page))):
        for m in re.finditer(r"uploads/[^\"'<>&?]*?/(DK[^\"'<>&?/]*)\.xlsx", text, re.I):
            day = re.search(r"(20\d\d)\D?(\d\d)\D?(\d\d)", m.group(1))      # agentūra rašo ir DK-20261229, ir DK-2026-12-30
            year = re.fullmatch(r"DK\D?(20\d\d)", m.group(1), re.I)           # metams pasibaigus lieka vienas viso laikotarpio failas DK-2026
            day = "".join(day.groups()) if day else year.group(1) + "1231" if year else ""
            if day:
                found[day] = "https://www.ena.lt/" + urllib.parse.quote(urllib.parse.unquote(m.group(0)))
    if not found:
        title = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
        raise Problem("LEA puslapyje nerasta kainų failo nuorodos (gauta %d ženklų, pavadinimas: %s)" % (len(page), clean(title.group(1)) if title else page[:200]))
    return found[max(found)]


def clean(s):
    return re.sub(r"\s+", " ", (s or "").replace("\xa0", " ")).strip()


def read_rows(blob):
    """(įmonė, savivaldybė, adresas, degalai, kaina, diena) iš xlsx, po eilutę: lentelė išskleista užima virš 100 MB"""
    try:
        z = zipfile.ZipFile(io.BytesIO(blob))
        strings = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = z.open("xl/worksheets/sheet1.xml")
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
        raise Problem("kainų failas netvarkingas: %s" % e)
    columns = None
    want = {"Įmonė": 0, "Savivaldybė": 1, "Adresas": 2, "Degalų tipas": 3, "Kaina (EUR/l)": 4, "Pateikimo data": 5}
    with sheet:
        for _, row in ET.iterparse(sheet):
            if row.tag != NS + "row":
                continue
            cells = {}
            for c in row:
                v = c.find(NS + "v")
                if v is not None and v.text is not None:
                    cells[re.match("[A-Z]+", c.get("r")).group()] = strings[int(v.text)] if c.get("t") == "s" else v.text
            row.clear()
            if columns is None:
                if {clean(v) for v in cells.values()} >= set(want):
                    columns = {want[clean(v)]: k for k, v in cells.items() if clean(v) in want}
                continue
            try:
                price, day = float(cells[columns[4]]), int(float(cells[columns[5]]))
                yield (clean(cells[columns[0]]), clean(cells[columns[1]]), clean(cells[columns[2]]), clean(cells[columns[3]]).lower(), price, day)
            except (KeyError, ValueError):
                continue                         # „nepateikė“ ir pastabos
    if columns is None:
        raise Problem("kainų faile nerasti stulpelių pavadinimai: formatas pasikeitė")


def newest_prices(rows, today=None):
    """{(įmonė, savivaldybė, adresas): {"b": (kaina, diena), ...}}"""
    out = collections.defaultdict(dict)
    limit = excel_day(today or datetime.date.today()) + 1
    for firm, town, address, fuel, price, day in rows:
        k = FUELS.get(fuel)
        if not k or not 0.3 < price < 5 or not address or day > limit:
            continue
        old = out[firm, town, address].get(k)
        if old is None or day > old[1]:
            out[firm, town, address][k] = (price, day)
    if not out:
        raise Problem("kainų faile nerasta nė vienos kainos")
    last = max(d for s in out.values() for _, d in s.values())
    fresh = {}
    for station, prices in out.items():
        prices = {k: v for k, v in prices.items() if last - v[1] <= KEEP_DAYS}
        if prices:
            fresh[station] = prices
    return fresh, last


def excel_day(d):
    return (d - datetime.date(1899, 12, 30)).days


def iso(day):
    return (datetime.date(1899, 12, 30) + datetime.timedelta(day)).isoformat()


# ---- vietos -------------------------------------------------------------------------------------------------------

KINDS = r"(?:g|pr|pl|al|kel|kl|a|skg|tak|aklg|krant|gatvė|plentas|prospektas|kelias|alėja|aplinkkelis|aplink)"
PLACE = re.compile(r"\s*\b(k|m|mst|mstl|vs|km|kaimas|apyl)\b\.?\s*$", re.I)


def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def split_address(address):
    """(vietovės, gatvė, numeris, pašto kodas) iš įvairiai užrašytų adresų"""
    parts = [p.strip() for p in address.split(",") if p.strip()]
    post = ""
    if parts and (m := re.search(r"(?:^|\s)(?:LT-?)?(\d{5})$", parts[-1])):
        post = m.group(1)
        parts[-1] = parts[-1][:m.start()].strip()
        if not parts[-1]:
            parts.pop()
    towns, street, number = [], "", ""
    for p in parts:
        p = re.sub(r"(?<=\d)\s+(?=[A-Za-z]$)", "", p)
        m = re.match(r"^(.*?)\s*\b(\d+[A-Za-z]?(?:[/-]\d*[A-Za-z]?)?)$", p)
        body, n = (m.group(1).strip(), m.group(2).upper()) if m else (p, "")
        s = re.search(r"\b%s\.?$" % KINDS, body, re.I)
        if s and not PLACE.search(body):
            if body.count(" ") > 1 and not towns and (t := re.match(r"^(\w+)\s+(\w.*)$", body)) and len(parts) == 1:
                towns.append(t.group(1)); body = t.group(2)          # „Tytuvėnai Žemaitės g. 14“ be kablelio
            street, number = body, n or number
        else:
            if body:
                towns.append(body)
            if n:
                number = n
    return towns, street, number, post


def street_word(street):
    """ilgiausias gatvės pavadinimo žodis: inicialai ir gatvės rūšis kiekviename šaltinyje rašomi savaip"""
    words = [w for w in re.findall(r"[^\W\d_]+|\d+-\w+", street) if len(w) > 2 and not re.fullmatch(KINDS, w, re.I)]
    return max(words, key=len) if words else ""


def stem(name):
    name = PLACE.sub("", name)
    return plain(name)[:max(4, len(name) - 3)]


def ask(filters):
    body = json.dumps({"filters": filters}).encode()
    return json.loads(fetch(REGISTER, body, {"Content-Type": "application/json"}))["items"]


def point(item):
    x, y = re.search(r"POINT\(([\d.]+) ([\d.]+)\)", item["geometry"]["data"]).groups()
    return round(float(y), 5), round(float(x), 5)


def locate(station, search=ask):
    """(platuma, ilguma, tikslumas) arba None. Tikslumas: 2 - tas pats namas, 1 - artimiausias numeris toje pačioje gatvėje"""
    _, municipality, address = station
    towns, street, number, post = split_address(address)
    base = {"municipalities": {"name": {"exact": municipality}}}
    word = street_word(street)
    area = {}
    if word:
        area = {"streets": {"full_name": {"contains": word}}}
    elif towns:
        area = {"residential_areas": {"name": {"starts": PLACE.sub("", towns[-1])[:max(4, len(PLACE.sub("", towns[-1])) - 2)]}}}
    if not area:
        return None

    def score(it):
        s = 0
        if post and it["postal_code"].endswith(post):
            s += 2
        if any(plain(it["residential_area"]["name"]).startswith(stem(t)) for t in towns):
            s += 2
        if word and it["street"] and re.search(r"(\S+)$", street).group(1).strip(".")[:2].lower() == re.search(r"(\S+)$", it["street"]["full_name"]).group(1).strip(".")[:2].lower():
            s += 1
        return s

    def best(items):
        ranked = sorted(items, key=score, reverse=True)
        if not ranked or score(ranked[0]) < (2 if towns or post else 1):
            return None
        top = [point(i) for i in ranked if score(i) == score(ranked[0])]
        if max(p[0] for p in top) - min(p[0] for p in top) > 0.02 or max(p[1] for p in top) - min(p[1] for p in top) > 0.03:
            return None                          # du vienodai tinkami adresai skirtingose vietose
        return top[0]

    if number:
        found = best(search([{**base, **area, "addresses": {"plot_or_building_number": {"exact": number}}}]))
        if found:
            return (*found, 2)
    digits = re.match(r"\d+", number)
    if word and digits:
        same = search([{**base, **area, "addresses": {"plot_or_building_number": {"starts": digits.group()}}}])
        same = [i for i in same if re.match(r"\d+", i["plot_or_building_number"]).group() == digits.group()]
        found = best(same)
        if found:
            return (*found, 1)
    return None


def key(station):
    return " | ".join(station)


def load(name, default):
    try:
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(name, text):
    """pirma į šalia esantį failą, kad nutrūkęs įrašymas nepaliktų pusės sąrašo"""
    path = os.path.join(HERE, name)
    with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def places(stations, search=ask, budget=600):
    """papildo vietos.json tomis degalinėmis, kurių jame dar nėra; nerastos bandomos vėl po 30 dienų"""
    known = load("vietos.json", {})
    by_hand = load("vietos_ranka.json", {})
    today = datetime.date.today().isoformat()
    again = (datetime.date.today() - datetime.timedelta(30)).isoformat()
    todo = [s for s in stations if key(s) not in by_hand and (key(s) not in known or (known[key(s)][0] is None and known[key(s)][2] < again))]
    end = time.time() + budget

    def one(s):
        if time.time() > end:
            return
        try:
            p = locate(s, search)
        except (Problem, KeyError, ValueError, AttributeError) as e:
            print("  adresas neatsakytas:", key(s), "-", e)
            return
        known[key(s)] = list(p) if p else [None, None, today]

    if todo:
        print("ieškoma vietų: %d" % len(todo), flush=True)
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(one, todo))
        save("vietos.json", "{\n" + ",\n".join(json.dumps(k, ensure_ascii=False) + ": " + json.dumps(known[k]) for k in sorted(known)) + "\n}\n")
    return {**known, **{k: [*v, 2] for k, v in by_hand.items() if not k.startswith("_")}}


# ---- sąrašas automobiliui -----------------------------------------------------------------------------------------

def short_name(firm):
    s = re.sub(r"^(UAB|AB|IĮ|MB|VĮ|BĮ|KB|ŽŪB|TŪB|ŽŪK)\s+", "", firm)
    s = re.sub(r"\s+(LT|Lietuva|Baltics Retail)$", "", s)
    return s.strip(' „“"') or firm


def short_address(address):
    towns, street, number, _ = split_address(address)
    line = (street + " " + number).strip() if street else ""
    town = towns[-1] if towns else ""
    if not street and number:
        town = (town + " " + number).strip()
    return ", ".join(x for x in (line, town) if x)


def number_of(station):
    """pastovus numeris iš pavadinimo ir adreso (FNV-1a), kad programa atpažintų tą pačią degalinę ir kitą dieną"""
    h = 2166136261
    for b in key(station).encode():
        h = (h ^ b) * 16777619 & 0xFFFFFFFF
    return h & 0x7FFFFFFF | 1


def build(fresh, last, where):
    rows, missing = [], []
    for s in sorted(fresh):
        p = where.get(key(s))
        if not p or p[0] is None:
            missing.append(key(s))
            continue
        row = {"i": number_of(s), "y": p[0], "x": p[1], "n": short_name(s[0]), "a": short_address(s[2])}
        for k, (price, day) in sorted(fresh[s].items()):
            row[k] = round(price, 3)
            row["t" + k] = iso(day)
        rows.append(row)
    head = {"format": 1, "date": iso(last), "source": "LEA (ena.lt) ir degalinių įmonės; vietos: Adresų registras, Registrų centras (CC BY 4.0), ir OpenStreetMap (ODbL)"}
    text = json.dumps(head, ensure_ascii=False)[:-1] + ', "s": [\n' + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]}\n"
    json.loads(text)
    return text, rows, missing


def main(argv):
    if argv:
        with open(argv[0], "rb") as f:
            fresh, last, where = file_prices(f.read())
    else:
        try:
            fresh, last, where = live_prices(json.loads(fetch(LIVE)))
        except (Problem, ValueError) as e:
            print("realaus laiko kainų nėra (%s), imamas failas" % e)
            link = newest_link(fetch(PAGE).decode("utf-8", "replace"))
            print("failas:", link)
            fresh, last, where = file_prices(fetch(link))
    print("degalinių su kaina: %d, naujausia diena: %s" % (len(fresh), iso(last)))
    text, rows, missing = build(fresh, last, where)
    if len(rows) < MIN_STATIONS:
        raise Problem("sąraše tik %d degalinės: senas lt.json paliktas" % len(rows))
    old = load("lt.json", {}).get("date", "")
    if old > iso(last):
        raise Problem("turimas sąrašas (%s) naujesnis už šį (%s)" % (old, iso(last)))
    save("lt.json", text)
    save("nerastos.txt", "".join(m + "\n" for m in missing))
    print("įrašyta: %d, be vietos: %d, dydis: %d kB" % (len(rows), len(missing), len(text.encode()) // 1024))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        main(sys.argv[1:])
    except Problem as e:
        sys.exit("KLAIDA: %s" % e)
