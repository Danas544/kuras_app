#!/usr/bin/env python3
"""Ekranai Lietuvoje, su tikru kainos/lt.json, jei jis yra; paveikslėliai build/look.  python tests/test_lietuva_ekranas.py"""
import json
import os

from fakes import *
from harness import HERE, Sources, Unit, check, finish
from screenkit import Screen

out = os.path.join(HERE, "build", "look"); os.makedirs(out, exist_ok=True)
real = os.path.join(os.path.dirname(HERE), "kainos", "lt.json")
data = json.load(open(real, encoding="utf-8")) if os.path.exists(real) else lithuania(VILNIUS)
f = Sources(); f.answer = {LT: data, OSM: osm([(1, 54.690, 25.281, {"amenity": "charging_station", "name": "Ignitis ON", "socket:type2": "2"})])}
u = Unit(f, link=True); s = Screen(u, True, out)
def look(name): s.wait(0.3); s.picture(name); check(name + ": niekas neišlenda už ekrano", not s.narrow(), s.narrow())
s.until(lambda: s.find("allow")); look("lt-pradzia"); s.tap("allow"); u.gps(54.6872, 25.2797)
check("abi kortelės", s.until(lambda: s.find("cheapest")), s.texts()); look("lt-puse"); s.place(False); look("lt-visas")
check("98 nesiūlomas, nes Lietuvoje jo kainų nėra", not s.find("bar:Tik 98") and s.find("bar:95 benzinas"))
check("prie kainos parašyta jos diena", s.says(" kaina"), s.texts())
s.tap("bar:Dyzelinas"); check("dyzelinas", s.until(lambda: s.says("Dyzelinas, "))); look("lt-dyzelinas")
s.tap("bar:Įkrovimas"); check("įkrovimo vietos", s.until(lambda: s.says("Ignitis ON")), s.texts()); look("lt-ikrovimas"); s.tap("bar:95 benzinas"); s.wait(0.5)
s.tap("settings"); s.wait(0.4); look("lt-nustatymai")
check("QML be įspėjimų", not s.warnings, s.warnings[:6])
u.end()
finish()
