"""python -m unittest test_kainos  (interneto nereikia)"""
import datetime
import json
import os
import tempfile
import unittest

import kainos as k

DIENA = datetime.date(2026, 12, 30)


def nr(d):
    return (d - datetime.date(1899, 12, 30)).days


def adresas(gatve, numeris, vietove, pastas, y, x):
    return {"plot_or_building_number": numeris, "postal_code": "LT-" + pastas, "street": {"full_name": gatve} if gatve else None,
            "residential_area": {"name": vietove}, "geometry": {"data": "SRID=4326;POINT(%s %s)" % (x, y)}}


class Adresai(unittest.TestCase):
    def test_skaidymas(self):
        for tekstas, laukiama in {
            "Vilnius, Laisvės pr. 125A, 06118": (["Vilnius"], "Laisvės pr.", "125A", "06118"),
            "Kalnujų k. 1": (["Kalnujų k."], "", "1", ""),
            "Biruliškių k., 54469": (["Biruliškių k."], "", "", "54469"),
        }.items():
            self.assertEqual(k.split_address(tekstas), laukiama, tekstas)

    def test_tas_pats_namas(self):
        p = k.locate(("UAB X", "Vilniaus m. sav.", "Vilnius, Laisvės pr. 125A, 06118"), lambda f: [adresas("Laisvės pr.", "125A", "Vilnius", "06118", 54.71, 25.21)])
        self.assertEqual(p, (54.71, 25.21, 2))

    def test_dvi_vietos_yra_jokia_vieta(self):
        du = [adresas("Parko g.", "1", "Vilnius", "06118", 54.71, 25.21), adresas("Parko g.", "1", "Vilnius", "06118", 54.60, 25.40)]
        self.assertIsNone(k.locate(("UAB X", "Vilniaus m. sav.", "Vilnius, Parko g. 1, 06118"), lambda f: du))

    def test_kito_miesto_nepriima(self):
        self.assertIsNone(k.locate(("UAB X", "Kauno r. sav.", "Garliava, Parko g. 1, 53200"), lambda f: [adresas("Parko g.", "1", "Akademija", "53341", 54.9, 23.8)]))


class Nuoroda(unittest.TestCase):
    KELIAS = "uploads/2026-EDAC/dk-degalinese-2026/"

    def perziura(self, failas):
        return '<a href="https://view.officeapps.live.com/op/view.aspx?src=https%3A%2F%2Fwww.ena.lt%2F' + (self.KELIAS + failas).replace("/", "%2F") + '&amp;wdOrigin=BROWSELINK">'

    def test_metu_failas(self):
        metu = self.perziura("DK-2026.xlsx")
        self.assertTrue(k.newest_link(metu).endswith("/DK-2026.xlsx"))
        self.assertTrue(k.newest_link(self.perziura("DK-20261230.xlsx") + metu).endswith("/DK-2026.xlsx"))
        self.assertTrue(k.newest_link(self.perziura("DK-20270104.xlsx") + metu).endswith("/DK-20270104.xlsx"))

    def test_datos_uzrasymai(self):
        for failas in ("DK-20261230.xlsx", "DK-2026-12-30.xlsx", "DK_2026.12.30.xlsx", "DK-20261230-1.xlsx"):
            puslapis = '<a href="' + self.KELIAS + 'DK-20261229.xlsx">' + self.perziura(failas)
            self.assertEqual(k.newest_link(puslapis), "https://www.ena.lt/" + self.KELIAS + failas, failas)

    def test_be_nuorodos(self):
        with self.assertRaises(k.Problem): k.newest_link('<title>Kitas</title><a href="uploads/kita/ataskaita-20261230.xlsx">')


