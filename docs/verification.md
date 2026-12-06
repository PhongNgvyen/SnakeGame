# Varmennusmuistio

Päiväys: 6.12.2026. Varmennus koskee tähän projektikansioon tuotettua toteutusta.

## Ympäristö

- Windows, 64-bittinen CPython 3.14.2
- Projektin oma `.venv`
- pygame-ce 2.5.7, sama `pygame`-tuontinimi kuin tavallisessa Pygamessa
- Pytest 9.2.0
- Ei ulkoisia grafiikkaresursseja, maksullisia API-palveluita tai ajonaikaista verkkoyhteyttä

## Automaattiset tarkistukset

| Komento tai tarkistus | Tulos |
| --- | --- |
| `.\.venv\Scripts\python.exe -m pytest -q` | 64 läpäistyä, 0 epäonnistunutta |
| `.\.venv\Scripts\python.exe main.py --smoke-test` | Käynnistys, 10 piirrettyä valikkoruutua ja hallittu sulkeutuminen; paluukoodi 0 |
| `.\.venv\Scripts\python.exe -m compileall -q main.py src tests` | Ei käännösvirheitä; paluukoodi 0 |
| `.\.venv\Scripts\python.exe -m pip check` | Ei rikkinäisiä riippuvuuksia; paluukoodi 0 |

Testien todellinen kesto vaihtelee koneen ja rinnakkaistallennuksen lukitusodotuksen mukaan.
Testit käyttävät väliaikaisia tiedostoja, eivät käyttäjän `data/highscores.json`-tiedostoa.
Komentorivin käynnistystarkistus saa luoda tavallisen nollaennätystiedoston.

## Näkymät ja Windows-käynnistys

Kaikki seitsemän pyydettyä näkymää piirrettiin Pygamen pinnalle ja niiden
esikatselukuvat tarkastettiin: päävalikko, peli, vaikeustason valinta,
AI Mode, ohjeet, tauko ja Game Over. Voittotilan piirto tarkistetaan myös
automaattisessa näkymätestissä.

Lisäksi oikea Windowsin näyttöajuri käynnistettiin näkyvällä ikkunalla:

```text
Native display driver: windows
Native startup and 90 rendered frames completed.
```

Tämä tarkistaa natiivin ikkunan käynnistyksen ja ruutujen piirtämisen.
Näkyvä ikkuna suljettiin automaattisesti noin 1,5 sekunnin jälkeen.
Pidemmän pelaamisen ja ohjauksen tarkistukset perustuivat automaattisiin
tapahtuma- ja logiikkatesteihin.

## Koodikatselmointi ja korjaukset

Lähdekoodin ja testien tarkistuksessa löytyi kaksi olennaista virhettä:

1. Tapahtumia edeltävä pitkä ruutuaika saattoi siirtyä tauolta palaavaan tai
   uuteen kierrokseen. Neljä regressiotestiä toisti virheen. Nyt aloitus,
   uudelleenaloitus ja taukosiirtymät hylkäävät siirtymäruudun aikavälin.
2. Kaksi peliä saattoi tallentaa vanhentuneet ennätykset toistensa päälle.
   Kahden yhtä aikaa avatun tallennusolion ja kahden erillisen prosessin testit
   toistivat virheen. Nyt ennätykset yhdistetään maksimina saman
   käyttöjärjestelmälukituksen alla kuin atominen tiedoston korvaus.

Kaikki kuusi regressiotapausta epäonnistuivat ennen korjauksia. Korjausten
jälkeen koko 64 testin sarja läpäisi.

## Sisennysten ja koodityylin viimeistely

13 Python-tiedoston rivijaot ja jatkorivien sisennykset
yhtenäistettiin Ruffilla. Kaikki 16 Python-tiedostoa läpäisevät nyt
`ruff format --check`- ja `ruff check` -tarkistukset sekä `tabnanny`-tarkistuksen.
Ennen ja jälkeen verratut syntaksipuut vahvistivat, että pelilogiikka säilyi;
samasta moduulista tuotavien nimien järjestys normalisoitiin vertailussa.
Koko testisarja läpäisi uudelleen: 64 testiä. Myös käynnistystesti onnistui.
Ruff on valinnainen kehitystyökalu, eikä sitä lisätty pelin ajonaikaisiin
riippuvuuksiin. Projektin editoriasetuksissa on neljän välilyönnin sisennys.

## Rajaukset

- Muut Python-versiot ja Linux/macOS eivät ole olleet ajettavissa tässä
  varmennuksessa. Unix-lukituksen haara on mukana, mutta sitä ei ajettu Windowsissa.
- Tekoälyn voittoa tai pitkäaikaista selviytymistä ei taata. BFS löytää
  lyhimmän reitin hetkellisessä ruudukossa; varaliike on heuristiikka.
- Rivikattavuutta ei ole mitattu, eikä kaikkia mahdollisia peliasetelmia
  tai laite-/näyttöyhdistelmiä ole testattu.
- Mermaid-kaaviot ovat mukana lähdekoodina. Niiden visuaalinen renderöinti
  riippuu käytetystä Markdown-katselimesta eikä sitä ajettu erillisellä Mermaid-työkalulla.
- Teknisen esittelyn noin viiden minuutin runko on README-tiedostossa.
- GitHub-julkaisua, pushia tai automaattista commitia ei ole tehty.
