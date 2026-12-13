# Návod: časová osa písemek a plán učení (system/Navod_pisemky_v01)

Stav podle domluvy s Martinem 12.12.2026. Stránka: `pisemky.html` (stálá adresa, tlačítko „Písemky“ v rozcestníku).
Data: `system/data/pisemky.json` (písemky a akce) a `system/data/plan.json` (plán učení). Oba soubory mají stálou adresu
(neverzují se v názvu) a kontroluje je `Kontrola_repo` (od v06 / v07). Repozitář je veřejný: žádné známky, jména učitelů ani spolužáků.

## 1. Co stránka ukazuje
- Jen časová osa celého školního roku; posouvá se do stran (prst, kolečko, šipky), po otevření skočí na dnešek (červená čára „dnes“).
  Žádný seznam, plán po dnech, „Dnes se uč“ ani „Nejbližší“ – Martin je 12.12.2026 zrušil jako moc složité.
- Nahoře: „Rozcestník“, tlačítko „Učení“ (zap / vyp, výchozí zap, volba se pamatuje) a filtr předmětů + „Akce a volno“.
- Písemka = rámeček podbarvený barvou předmětu (zkratka, datum, název; velká písemka má hvězdičku ★). Od data vede k rámečku
  svislá čára zakončená tečkou; víc písemek v jeden den = víc čar vedle sebe v pořadí podle hodiny, kdy se píšou (`cas`).
- Učení zapnuté: vlevo od písemky je bílý pruh ve stejném rámečku (od prvního dne učení) a ve dnech, kdy se má učit,
  štítek s počtem hodin („2 hod“). Z akcí zůstanou jen prázdniny, volno a akce s vlivem na docházku (druh `volno`, `vylet`).
- Učení vypnuté: jen písemky a všechny akce.
- Jednodenní akce má zaoblený rámeček, čáru od data a tečku na rámečku (jako písemka). Vícedenní akce (prázdniny, lyžák) je hranatý pruh
  přes své dny, bez čáry a tečky (13.12.2026).
- Klepnutí na písemku, pruh nebo štítek otevře pod osou detail písemky s odkazy na materiály k tématu (`temata`).
  Klepnutí do detailu mimo odkazy otevře rozcestník na předmětu písemky (`index.html#p-<předmět>`, předmět začíná nahoře; 13.12.2026).

## 2. pisemky.json
- `aktualizovano` – registr poslední aktualizace z Edookitu (ISO čas s pásmem). Kdy se aktualizuje, říkají pravidla projektu (kap. 10).
- `pisemky[]`: `datum`, `cas` (začátek hodiny, kvůli pořadí v jednom dni), `predmet` (klíč z `predmety`), `nazev`,
  `temata` (témata ze složky předmětu, i prázdné), `velka: true` u čtvrtletky, `temataOdhad: true` u odhadnutého rozsahu.
- `akce[]`: `od`, `do` (nepovinné), `druh` (`volno` prázdniny a svátky | `vylet` lyžák, výlety, exkurze, workshopy v době výuky |
  `skola` vysvědčení, schůzky | `trida` akce třídy), `nazev`. Jen akce třídy 1.B, bez popisů a jmen.
- `predmety`: název, zkratka, barva.

## 3. plan.json – pravidla plánu učení (Martin 12.12.2026)
- Čas: vstává nejméně 1 h 45 min před školou, spí 8 h, učí se nejdřív 3 h po škole (`rozvrh`, lichý týden má pondělí od 9:00).
- Denní limit: školní den 3 h, volný den 5 h, **neděle 6 h**. **V pátek se neučí nikdy.** Dny `bezUceni` (Vánoce, Silvestr, lyžák) = 0.
- O víkendu má **přednost neděle**; sobota se použije, jen když se to jinak nevejde.
- Bloky: běžně asi 2 h (`blokMin`), **nejméně 1 h**; mezi bloky volno. Dva bloky téhož předmětu v jeden den jen z nouze.
- Motivace je největší před písemkou: malá písemka se začíná nejdřív 4 dny předem, velká 9 dní předem; jediný blok co nejblíž písemce.
  Poslední večer před písemkou je volný; výjimka: před pondělní písemkou se učí v neděli.
- Hodiny: malá písemka 3 h, velká 8 h, angličtina 2 h (`hodinyPredmet`).
- Doučení slabých témat (`douceni`): písemka za 3 → 2 h, za 4 → 4 h, za 5 → 6 h; jen když na téma navazuje další písemka (`pro`)
  nebo je to základ dalšího učiva (`do` = termín). Doučení k písemce se plánuje těsně před učením na ni. Známka se do souboru nepíše.
  Doučení bez vypsané písemky se na ose neukazuje (jen se s ním počítá v kapacitě dnů).
- Matematika, fyzika, chemie (`technicke`) přednostně ve dnech, kdy může pomoct táta (víkend, volno, večer před školou od 7:15).

## 4. Odhad rozsahu písemky (`pisemkyPlan`)
U každé nově vypsané písemky odhadni rozsah a zapiš `"datum/predmet": { hodiny, bloku, predemDni, duvod }`:
- Doba od minulé písemky z předmětu: do 3 týdnů = běžná (3 h), 4–6 týdnů = větší (4 h), 2 měsíce a víc = velká (4,5–5 h).
- Hodně pojmů, jmen a letopočtů (geografie, dějepis, biologie, literatura) → učit na víckrát: 3 bloky a začít dřív (`predemDni` 8–13).
- Dovednostní test z jazyka (čtení, poslech) nebo slovíčka → 1–2 h, 1 blok.
- Název písemky ukazuje okruhy: víc okruhů v názvu = víc hodin.
- Když mezi učením a písemkou leží dny bez učení (lyžák, prázdniny), dej `predemDni` tak, aby část vyšla ještě před nimi.
- `duvod` je krátké zdůvodnění pro Martina (bez známek). Bez záznamu platí výchozí hodiny z kap. 3.

## 5. Jednorázové výjimky od Martina
- `kapacita` (limit konkrétního dne v minutách), `posledniDen` (poslední den učení pro písemku), `pevne` (pevný blok: den, úkol, minuty;
  úkol = `p:datum:predmet` nebo `d:id`), `pisemkyHodiny`. Důvod zapiš do `vyjimkyPoznamka`. Staré výjimky po termínu smaž při další úpravě.

## 6. Po každé změně dat
- Nastav `aktualizovano`, spusť `python3 system/Kontrola_repo_vXX.py` a ověř stránku v prohlížeči (tablet i telefon): bez chyb v konzoli,
  žádné učení v pátek, soboty jen z nouze, žádný den nad limit, nejmenší blok 1 h, součet hodin u každé písemky sedí.
