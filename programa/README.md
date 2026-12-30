# Kuras LT: Volvo Sensus programa

Tai pakeista **[Fuel for the Sensus](https://github.com/nis057489/SensusFuel)** (nis057489) 0.1.4 versija. Kas joje kieno, surašyta [THIRD-PARTY.md](THIRD-PARTY.md), licencija – [LICENSE.md](LICENSE.md) (PolyForm Noncommercial 1.0.0: tik nekomerciniam naudojimui).

Pakeista: pridėtos Lietuvos kainos (`core/sources.c`, `lithuania`), tekstai išversti į lietuvių kalbą, programa turi savo ID `0x000000C7`, pavadinimus ir ženklą, todėl gali būti įdiegta šalia „Fuel“.

```sh
pip install ziglang PySide6-Essentials unicorn pefile pillow
python build.py all                      # programa kompiuteriui ir paketas automobiliui: build/pkg
python tests/test_service.py             # testus leisti po vieną: vienu metu veikia tik viena paslauga
python tests/test_screens.py
python tests/test_lietuva_ekranas.py     # ekranai su tikru ../kainos/lt.json
python tests/emulate.py                  # tikra ARM programa emuliatoriuje; CPU=A15 – kaip IHU 3.2
python build.py repo ../../volvo-apps    # įdeda paketą į mūsų Homebrew saugyklą
```

Prieš kiekvieną naują versiją `app.conf` padidink `Version` ir `VersionName`, o `qml/App.qml` – `version_`. Kaip programa veikia viduje: [docs/technical.md](docs/technical.md).
