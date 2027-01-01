# Kuras LT

Pigiausias ir artimiausias kuras Lietuvoje „Volvo Sensus“ ekrane ir „Android Auto“.

| Kainos | Aplink | Įkrovimo vietos |
|---|---|---|
| <img src="nuotraukos/visas.png" alt="Pigiausia ir artimiausia degalinė Vilniuje" width="270"> | <img src="nuotraukos/aplink.png" alt="Kainos aplink automobilį" width="270"> | <img src="nuotraukos/ikrovimas.png" alt="Artimiausia įkrovimo vieta" width="270"> |

Nuotraukos iš kompiuterio. Kainos tikros, o įkrovimo vieta trečioje nuotraukoje bandomoji.

Mėgstamos degalinės lieka sąrašo viršuje. Savo nuolaidą kiekvienam tinklui įrašai pats, ir ji įskaičiuojama į visas kainas.

Pripylus: palietus degalinę, **Įpyliau čia** įrašo litrus, sumą ir ridą. Įrašą pasiima [Knygelė](https://github.com/Danas544/knygele_app), jei ji įdiegta.

| Aplankas | Kas tai | Paspaudus degalinę |
|---|---|---|
| [`programa/`](programa) | programa pačiam automobiliui (Volvo Sensus, IHU 3.2), diegiama per Homebrew | veda gamyklinė Volvo navigacija, arba QR kodas telefone atidaro Waze ar Google Maps |
| [`telefonas/`](telefonas) | telefono programa, rodoma per Android Auto | veda Waze arba Google Maps |
| [`kainos/`](kainos) | kelis kartus per dieną iš agentūros kainų padaro mažą sąrašą `lt.json`: telefonui ir atsargai automobiliui | |

**Automobilyje dar nebandyta.** Tai neoficiali programa, naudoji savo rizika. Rinkis degalinę stovėdamas.

## Duomenys

* Kainos: [Lietuvos energetikos agentūra](https://www.ena.lt/degalu-kainos-degalinese/) ir degalinių įmonės. Nuo 2027 m. degalinės praneša apie kainą vos ją pakeitusios. Automobilis jas ima tiesiai iš [agentūros žemėlapio](https://degalukainos.ena.lt/) duomenų, kas 10 minučių, kol programa atidaryta. Jei agentūra neatsako, rodomas `kainos/lt.json` sąrašas.
* Degalinių vietos: iš tų pačių agentūros duomenų; kai jie nepasiekiami – Adresų registras, Registrų centras, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), per [boundaries.biip.lt](https://boundaries.biip.lt/). 45 vietos (`kainos/vietos_ranka.json`) iš [OpenStreetMap](https://www.openstreetmap.org/copyright), © OpenStreetMap contributors, ODbL.
* Degalinės, kurių vietos rasti nepavyko, surašytos `kainos/nerastos.txt`. Jas galima įrašyti ranka į `kainos/vietos_ranka.json`.

Sąrašą atnaujina GitHub Actions ([kainos.yml](.github/workflows/kainos.yml)). Rankiniu būdu: `python kainos/kainos.py`.

Abi programos parsisiunčia visą Lietuvos sąrašą, todėl tavo vieta kainų serveriui nesiunčiama. Įkrovimo vietų ieškoma OpenStreetMap serveryje, jam siunčiama apylinkė maždaug 1 km tikslumu.

## Licencija

`programa/` yra pakeista [Fuel for the Sensus](https://github.com/nis057489/SensusFuel), PolyForm Noncommercial 1.0.0 ([LICENSE.md](programa/LICENSE.md), [THIRD-PARTY.md](programa/THIRD-PARTY.md)). Kitiems aplankams galioja ta pati licencija.
