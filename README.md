# Borba za teritoriju — Zadatak I i PvP deo Zadatka II

Jednostavan GUI za početno stanje i partiju između dva čoveka.

## Pokretanje

Iz ovog direktorijuma pokrenite:

```powershell
python main.py
```

Potreban je Python 3.10 ili noviji; projekat koristi samo standardnu biblioteku.

## Sadržaj projekta

- `game/state.py` — struktura ćelije i stanja table;
- `game/initialization.py` — provera N i K i generisanje nasumične table;
- `game/rules.py` — dozvoljene boje i validacija izbora;
- `game/moves.py` — provera i primena poteza, osvajanje povezanih polja i predaja poteza;
- `game/game_status.py` — provera kraja igre i pobednika;
- `interface/gui.py` — unos parametara, prikaz stanja i izbor boje klikom na obojeni uzorak iz palete;
- `main.py` — pokretanje GUI prozora.

Dozvoljeni potez je boja koja osvoji povezana neutralna polja pored regiona igrača. Posle poteza sva polja njegovog regiona dobijaju izabranu boju i drugi igrač dolazi na potez. Ako se regioni dodiruju i igrač izabere boju protivničkog regiona, preuzima sva njegova polja i pobeđuje.
