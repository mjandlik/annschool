#!/usr/bin/env python3
"""Kontrola pokrytí látky (system/Kontrola_pokryti_vXX.py) – od 13.12.2026 (Pouceni bod 43).

Hlídá, že zápisky, Rychloučení a test k tématu obsahují VŠECHNO, co je v zápiscích ze školy
(sešit, pracovní listy, co Martin poslal). Seznam položek látky je v
    system/data/pokryti/<předmět>-<tema>.json
a vzniká PŘED tvorbou materiálů, přímo ze zdrojových zápisků (každý autor, dílo, pojem, rčení, letopočet,
oprava chyby ze sešitu…). Při každém doplnění zápisků se doplní i seznam.

Formát:
{
  "tema": "literatura/rimska-literatura",
  "zdroj": "zápisky z hodiny 06.12.2026 (2 fotky), pracovní listy 12.12.2026",
  "polozky": [
    {"pojem": "Komedie o hrnci", "hledej": "hrnci"},
    {"pojem": "Caesar psal i latinskou gramatiku", "hledej": "caesar&gramatik"},
    {"pojem": "Tíryns", "hledej": "tíryns", "bez": ["test"], "proc": "drobnost, je v Rychloučení"}
  ]
}
- "hledej": malá písmena, kmen slova; „|“ = stačí jedna z variant, „&“ = musí být všechny části.
- "bez": typy, kde položka být nemusí (jen s "proc"); jinak musí být v zápiscích, Rychloučení i testu
  (v každém, který k tématu existuje). Písemka nanečisto se nekontroluje (pokrývá jen ~70 %).

Použití (z rootu repozitáře):
    python3 system/Kontrola_pokryti_v01.py literatura/rimska-literatura
    python3 system/Kontrola_pokryti_v01.py --vse        # všechna témata, která mají seznam
Skončí „Pokrytí v pořádku.“ (kód 0), jinak vypíše chybějící položky (kód 1).
"""
import glob, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPY = ("zapisky", "rychlouceni", "test")


def text(p):
    s = open(p, encoding="utf-8").read()
    if "OBSAH STRÁNKY" in s and "KONEC OBSAHU" in s:
        s = s[s.index("OBSAH STRÁNKY"):s.index("KONEC OBSAHU")]
    else:
        for m in ("const TEST = {", "const RYCHLO = {"):
            if m in s:
                s = s[s.index(m):s.index("KONEC KONFIGURACE")]
                break
    s = re.sub(r"<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    # \u escapy v JSON konfiguraci
    s = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)
    return unicodedata.normalize("NFC", s).lower()


def ma(t, hledej):
    h = unicodedata.normalize("NFC", hledej).lower()
    return all(any(a.strip() in t for a in cast.split("|")) for cast in h.split("&"))


def soubory(tema):
    """Aktuální (nejvyšší) verze zápisků, Rychloučení a testu k tématu (bez částí -xxx a opravných testů)."""
    out = {}
    for typ in TYPY:
        f = sorted(glob.glob(os.path.join(ROOT, f"{tema}_{typ}_v[0-9][0-9].html")))
        if f:
            out[typ] = f[-1]
    return out


def zkontroluj(cesta_json):
    d = json.load(open(cesta_json, encoding="utf-8"))
    tema = d["tema"]
    sb = soubory(tema)
    chyby = []
    if not sb:
        return [f"{tema}: žádné zápisky, Rychloučení ani test"]
    T = {k: text(v) for k, v in sb.items()}
    for p in d["polozky"]:
        bez = set(p.get("bez", []))
        if bez and not p.get("proc"):
            chyby.append(f"{tema}: položka „{p['pojem']}“ má výjimku bez důvodu (proc)")
        chybi = [k for k, t in T.items() if k not in bez and not ma(t, p["hledej"])]
        if chybi:
            chyby.append(f"{tema}: „{p['pojem']}“ chybí v: {', '.join(chybi)}")
    return chyby


def main():
    os.chdir(ROOT)
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    if sys.argv[1] == "--vse":
        seznamy = sorted(glob.glob("system/data/pokryti/*.json"))
    else:
        tema = sys.argv[1].strip("/")
        seznamy = [f"system/data/pokryti/{tema.replace('/', '-')}.json"]
        if not os.path.exists(seznamy[0]):
            print(f"CHYBA: seznam látky {seznamy[0]} neexistuje – vytvoř ho ze zápisků ze školy (Navod_material kap. 3)")
            sys.exit(1)
    vse = []
    for s in seznamy:
        ch = zkontroluj(s)
        n = len(json.load(open(s, encoding="utf-8"))["polozky"])
        print(f"  {s}: {n} položek, chybí {len(ch)}")
        vse += ch
    for c in vse:
        print("  - " + c)
    print("Pokrytí v pořádku." if not vse else f"CHYBY: {len(vse)}")
    sys.exit(0 if not vse else 1)


if __name__ == "__main__":
    main()