class Dabartines(unittest.TestCase):
    def atsakymas(self, n, diena="2026-12-01 08:00:00"):
        return {"data": [{"company": {"name": "UAB  Pigu"}, "municipality": "Vilniaus m. sav.", "address": "Vilnius, Parko g. %d, 06118" % i, "latitude": 54.7, "longitude": 25.2,
                          "prices": {"benzinas_95": {"price": 1.65, "submitted_at": diena}, "dyzelinas": {"price": None, "submitted_at": None}, "snd": None}} for i in range(n)]}

    def test_kaina_galioja_kol_nepakeista(self):
        fresh, last, where = k.live_prices(self.atsakymas(600), DIENA)
        s = ("UAB Pigu", "Vilniaus m. sav.", "Vilnius, Parko g. 1, 06118")
        self.assertEqual((len(fresh), fresh[s], k.iso(last), where[k.key(s)]), (600, {"b": (1.65, nr(DIENA))}, "2026-12-30", [54.7, 25.2, 2]))

    def test_netinkami_atsakymai(self):
        for a in (self.atsakymas(20), self.atsakymas(600, "2026-09-01 08:00:00"), {"data": [{}]}, {}, []):
            with self.assertRaises(k.Problem): k.live_prices(a, DIENA)

    def test_neveikiant_imamas_failas(self):
        senas = k.fetch, k.file_prices
        def fetch(url):
            if url == k.LIVE: return b"<html>"
            return b'<a href="uploads/x/DK-2026.xlsx">' if url == k.PAGE else b"failas"
        def failas(blob): raise k.Problem("gautas " + blob.decode())
        try:
            k.fetch, k.file_prices = fetch, failas
            with self.assertRaisesRegex(k.Problem, "gautas failas"): k.main([])
        finally:
            k.fetch, k.file_prices = senas


class Sarasas(unittest.TestCase):
    def eiles(self, *e):
        return [("UAB Pigu", "Vilniaus m. sav.", "Vilnius, Parko g. 1, 06118", kuras, kaina, nr(DIENA) - senumas) for kuras, kaina, senumas in e]

    def test_paima_naujausia_kaina(self):
        fresh, last = k.newest_prices(self.eiles(("95 benzinas", 1.70, 3), ("95 benzinas", 1.65, 1), ("dyzelinas", 1.99, 2)), DIENA)
        (kainos,) = fresh.values()
        self.assertEqual((kainos["b"][0], kainos["d"][0], k.iso(last)), (1.65, 1.99, "2026-12-29"))

    def test_atmeta_sena_ir_busima(self):
        fresh, _ = k.newest_prices(self.eiles(("95 benzinas", 1.70, 1), ("dyzelinas", 1.10, 40), ("dyzelinas", 1.00, -30)), DIENA)
        self.assertEqual([sorted(v) for v in fresh.values()], [["b"]])

    def test_failas(self):
        s = ("UAB Pigu", "Vilniaus m. sav.", "Vilnius, Parko g. 1, 06118")
        be = ("UAB Kita", "Vilniaus m. sav.", "Vilnius, Parko g. 9, 06118")
        text, rows, missing = k.build({s: {"b": (1.65, nr(DIENA))}, be: {"b": (1.6, nr(DIENA))}}, nr(DIENA), {k.key(s): [54.7, 25.2, 2], k.key(be): [None, None, "2026-12-30"]})
        o = json.loads(text)
        self.assertEqual((o["format"], o["date"], len(o["s"]), missing), (1, "2026-12-30", 1, [k.key(be)]))
        self.assertEqual({x: o["s"][0][x] for x in "yxnab"}, {"y": 54.7, "x": 25.2, "n": "Pigu", "a": "Parko g. 1, Vilnius", "b": 1.65})
        self.assertEqual(o["s"][0]["i"], k.number_of(s))

    def test_per_mazas_sarasas_neperraso(self):
        sena, k.HERE = k.HERE, tempfile.mkdtemp()
        tikri = k.read_rows, k.places
        try:
            k.save("lt.json", '{"date": "2026-12-29"}')
            k.read_rows = lambda b: self.eiles(("95 benzinas", 1.7, (DIENA - datetime.date.today()).days))
            k.places = lambda s: {k.key(x): [54.7, 25.2, 2] for x in s}
            with open(os.path.join(k.HERE, "x.xlsx"), "wb") as f: f.write(b"x")
            with self.assertRaises(k.Problem): k.main([os.path.join(k.HERE, "x.xlsx")])
            self.assertEqual(k.load("lt.json", {}), {"date": "2026-12-29"})
        finally:
            k.HERE, (k.read_rows, k.places) = sena, tikri


if __name__ == "__main__":
    unittest.main()
