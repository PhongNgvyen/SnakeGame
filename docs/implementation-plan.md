# Snake-pelin toteutussuunnitelma

Tavoite: tehtävänannon mukainen Pygame-harjoitustyö.

## Rakenne ja rajapinnat

- `settings.py`: ruudukko, värit, `Direction`, keskitetyt `Difficulty`-asetukset.
- `snake.py`: `Snake.request_direction()` ja `Snake.move(grow=False)`.
- `food.py`: `Food.spawn()` valitsee vapaan ruudun tai palauttaa `None`.
- `ai.py`: `bfs()` palauttaa lyhimmän reitin ja tutkittujen solmujen määrän;
  `SnakeAI.choose_direction()` käyttää BFS:ää ja turvallista varaliikettä.
- `highscore.py`: `HighScoreManager` validoi JSONin ja tallentaa atomisesti.
- `session.py`: grafiikasta riippumaton `GameSession`, törmäykset, esteet,
  pisteet, tauko ja voittotilanne.
- `ui.py`: Pygamen piirtofunktiot, typografia ja painikkeet.
- `game.py`: `Game` ohjaa näkymiä, tapahtumia, ajastusta ja tallennusta.
- `main.py`: käynnistyspiste. README raportoi todellisen toteutuksen.

## Vaiheet

- [x] Kirjoita logiikan, BFS:n ja tallennuksen käyttäytymistestit; varmista
  niiden epäonnistuminen ennen toteutusta.
- [x] Toteuta erilliset logiikkamoduulit ja varmista testien läpimeno.
- [x] Kirjoita istunnon integraatiotestit ja toteuta vaikeustasot, esteet,
  tauko, pisteet sekä täysi kenttä.
- [x] Kirjoita käyttöliittymän tapahtumatestit ja toteuta kaikki näkymät,
  reittipiirto, ajastus ja näppäimistö-/hiiriohjaus.
- [x] Tarkista käynnistys, koko testisarja ja näkyvä lopputulos.
- [x] Laadi suomenkielinen raportti, Mermaid-kaaviot ja videon runko.
- [x] Tarkista lähdekoodi ja korjaa olennaiset havainnot.

## Erityiset tarkistukset

1. Useat suunnanvaihdot yhden liikeaskeleen aikana eivät aiheuta peruutusta.
2. Vapautuvaan häntäruutuun saa liikkua vain, jos käärme ei kasva.
3. AI ei kirjoita ihmispelaajan ennätyksiä.
4. Viallinen JSON, väärät arvotyypit ja kirjoitusvirhe eivät kaada peliä.
5. Valikkoihin tai tauolle kulunut aika ei liikuta käärmettä jatkettaessa.

## Toteutuspäätökset

Projekti rakennettiin alun perin tyhjään Git-repositorioon.
Python 3.14:llä käytetään pygame-ce-jakelua, muilla tuetuilla
versioilla tavallista pygamea. Ulkoisia grafiikkaresursseja ei käytetä.

## Toteutuksen varmennus

- Logiikka, BFS ja tallennus: ensin puuttuvien moduulien vuoksi epäonnistuva
  testiajo, sitten 33 läpäistyä testiä.
- Kierroslogiikka: ensin puuttuvan moduulin vuoksi epäonnistuva ajo,
  sitten yhteensä 46 läpäistyä testiä.
- Pygame-tapahtumat ja näkymät: ensin puuttuvan moduulin vuoksi epäonnistuva ajo,
  sitten yhteensä 58 läpäistyä testiä.
- Lähdekoodin tarkistuksessa löytyi kaksi olennaista reunatapausta.
  Niille lisättiin 6 toistavaa testiä, jotka epäonnistuivat ennen korjauksia:
  tauolta/valikosta peritty aikaväli ja rinnakkaisten pelien ennätysten häviäminen.
- Korjausten jälkeen yhteensä 64 testiä läpäisee. Tiedostolukitus käyttää
  standardikirjastoa eikä lisää ulkoisia riippuvuuksia.
- Natiivi Windows-ikkuna käynnistyi ja piirsi 90 ruutua. Seitsemän näkymän
  ulkoasu tarkastettiin erikseen Pygamella tuotetuista esikatseluista.
- Lähdekoodi on projektikansiossa. Ei automaattista commitia,
  julkaisua tai pushia. Katso `verification.md`.
