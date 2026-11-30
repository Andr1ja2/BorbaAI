# Borba za teritoriju — Zadatak I

Jednostavan GUI za prvu fazu projekta „Borba za teritoriju (Territory Duel)“.

## Pokretanje

Iz ovog direktorijuma pokrenite:

```powershell
python main.py
```

Potreban je Python 3.10 ili noviji; projekat koristi samo standardnu biblioteku.

## Sadržaj prve faze

- `game/state.py` — struktura ćelije i stanja table;
- `game/initialization.py` — provera N i K i generisanje nasumične table;
- `game/rules.py` — dozvoljene boje i validacija izbora;
- `game/game_status.py` — provera kraja igre i pobednika;
- `interface/gui.py` — unos parametara, prikaz stanja i izbor boje klikom na obojeni uzorak iz palete;
- `main.py` — pokretanje GUI prozora.

Dozvoljeni potez je boja susednog neutralnog polja. Ako se regioni dodiruju preko polja drugog igrača, njegova boja je dozvoljena i njen izbor preuzima ceo protivnički region, čime se igra završava. U ovoj fazi izbor boje se proverava, ali se stanje table ne menja: operator promene stanja pripada Zadatku II.
