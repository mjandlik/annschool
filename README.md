# Ann School – materiály a testy

Rozcestník pro Ann: https://mjandlik.github.io/annschool/

- `index.html` – rozcestník (seznam se načítá automaticky, tlačítka „Výsledky“ a „Stáhnout ZIP“, v horním panelu přepínač předmětů, nadpis každého předmětu v barevném pruhu přes celou šířku stránky (barvy v `BARVY`), volitelný rámeček „Příprava na test“ – nahoře, nebo s `predmet` uvnitř sekce předmětu). Návrat na místo (13.12.2026): `index.html#p-<předmět>` skočí na předmět; po návratu ze stránky nebo testu tlačítkem „Rozcestník“ skočí na téma, ze kterého se přišlo (krátce ho orámuje).
- `vysledky.html` – přehled výsledků testů a čtení teorie – jeden seznam podle času se štítkem typu, tlačítka se jmény, filtr předmětu a typu (Chápu / Nechápu, papír a texty „Vyzkoušej se“, u testů „📋 Pro Clauda“ = obrázek zadání a papíru pro rozbor chyby; data z Google tabulky, viz `system/Navod_test_vXX.md`, kap. 9).
- `pisemky.html` – časová osa písemek a školních akcí s plánem učení (tlačítko „Učení“: pruh se štítky hodin před každou písemkou). Popis, data (`system/data/pisemky.json`, `system/data/plan.json`), pravidla plánu a odhad rozsahu písemek: `system/Navod_pisemky_vXX.md`.
- `zarizeni.html` – označení zařízení přezdívkou (`zarizeni.html?u=<přezdívka>`).
- `matematika/`, `fyzika/`, `chemie/` – soubory pro Ann: `<tema>_<typ>_vXX.html` (vlastní materiály a testy jsou HTML; PDF jsou jen vstupy – sešit a školní materiály).
- `system/` – šablona testu (`Sablona_test_vXX.html` – rozpracovaný test pokračuje po zavření i po „⌂ Rozcestník“, „Začít znovu“ pošle stav do výsledků jako „resetováno“, od v32 volitelně bez papíru – test pojmů, od v33 slepé obrázky s rozbalovacími nabídkami a body po pojmech), šablona písemky nanečisto (`Sablona_pisemka_vXX.html` – žák odpovědi píše perem přes Scribble nebo klávesnicí, nic se nevyhodnocuje, „Odevzdat písemku“ pošle odpovědi do výsledků; kontrola `Kontrola_pisemka_vXX.py`), šablona stránky s teorií (`Sablona_material_vXX.html` – kapitoly s Chápu / Nechápu, „Vyzkoušej se“ – papír na psaní perem, obrázek a text jdou do výsledků, „Přeskočit bez volby“, od v04 volitelně volný přechod bez zamykání), předrenderování vzorců (`Vzorce_vXX.js`), návody pro chat (`Navod_test_vXX.md`, `Navod_material_vXX.md`), poučení z chyb (`Pouceni_vXX.md`), kontroly (`Kontrola_testu_vXX.py` – jeden test, `Kontrola_repo_vXX.py` – celý repozitář před každým pushem, `Kontrola_pokryti_vXX.py` – zápisky, Rychloučení a test pokrývají celou látku ze seznamu `data/pokryti/`), skript Google tabulky, knihovny.
- `jak-to-funguje_vXX.html` – technický popis systému pro zájemce.
- `archiv/` – starší verze (plochý archiv, `<složka>-<původní název>`).

Platí vždy soubor s nejvyšší verzí `_vXX`.
