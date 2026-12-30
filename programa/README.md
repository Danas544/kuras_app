# Kuras LT: Volvo Sensus programa

Tai pakeista **[Fuel for the Sensus](https://github.com/nis057489/SensusFuel)** (nis057489) 0.1.4 versija. Kas joje kieno, surašyta [THIRD-PARTY.md](THIRD-PARTY.md), licencija – [LICENSE.md](LICENSE.md) (PolyForm Noncommercial 1.0.0: tik nekomerciniam naudojimui).

Pakeista: pridėtos Lietuvos kainos (`core/sources.c`, `lithuania`), tekstai išversti į lietuvių kalbą, programa turi savo ID `0x000000C7`, pavadinimus ir ženklą, todėl gali būti įdiegta šalia „Fuel“. Naujas dizainas (`qml/`), tinklų ženklai, mėgstamos degalinės, nuolaidos ir vaizdas „Aplink“.

Mėgstamos degalinės ir nuolaidos saugomos `mine.json`, atskirai nuo nustatymų (`settings.json`). Nuolaida atimama pačioje paslaugoje (`core/fuel.c`), todėl į ją atsižvelgia ir „pigiausia“, ir „ar verta važiuoti“. Tinklų ženklus piešia `tools/make-logos.py`.

```sh
pip install ziglang PySide6-Essentials unicorn pefile pillow
python build.py all                      # programa kompiuteriui ir paketas automobiliui: build/pkg
python tools/preview.py                  # programos langas kompiuteryje, valdomas pele; tas pats: ..\Paleisti-kompiuteryje.cmd
                                         # H keičia dydį; pakeistas qml/ failas lange pasimato iškart, R perkrauna ranka
python tests/test_service.py             # testus galima leisti ir vienu metu
python tests/test_screens.py
python tests/test_lietuva_ekranas.py     # ekranai su tikru ../kainos/lt.json
python tests/emulate.py                  # tikra ARM programa emuliatoriuje; CPU=A15 – kaip IHU 3.2, VIETA=LT – Vilnius
python build.py repo ../../volvo-apps    # įdeda paketą į mūsų Homebrew saugyklą
```

Prieš kiekvieną naują versiją `app.conf` padidink `Version` ir `VersionName`, o `qml/App.qml` – `version_`. Kaip programa veikia viduje: [docs/technical.md](docs/technical.md).
