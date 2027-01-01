# Whose work this is

`LICENSE.md` covers this project's own code. These parts keep their own licences.

| Part | By | Licence |
|---|---|---|
| Stations and prices (fetched while running, not in the package) | Prix des carburants (France), E-Control, Tankerkönig, FuelWatch WA, Fuel Prices QLD, SA Fuel Pricing; [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors | each under its own terms; OpenStreetMap: ODbL |
| the whole app this one is made from | [Fuel for the Sensus](https://github.com/nis057489/SensusFuel) by nis057489; changed here: Lithuanian prices and texts, own ID, names and icon | PolyForm Noncommercial 1.0.0, `LICENSE.md` |
| Lithuanian prices (fetched while running) | [Lietuvos energetikos agentūra](https://www.ena.lt/degalu-kainos-degalinese/) and the companies that run the stations, from the data of [its map](https://degalukainos.ena.lt/); places in the spare list: Adresų registras, Registrų centras, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and about forty from [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL | as named |
| most of the project | [Weather for Sensus](https://github.com/aaayd/SensusWeather) by aaayd | PolyForm Noncommercial 1.0.0, as this project |
| `content/places.tsv` | [GeoNames](https://www.geonames.org/), a selection put into another form by `tools/make-places.py` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `qml/icons/` | Google's [Material Icons](https://github.com/google/material-design-icons) | Apache 2.0, `licenses/material-icons.txt` |
| `qml/logos/` | drawn by `tools/make-logos.py` after the colours and shapes of the real signs, only to tell the stations apart; no file of a company is in here | the names and signs are trademarks of their owners, who have nothing to do with this app |
| `third_party/bearssl/` | [BearSSL](https://www.bearssl.org/) by Thomas Pornin | MIT, `licenses/bearssl.txt` |
| `content/cacert.pem` | Mozilla's list of certificate roots, as [certifi](https://github.com/certifi/python-certifi) has it | [MPL 2.0](https://www.mozilla.org/MPL/2.0/) |
| `ihu/openihu/` | [OpenIHU](https://github.com/x119/OpenIHU) (X119) | MIT, `licenses/openihu.txt` |
| start-up, HMI, network and toolchain code in `view/`, `core/` and `ihu/` | [Homebrew / SPAppstore](https://github.com/aaayd/SPAppstore); the HMI sequence follows sls13n's [sensus-sdk](https://github.com/sls13n/sensus-sdk) | PolyForm Noncommercial 1.0.0, as this project |
