# Snake / Pathfinder – Python-harjoitustyö

**Oppilaitos:** Haaga-Helia ammattikorkeakoulu
**Toteutuksen tarkistuspäivä:** 6.12.2026

![Snake-pelin tekoälytila](docs/images/game.png)

## 1. Johdanto

Snake / Pathfinder on Pythonilla ja Pygamella toteutettu ruudukkopeli.
Pelaaja ohjaa käärmettä, kerää ruokaa ja välttää törmäyksiä. Erillisessä
tekoälytilassa peli havainnollistaa leveyshakua eli BFS-algoritmia.

Tämä README on tekninen raportti ja käyttöohje. Se kuvaa projektin rakenteen,
toiminnan ja testauksen. Haaga-Helian raportointiohjeet ohjaavat lähteiden käyttöä.
([Haaga-Helia s.a., raportointiohjeet](https://www.haaga-helia.fi/fi/opiskelu/raportointiohjeet).)

## 2. Projektin tavoitteet

Tavoitteena on toimiva, viimeistelty ja ymmärrettävä harjoitustyö, joka osoittaa
perusteita syvempää Python-osaamista:

- olio-ohjelmointi ja vastuiden jakaminen luokkiin;
- tapahtumasilmukka, pelitilat ja ruudukkokoordinaatit;
- BFS, jonot, joukot, sanakirjat ja reitin rekonstruointi;
- JSON-tiedostojen lukeminen, validointi ja virheenkäsittely;
- yksikkö- ja integraatiotestaus ilman näkyvää peli-ikkunaa.

Toteutus tähtää tehtävänannon tavoitearvosanaan 5. Arvosanan ratkaisee opettaja
myös opiskelijan oman osaamisen, esittelyn ja opintojakson arviointiperusteiden mukaan.

## 3. Käytetyt teknologiat

| Teknologia | Käyttötarkoitus |
| --- | --- |
| Python 3 | Pelilogiikka, oliot, tietorakenteet ja tiedostot |
| Pygame | Ikkuna, näppäimistö, hiiri, fontit ja piirto |
| Pytest | Käyttäytymistä tarkistavat automaattiset testit |
| JSON | Paikalliset ennätyspisteet |
| Git | Lähdekoodin versionhallinta |
| Markdown ja Mermaid | Raportti ja rakenne-/algoritmikaaviot |

Projektin kielitason vähimmäisvaatimus on Python 3.10. Tarkistettu ympäristö
on Windows, Python 3.14.2, pygame-ce 2.5.7 ja Pytest 9.2.0.
Python 3.10–3.13:lle `requirements.txt` valitsee `pygame==2.6.1`-paketin ja
Python 3.14:lle `pygame-ce==2.5.7`-paketin. Yhteisöversio käyttää samaa
`import pygame` -moduulinimeä. Näitä kahta jakelua ei asenneta yhtä aikaa.
Python 3.14:n yhteensopivuus on syy yhteisöversion käyttöön tässä ympäristössä.
([Pygame Community s.a.](https://pypi.org/project/pygame-ce/).)

Muut käytetyt moduulit, kuten `collections`, `random`, `json`, `pathlib`,
`tempfile`, `enum`, `dataclasses` ja tiedostolukituksen käyttöjärjestelmämoduulit,
kuuluvat Pythonin standardikirjastoon. Maksullisia API-palveluita, verkkoyhteyttä
pelin aikana tai ulkoisia kuvaresursseja ei tarvita.

## 4. Asennus- ja käynnistysohjeet

### Käynnistä tässä valmiiksi valmistellussa projektissa

Avaa projektikansion VS Code -terminaali ja suorita PowerShellissä:

```powershell
.\.venv\Scripts\python.exe main.py
```

Virtuaaliympäristö ja riippuvuudet on luotu tähän kansioon toteutuksen aikana.

### Asenna puhtaassa Windows-ympäristössä

Asenna Python 3.14 ja avaa projektikansio VS Codessa. Suorita:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Jos käytät Python 3.13:a, vaihda ensimmäiseen komentoon `py -3.13`.
Virtuaaliympäristön aktivointiskriptiä ei tarvita, joten PowerShellin
suorituskäytäntöä ei tarvitse muuttaa.

VS Codessa valitse **Python: Select Interpreter** ja
`.venv\Scripts\python.exe`. Mukana oleva `.vscode/launch.json` tarjoaa
**Snake: Run game** -käynnistyksen F5-näppäimellä. Tämä edellyttää VS Coden
Python- ja Python Debugger -laajennuksia.

### Testauskomennot

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py --smoke-test
.\.venv\Scripts\python.exe -m pip check
```

`--smoke-test` piirtää kymmenen valikkoruutua ilman näkyvää ikkunaa ja sulkee
ohjelman. Tavallinen käynnistys avaa 1100 × 800 pikselin ikkunan.

### Koodin muotoilu

Python-koodissa käytetään neljän välilyönnin sisennystä. VS Coden
projektiasetukset ja `.editorconfig` määrittelevät sisennyksen. Ruffin asetukset
ovat `pyproject.toml`-tiedostossa: tavoiterivipituus on 88 merkkiä ja
tuontilauseet järjestetään yhtenäisesti.

Ruff on valinnainen kehitystyökalu, jota peli ei tarvitse käynnistyäkseen.
Se on asennettu tämän projektin nykyiseen virtuaaliympäristöön. Uudessa
ympäristössä sen voi asentaa komennolla
`.\.venv\Scripts\python.exe -m pip install ruff`.

```powershell
.\.venv\Scripts\python.exe -m ruff format main.py src tests
.\.venv\Scripts\python.exe -m ruff check main.py src tests
```

Jos saat `No module named pygame` -virheen, tarkista käytössä oleva tulkki ja
asenna riippuvuudet kyseisen virtuaaliympäristön Pythonilla. Jos vanhassa
ympäristössä on molemmat Pygame-jakelut, luo projektille uusi virtuaaliympäristö.

### Paikallinen versionhallinta

Projektikansiossa oli jo Git-repositorio. Lähdekoodia ei ole julkaistu eikä
`git push` -komentoa ole suoritettu. Voit tarkistaa ja tallentaa muutokset itse:

```powershell
git status
git add .
git commit -m "Implement Snake game with BFS AI and tests"
```

`.gitignore` ohittaa virtuaaliympäristön, välimuistit, paikallisen `data/`-kansion
ja toteutuksen tilapäiset tarkistusmateriaalit. Dokumentaation kuvat ovat
pelistä tuotettuja esikatseluja, eikä peli lataa niitä.

## 5. Pelin ominaisuudet

### Pelaaminen ja näkymät

- **Main Menu:** Play, AI Mode, How to Play ja Quit.
- **Difficulty Selection:** ihmispelaajan vaikeustason valinta.
- **AI Mode:** tekoälyn esittely ja vaikeustason valinta.
- **Game:** 24 × 24 ruudun kenttä, pisteet, ennätys, vaikeustaso ja pelitila.
- **How to Play:** peliohjeet ja näppäimet.
- **Pause Menu:** jatkaminen, uudelleenaloitus ja päävalikko.
- **Game Over:** tulos, päättymissyy ja uusi peli. Täysi kenttä näyttää voiton.

Käärme kasvaa yhdellä ruudulla ja saa 10 pistettä syödessään ruokaa. Ruoka
arvotaan vapaiden ruutujen luettelosta, joten se ei synny käärmeen tai esteen
päälle. Jos vapaita ruutuja ei enää ole, peli päättyy voittoon.

Törmäys seinään, esteeseen tai omaan vartaloon päättää kierroksen. Samalla
askeleella vapautuvaan häntäruutuun saa liikkua, jos käärme ei kasva.
Vastakkaiseen suuntaan kääntyminen on estetty. Yhden liikeaskeleen aikana
hyväksytään enintään yksi suunnanmuutos, jotta nopeat näppäinpainalluksetkaan
eivät kierrä rajoitusta.

| Ohjaus | Toiminto |
| --- | --- |
| Nuolet / WASD | Liikkuminen pelaajatilassa |
| Space / Esc | Tauko ja jatkaminen pelissä |
| P | BFS-reitin näyttäminen/piilottaminen tekoälytilassa |
| R | Uusi kierros tauolla tai pelin päätyttyä |
| Hiiri | Valikoiden painikkeet |
| Tab tai valikoiden ylös/alas + Enter | Painikkeen valinta |
| Esc valikossa | Takaisin päävalikkoon |

Ikkunan menettäessä kohdistuksen kierros menee automaattisesti tauolle.
Tauolla tai valikossa kulunut aika ei liikuta käärmettä jatkettaessa.

### Vaikeustasot

| Vaikeustaso | Askelia sekunnissa | Esteitä |
| --- | ---: | ---: |
| Easy | 7 | 0 |
| Medium | 11 | 18 |
| Hard | 16 | 38 |

Asetukset ovat yhdessä `DIFFICULTIES`-sanakirjassa. Esteiden arvonta jättää
käärmeen aloituspaikan ja ensimmäiset neljä suoraa liikettä vapaiksi.
Jokaisesta ehdokkaasta tarkistetaan tulvatäytöllä, että esteet eivät jaa
vapaata kenttää erillisiksi alueiksi. Varsinainen käärme voi silti myöhemmin
sulkea oman reittinsä.

### Ulkoasu

Tumma tausta, neonvihreä käärme, korallinvärinen ruoka, hienovarainen ruudukko,
pyöristetyt paneelit ja painikkeiden hover-/kohdistuskorostukset piirretään
Pygamen omilla toiminnoilla. Vaaleampi pää ja silmät ilmaisevat kulkusuunnan.
Käyttöliittymä on englanniksi ja raportti suomeksi.

## 6. Ohjelman rakenne ja olio-ohjelmointi

```text
SnakeGame/
├── main.py
├── requirements.txt
├── pytest.ini
├── pyproject.toml
├── README.md
├── .gitignore
├── .editorconfig
├── .vscode/
│   ├── launch.json
│   └── settings.json
├── src/
│   ├── __init__.py
│   ├── settings.py
│   ├── snake.py
│   ├── food.py
│   ├── ai.py
│   ├── highscore.py
│   ├── session.py
│   ├── ui.py
│   └── game.py
├── tests/
│   ├── test_snake.py
│   ├── test_food.py
│   ├── test_ai.py
│   ├── test_highscore.py
│   ├── test_session.py
│   └── test_game.py
├── docs/
│   ├── implementation-plan.md
│   ├── verification.md
│   └── images/
└── data/                 # Luodaan ajon aikana, ei versionhallintaan
    ├── highscores.json
    └── highscores.json.lock
```

| Tiedosto | Vastuu ja keskeinen rajapinta |
| --- | --- |
| `main.py` | Käynnistyspiste ja `--smoke-test` |
| `src/settings.py` | `Direction`, `Difficulty`, värit, kenttä ja tiedostopolku |
| `src/snake.py` | `Snake`: vartalo, pää, suunnanvaihto ja liikkuminen |
| `src/food.py` | `Food`: turvallinen sijoitus ja täyden kentän tunnistus |
| `src/ai.py` | `bfs`, `SearchResult`, tulvatäyttö ja `SnakeAI` |
| `src/highscore.py` | `HighScoreManager`: JSON, validointi ja turvallinen tallennus |
| `src/session.py` | `GameSession`: yksi kierros, esteet, törmäykset, pisteet ja `Status` |
| `src/ui.py` | `UI`, `Button` ja `draw_board`: Pygamen piirto |
| `src/game.py` | `Game`: näkymät, tapahtumat, ajastus ja yhteistyö tallennuksen kanssa |
| `src/__init__.py` | Määrittelee lähdekoodin Python-paketiksi |
| `tests/test_*.py` | Pelilogiikan, tiedostojen ja käyttöliittymän käyttäytymistestit |
| `requirements.txt` | Käytetyt ulkoiset riippuvuudet ja Python-versioehdot |
| `pytest.ini` | Testikansio ja projektin tuontipolku |
| `pyproject.toml` | Ruffin muotoilu- ja koodityylitarkistukset |
| `.editorconfig` | Python-tiedostojen sisennys, rivinvaihdot ja välilyönnit |
| `.gitignore` | Paikallisten ja generoituvien tiedostojen rajaus Gitistä |
| `.vscode/launch.json` | VS Coden käynnistyskonfiguraatio |
| `.vscode/settings.json` | Neljän välilyönnin sisennys Pythonille VS Codessa |
| `docs/*.md` | Toteutussuunnitelma ja varmennus |

Keskeinen olio-ohjelmoinnin ratkaisu on **koostaminen**: `Game` omistaa
`GameSession`-olion, ja kierros omistaa käärmeen, ruoan ja tekoälyn. Näin
periytymistä ei tarvita vain luokkien määrän lisäämiseksi. `Difficulty` ja
`SearchResult` ovat `dataclass`-tietoluokkia. `Direction`, `View` ja `Status`
ovat luetteloita eli `Enum`-tyyppejä, jotka vähentävät kirjoitusvirheitä tiloissa.

`session.py` on lisäys tehtävänannon esimerkkirakenteeseen: se erottaa
pelikierroksen käyttöliittymästä. Logiikan tuonti ja testaus eivät käynnistä
Pygamea. Tyypitykset kuvaavat esimerkiksi `Point`-koordinaatin muodossa
`tuple[int, int]` ja puuttuvan ruoan muodossa `Point | None`.

```mermaid
classDiagram
    class Game {
        handle_event(event)
        update(seconds)
        draw()
        run()
    }
    class GameSession {
        score
        status
        step()
        toggle_pause()
        refresh_ai()
    }
    class Snake {
        body
        direction
        request_direction(direction)
        move(grow)
    }
    class Food {
        position
        spawn(width, height, occupied, rng)
    }
    class SnakeAI {
        path
        explored
        choose_direction(snake, food, obstacles, width, height)
    }
    class HighScoreManager {
        get(difficulty)
        update(difficulty, score, ai_mode)
    }
    class UI
    class Button
    Game *-- GameSession
    Game *-- HighScoreManager
    Game *-- UI
    Game o-- Button
    GameSession *-- Snake
    GameSession *-- Food
    GameSession *-- SnakeAI
```

### Tärkeimmät ymmärrettävät koodikohdat

1. **`Snake.request_direction`:** miksi vastasuunta ja toinen käännös saman
   askeleen aikana hylätään? `_turned` palautuu vasta liikkeessä.
2. **`GameSession.step`:** seuraava pääruutu lasketaan ennen vartalon muuttamista;
   kasvaminen ratkaisee, poistetaanko häntä törmäystarkistuksesta.
3. **`Food.spawn`:** vapaat ruudut kerätään ensin; tyhjä lista tarkoittaa voittoa,
   eikä satunnaisarvonta voi jäädä loputtomaan silmukkaan.
4. **`bfs`:** `deque`, `parents`-sanakirja ja reitin kääntäminen muodostavat
   algoritmin ytimen.
5. **`SnakeAI.choose_direction`:** lyhin reitti ja tulvatäyttöön perustuva
   varaliike ratkaisevat eri tilanteita.
6. **`HighScoreManager._save`:** tiedostolukitus, maksimiarvojen yhdistäminen,
   väliaikainen tiedosto ja atominen korvaus suojaavat tallennusta eri tavoilla.
7. **`Game.run` ja `Game.update`:** 60 FPS:n piirtäminen on erillään 7–16
   askeleen pelinopeudesta. Tilasiirtymä nollaa myös edellisen ruudun aikavälin.

## 7. BFS-algoritmin toiminta

### Selitys aloittelijalle

Ajattele, että käärmeen päästä leviää aalto. Ensin tutkitaan kaikki yhden
askeleen päässä olevat vapaat ruudut, sitten kahden askeleen päässä olevat ja
niin edelleen. Kun aalto saavuttaa ruoan, lyhin reitti on löytynyt, koska
jokainen liike maksaa saman verran ja lähempänä olevat ruudut tutkitaan ensin.
Liikkuminen on sallittu vain neljään pääilmansuuntaan.

`deque` toimii jonona: uusi ruutu lisätään loppuun `append`-metodilla ja
vanhin käsiteltävä ruutu otetaan alusta `popleft`-metodilla. Pythonin
dokumentaatio kuvaa `deque`-rakenteen tehokkaat lisäys- ja poisto-operaatiot.
([Python Software Foundation s.a., collections](https://docs.python.org/3.14/library/collections.html#collections.deque).)

Jokaisesta löydetystä ruudusta tallennetaan sen edeltäjä `parents`-sanakirjaan.
Sama sanakirja kertoo, onko ruutu jo löydetty, joten sitä ei lisätä jonoon
uudelleen. Kun ruoka löytyy, edeltäjiä seurataan taaksepäin aloitusruutuun ja
lista käännetään oikeaan kulkusuuntaan.

Palautettu reitti sisältää seuraavat liikuttavat ruudut ja ruokaruudun, mutta
ei nykyistä pääruutua. Reitin pituus tarkoittaa jäljellä olevien liikkeiden
määrää. `None` tarkoittaa, ettei reittiä ole; tyhjä lista tarkoittaa, että
aloitusruutu oli jo tavoite. `explored` laskee jonosta käsittelyyn otetut
ruudut, myös tavoiteruudun. Se ei sisällä varaliikkeen tulvatäytön käyntejä.

```mermaid
flowchart TD
    A[Lisää pääruutu deque-jonoon] --> B{Onko jonossa ruutuja?}
    B -- Ei --> C[Palauta: reittiä ei löydy]
    B -- Kyllä --> D[Poista vanhin ruutu jonon alusta]
    D --> E[Kasvata tutkittujen ruutujen määrää]
    E --> F{Onko ruutu ruoka?}
    F -- Kyllä --> G[Seuraa edeltäjiä takaisin alkuun]
    G --> H[Käännä reitti ja palauta se]
    F -- Ei --> I[Tutki neljä naapuriruutua]
    I --> J[Hylkää seinät, esteet, vartalo ja jo löydetyt]
    J --> K[Merkitse edeltäjä ja lisää vapaat naapurit jonon loppuun]
    K --> B
```

### Liikkuva vartalo ja turvallisuus

BFS käsittelee nykyisen vartalon paikallaan olevana esteenä. Reitti lasketaan
uudelleen jokaisen liikkeen jälkeen. Näytettävä sininen reitti lähtee aina
nykyisestä pääruudusta. Suunnittelussa häntä on varovaisesti mukana esteissä.

Jos ruokaan ei löydy reittiä, tekoäly simuloi sallitut seuraavat liikkeet.
Se huomioi kyseisessä liikkeessä vapautuvan hännän ja valitsee vaihtoehdon,
josta saavutetaan tulvatäytöllä eniten vapaata tilaa. Jos turvallisia liikkeitä
ei ole, kierros päättyy selityksellä `No safe moves remain.`

Tämä ei ole täydellinen Snake-ratkaisin. Lyhin reitti voi johtaa myöhempään
umpikujaan, eikä varaliikkeen vapaan tilan määrä takaa selviytymistä.
Algoritmi ei ennusta koko vartalon tulevaa liikettä eikä takaa kentän täyttämistä.

BFS:n aika- ja tilavaativuus ovat `O(V + E)` ja `O(V)`, missä `V` on ruutujen
ja `E` niiden välisten sallittujen yhteyksien määrä. Nelisuuntaisessa
ruudukossa yhteyksiä on enintään neljä ruutua kohti, joten haku on kentän
ruutumäärään nähden lineaarinen. Kentässä on 576 ruutua.

## 8. Ennätystietojen tallentaminen

`HighScoreManager` lukee käynnistyksessä projektin `data/highscores.json`-tiedoston:

```json
{
  "Easy": 0,
  "Medium": 0,
  "Hard": 0
}
```

Polku muodostetaan lähdekoodin sijainnista, joten ennätystiedoston sijainti ei
riipu terminaalin työhakemistosta. Puuttuva kansio ja tiedosto luodaan.
Pelaajan ennätys päivitetään heti pisteiden kasvaessa. AI-tilan päivitys
ohitetaan sekä ohjaimessa käytetyllä tilatiedolla että tallennusluokan
`ai_mode`-tarkistuksella.

Vain ei-negatiiviset kokonaisluvut hyväksytään. Merkkijono, liukuluku,
totuusarvo, virheellinen JSON tai väärä ylätason tietorakenne eivät kaada peliä.
Virheelliset kohdat korvautuvat muistissa nollilla, kelvolliset arvot säilyvät.
Vioittunutta tiedostoa ei korvata pelkän lukemisen vuoksi; seuraava uusi
ennätys tallentaa ehjän tietorakenteen. JSONin lukeminen ja kirjoittaminen
käyttävät standardikirjaston `json`-moduulia.
([Python Software Foundation s.a., json](https://docs.python.org/3.14/library/json.html).)

Tallennus lukitsee erillisen `.lock`-tiedoston ja yhdistää levyltä löytyvät
ennätykset muistin arvoihin vaikeustasokohtaisella maksimilla. Tämä estää kahta
samanaikaista peli-ikkunaa pienentämästä toistensa ennätyksiä.
Windowsissa lukitus käyttää `msvcrt.locking`-toimintoa ja Unixissa `fcntl.flock`-toimintoa.
Lukitus vapautuu käyttöjärjestelmän toimesta myös prosessin päättyessä.
([Python Software Foundation s.a., msvcrt](https://docs.python.org/3.14/library/msvcrt.html),
[fcntl](https://docs.python.org/3.14/library/fcntl.html).)

JSON kirjoitetaan ensin samaan kansioon väliaikaiseen tiedostoon, puskurit
tyhjennetään ja valmis tiedosto korvaa vanhan `os.replace`-kutsulla.
Kirjoitusvirhe ei kaada peliä: ennätys säilyy istunnon muistissa ja käyttöliittymä
näyttää tiedostovirheen. Tarkista tällöin `data/`-kansion kirjoitusoikeudet.
Sulje peli ennen tiedoston manuaalista korjaamista. Paikallinen JSON on
käyttäjän muokattavissa, joten tämä ei ole huijauksilta suojattu tulostaulu.

## 9. Yksikkötestaus

Testit käyttävät oikeita logiikkaluokkia. Satunnaisuus tehdään toistettavaksi
antamalla `random.Random`-oliolle siemen. Tiedostotesteissä käytetään vain
Pytestin väliaikaisia `tmp_path`-hakemistoja, ei oikeita pelaajan ennätyksiä.
([pytest contributors s.a.](https://docs.pytest.org/en/stable/how-to/tmp_path.html).)

| Testitiedosto | Tarkistettavat käyttäytymiset |
| --- | --- |
| `test_snake.py` | Liike, kasvu, suunnat, vastasuunta ja useat käännökset |
| `test_food.py` | Vapaa ruutu, rajat, esteiden/vartalon välttäminen ja täysi kenttä |
| `test_ai.py` | Lyhin reitti, esteen kierto, puuttuva reitti, varaliike, häntä ja umpikuja |
| `test_highscore.py` | Luonti, tallennus, lataus, vaikeustasot, AI-erottelu, viallinen data ja rinnakkaiset pelit |
| `test_session.py` | Kaikki törmäykset, pisteet, voitto, tauko, esteiden turvallisuus ja AI:n liike |
| `test_game.py` | Oikeat Pygame-tapahtumat, valikot, ohjaus, reittikytkin, ajastus ja näkymien piirto |

Tarkistuksessa **64 testiä läpäisi, 0 epäonnistui**. Tarkistettu ympäristö ja
muut varmennukset on kirjattu [varmennusmuistioon](docs/verification.md).
Pygamen testit käyttävät SDL:n `dummy`-näyttöajuria, joten ne eivät avaa
ikkunaa. Ulkoista aikasyötettä simuloidaan viiden sekunnin viiveellä, jotta
tauolta paluun virhe ei peity nopeaan testiajoon. Rinnakkaistallennusta
testataan myös kahdella erillisellä Python-prosessilla.

Testejä lisättiin ennen kyseisten ominaisuuksien toteuttamista. Katselmoinnissa
löydetyt ajastus- ja rinnakkaistallennusvirheet toistettiin epäonnistuvilla
regressiotesteillä, korjattiin ja koko sarja suoritettiin uudelleen.
Testimäärä ei tarkoita täydellistä testausta tai mitattua rivikattavuutta.

## 10. Haasteet ja mahdolliset parannukset

Teknisesti vaikeita kohtia ovat liikkuvan hännän käsittely, nopeat
suunnanvaihdot ja ajoituksen erottaminen näkymien vaihdosta. Pelkkä
liikeajastimen nollaus ei riitä, jos tapahtumasilmukka käyttää tauolta
palattaessa ennen tapahtumia mitattua aikaväliä. Toteutus hylkää myös tämän
siirtymäruudun aikavälin.

Atominen tiedoston korvaus estää keskeneräisen JSONin näkymisen lukijalle,
mutta ei yksin estä vanhentuneen muistisisällön tallentamista toisen pelin
päälle. Siksi tallennuksessa on myös lukittu maksimiarvojen yhdistäminen.

**Rajaukset:** tekoäly voi hävitä; ikkuna on kiinteän kokoinen; ääniä,
verkkotulostaulua tai asennuspakettia ei ole. Muita käyttöjärjestelmiä ja
Python-versioita ei ole ajettu tässä toteutusympäristössä. Automaattiset
tapahtumatestit eivät korvaa ihmisen koko pelisession käytettävyysarviota.
Kaikki tehtävänannon ydintoiminnallisuudet on toteutettu.

## 11. Jatkokehitysideat

- Ennen ruokareitin valintaa simuloitu vartalon liike ja poistumisreitin tarkistus.
- BFS:n vertailu A*-algoritmiin samoilla kentillä ja mittareilla.
- Säädettävä ikkunakoko ja ruutukoko pienemmille näytöille.
- Valinnainen ääni ja väripalettien saavutettavuusasetukset.
- Siemenen valinta käyttöliittymästä saman este-/ruokakentän toistamiseen.
- Pidemmät automaattiset pelisimulaatiot ja testikattavuuden mittaus.

Nämä ovat jatkoideoita, eivät valmiiksi toteutettuja ominaisuuksia.

## 12. Lähteet

Haaga-Helia ammattikorkeakoulu s.a. Raportointiohjeet. Luettavissa:
[haaga-helia.fi/fi/opiskelu/raportointiohjeet](https://www.haaga-helia.fi/fi/opiskelu/raportointiohjeet).
Luettu 6.12.2026.

Pygame developers s.a. Pygame documentation. Luettavissa:
[pygame.org/docs](https://www.pygame.org/docs/). Luettu 6.12.2026.
Dokumentaatio tukee tapahtumien, näyttöpinnan ja piirtotoimintojen käyttöä.

Pygame Community s.a. pygame-ce. Python Package Index. Luettavissa:
[pypi.org/project/pygame-ce](https://pypi.org/project/pygame-ce/). Luettu 6.12.2026.

Python Software Foundation s.a. Python 3.14 documentation: collections, json,
msvcrt ja fcntl. Luettavissa:
[collections](https://docs.python.org/3.14/library/collections.html#collections.deque),
[json](https://docs.python.org/3.14/library/json.html),
[msvcrt](https://docs.python.org/3.14/library/msvcrt.html) ja
[fcntl](https://docs.python.org/3.14/library/fcntl.html). Luettu 6.12.2026.

pytest contributors s.a. How to use temporary directories and files in tests.
Luettavissa: [pytestin tmp_path-ohje](https://docs.pytest.org/en/stable/how-to/tmp_path.html).
Luettu 6.12.2026.

## 13. Tekninen esittely

Noin viiden minuutin tekninen esittely on suunniteltu seuraavasti:

| Aika | Sisältö |
| --- | --- |
| 0:00–0:35 | Projektin tavoite ja käytetyt teknologiat |
| 0:35–1:20 | Pelin käynnistys, vaikeustaso, ohjaus, pisteet ja tauko |
| 1:20–2:05 | Moduulit, oliot ja liikkeen/törmäyksen käsittely |
| 2:05–3:20 | AI Mode, sininen reitti, BFS:n jono ja edeltäjät, rajoitukset |
| 3:20–4:00 | JSON-ennätykset, validointi ja AI-pisteiden erottelu |
| 4:00–4:40 | Pytest-ajo ja muutaman merkityksellisen testin selitys |
| 4:40–5:00 | Toteutuksen rajaukset ja yksi perusteltu jatkokehitysidea |
