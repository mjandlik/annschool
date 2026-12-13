#!/usr/bin/env python3
"""Kontrola HTML písemky Ann School (system/Kontrola_pisemka_vXX.py) – pro Sablona_pisemka_v01.

Použití (z rootu repozitáře):
    python3 system/Kontrola_pisemka_v01.py <předmět>/<tema>_pisemka_vXX.html

Co ověří (iPad na výšku 820 × 1180 i na šířku 1180 × 820, device_scale_factor 2):
  1. stránka se načte bez chyb v konzoli, nic se neposouvá vodorovně, papír je aspoň 260 px vysoký,
     časová osa má kolečko pro každou otázku + „Souhrn“, verze a téma odpovídají názvu souboru,
  2. konfigurace: každá otázka je typ "napis" s textem; žádná otázka nemá answer, options, hint, reseni,
     vzor ani spravne (správné odpovědi nesmí být ve veřejné stránce – Navod_test kap. 10),
  3. pole odpovědi je textarea (Scribble i klávesnice) bez automatických oprav (autocorrect off, spellcheck false),
  4. napsaná odpověď se po 3 s bez psaní pošle jako „odpoved“ s textem, při přechodu na jinou otázku hned;
     přechod pošle „presun“, start posílá priklady se zadáním a žádné správné odpovědi,
  5. papír: tah myší se uloží k otázce, po přechodu jinam a zpět zůstane; dotyk pera (touchType „stylus“)
     na papíře má potlačené výchozí chování, pole odpovědi ne (Scribble – Pouceni bod 20),
  6. znovuotevření: odpovědi, papír a aktuální otázka zůstanou, událost „pokracovani“, žádný nový „start“,
  7. souhrn ukáže odpovědi, „Odevzdat písemku“ pošle „odevzdani“ se všemi odpověďmi, pole se zamknou,
     po znovuotevření zůstane odevzdáno a zamčeno,
  8. stránka neukazuje žádné „Vyhodnotit“, „Nápověda“ ani správné odpovědi.
"""
import asyncio, http.server, json, os, re, socketserver, sys, threading
from playwright.async_api import async_playwright

ENDPOINT = "https://zaznam.test/exec"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(root):
    handler = lambda *a, **k: QuietHandler(*a, directory=root, **k)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def kontrola(path):
    full = os.path.abspath(path)
    name = os.path.basename(full)
    root = os.path.dirname(full)
    while not os.path.isdir(os.path.join(root, "system")) and os.path.dirname(root) != root:
        root = os.path.dirname(root)
    httpd = serve(root)
    rel = os.path.relpath(full, root).replace(os.sep, "/")
    url = f"http://127.0.0.1:{httpd.server_address[1]}/{rel}"
    P, ev = [], []
    ok = lambda c, t: (print(f"  {'OK ' if c else 'CHYBA'} {t}"), None if c else P.append(t))

    async def on_route(route):
        try:
            ev.extend(json.loads(route.request.post_data or "{}").get("udalosti", []))
        except Exception as e:  # noqa
            P.append(f"záznam: neplatná data ({e})")
        await route.fulfill(status=200, content_type="application/json", body='{"ok":true}',
                            headers={"Access-Control-Allow-Origin": "*"})

    def udal(u):
        seen, out = set(), []
        for e in ev:
            if e.get("udalost") == u and e.get("id") not in seen:
                seen.add(e.get("id"))
                d = e.get("detail")
                if isinstance(d, str):
                    try: e = dict(e, detail=json.loads(d))
                    except ValueError: pass
                out.append(e)
        return out

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 820, "height": 1180}, device_scale_factor=2)
        await ctx.add_init_script(f"window.ANNSCHOOL_ENDPOINT = {json.dumps(ENDPOINT)};")
        await ctx.route(ENDPOINT + "*", on_route)
        await ctx.route("**/index.html", lambda r: r.fulfill(status=200, content_type="text/html", body="<!doctype html><title>rozcestnik</title>"))
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await page.goto(url)
        await page.wait_for_timeout(400)

        # 1) + 2) konfigurace
        k = await page.evaluate("""(() => ({ v: TEST.version, t: TEST.topic, q: TEST.questions.filter(q => q.section === undefined)
            .map(q => ({ keys: Object.keys(q).filter(x => !x.startsWith('_')), type: q.type, text: q.text || '' })) }))()""")
        m = re.match(r"(.+)_pisemka_(v\d\d)\.html$", name)
        if m and not name.startswith("Sablona_"):
            ok(k["v"] == m.group(2), f"TEST.version {k['v']} = verze v názvu {m.group(2)}")
            ok(k["t"] == m.group(1), f"TEST.topic {k['t']} = téma v názvu {m.group(1)}")
        n = len(k["q"])
        ok(n > 0 and all(q["type"] == "napis" and q["text"].strip() for q in k["q"]), f"{n} otázek, všechny typ napis s textem")
        zak = sorted({x for q in k["q"] for x in q["keys"] if x in ("answer", "options", "hint", "reseni", "vzor", "spravne", "fields")})
        ok(not zak, "v konfiguraci nejsou správné odpovědi, možnosti ani nápovědy" + (f" (našel jsem {zak})" if zak else ""))

        async def rozvrzeni(popis):
            r = await page.evaluate("""(() => { show(0); return { hs: document.documentElement.scrollWidth > innerWidth + 1,
                ph: $('paperView').offsetHeight, tl: document.querySelectorAll('#tlItems .tl-b').length }; })()""")
            ok(not r["hs"], f"{popis}: nic se neposouvá vodorovně")
            ok(r["ph"] >= 260, f"{popis}: papír {r['ph']} px (aspoň 260)")
            ok(r["tl"] == n + 1, f"{popis}: časová osa {r['tl']} koleček (otázky + Souhrn)")
        await rozvrzeni("na výšku")
        await page.set_viewport_size({"width": 1180, "height": 820}); await page.wait_for_timeout(250)
        await rozvrzeni("na šířku")
        await page.set_viewport_size({"width": 820, "height": 1180}); await page.wait_for_timeout(250)

        # 3) pole
        a = await page.evaluate("""(() => { const t = QS[0]._ta; return { tag: t.tagName, ac: t.getAttribute('autocorrect'), sc: t.spellcheck }; })()""")
        ok(a["tag"] == "TEXTAREA" and a["ac"] == "off" and a["sc"] is False, "pole odpovědi: textarea bez automatických oprav")
        # 8) nic neprozrazuje
        txt = await page.evaluate("document.body.innerText")
        ok(not re.search(r"Vyhodnotit|Nápověda|Správně je|Ukázat řešení", txt), "stránka nemá Vyhodnotit, Nápovědu ani správné odpovědi")

        # 4) odpověď a záznam
        st = udal("start")
        ok(len(st) == 1 and len(st[0]["detail"]["priklady"]) == n and not any("spravna" in x for x in st[0]["detail"]["priklady"]),
           "start: priklady se zadáním, bez správných odpovědí")
        await page.click("#pages .qpage:not([hidden]) textarea")
        await page.keyboard.type("Zkušební odpověď 1")
        await page.wait_for_timeout(3600)
        od = [e for e in udal("odpoved") if e.get("priklad") == 1]
        ok(od and od[-1].get("odpoved") == "Zkušební odpověď 1", "po 3 s bez psaní se pošle „odpoved“ s textem")
        await page.evaluate("QS[1]._ta.value = ''")
        await page.evaluate("show(1)")
        await page.click("#pages .qpage:not([hidden]) textarea")
        await page.keyboard.type("Druhá")
        await page.evaluate("show(2)")
        await page.wait_for_timeout(2500)   # zaznam.js posílá dávkově
        od2 = [e for e in udal("odpoved") if e.get("priklad") == 2]
        ok(od2 and od2[-1].get("odpoved") == "Druhá", "při přechodu na jinou otázku se odpověď pošle hned")
        ok(any(e.get("priklad") == 3 for e in udal("presun")), "přechod pošle „presun“")

        # 5) papír
        box = await page.evaluate("(() => { const r = $('paper').getBoundingClientRect(); return [r.left, r.top]; })()")
        await page.mouse.move(box[0] + 60, box[1] + 60); await page.mouse.down()
        await page.mouse.move(box[0] + 160, box[1] + 90, steps=6); await page.mouse.up()
        s1 = await page.evaluate("QS[2]._strokes.length")
        await page.evaluate("show(0)"); await page.evaluate("show(2)")
        s2 = await page.evaluate("QS[2]._strokes.length")
        ok(s1 == 1 and s2 == 1, "tah na papír se uloží k otázce a po přechodu zůstane")
        pero = await page.evaluate("""(() => { const mk = (el, typ) => { const e = new Event('touchstart', { bubbles: true, cancelable: true });
            Object.defineProperty(e, 'changedTouches', { value: [{ touchType: typ }] }); el.dispatchEvent(e); return e.defaultPrevented; };
            return { papir: mk($('paperView'), 'stylus'), prst: mk($('paperView'), 'direct'), pole: mk(QS[2]._ta, 'stylus') }; })()""")
        ok(pero["papir"] and not pero["prst"] and not pero["pole"], "pero na papíře potlačené, prst a pole odpovědi ne (Scribble)")

        # 6) znovuotevření
        n_start = len(udal("start"))
        await page.reload(); await page.wait_for_timeout(500)
        r = await page.evaluate("({ cur, t1: QS[0]._ta.value, t2: QS[1]._ta.value, s: QS[2]._strokes.length })")
        ok(r["cur"] == 2 and r["t1"] == "Zkušební odpověď 1" and r["t2"] == "Druhá" and r["s"] == 1,
           "po znovuotevření zůstanou odpovědi, papír i aktuální otázka")
        ok(len(udal("pokracovani")) == 1 and len(udal("start")) == n_start, "„pokracovani“ a žádný nový „start“")

        # 7) odevzdání
        await page.evaluate(f"show({n})")
        s_txt = await page.evaluate("$('summary').innerText")
        ok("Zkušební odpověď 1" in s_txt and "bez odpovědi" in s_txt, "souhrn ukáže odpovědi i chybějící")
        await page.click("#btnOdevzdat"); await page.wait_for_timeout(400)
        o = udal("odevzdani")
        ok(len(o) == 1 and o[0]["detail"]["priklady"][0]["odpoved"] == "Zkušební odpověď 1" and len(o[0]["detail"]["priklady"]) == n,
           "„Odevzdat písemku“ pošle „odevzdani“ se všemi odpověďmi")
        z = await page.evaluate("QS.every(q => q._ta.disabled)")
        ok(z, "po odevzdání jsou pole zamčená")
        await page.reload(); await page.wait_for_timeout(500)
        z2 = await page.evaluate("odevzdano && QS.every(q => q._ta.disabled)")
        ok(z2, "po znovuotevření zůstane odevzdáno a zamčeno")
        await page.evaluate("show(0)")
        await page.screenshot(path="/tmp/pisemka_kontrola.png")
        ok(not errors, "bez chyb v konzoli" + (f": {errors[:3]}" if errors else ""))
        await browser.close()
    httpd.shutdown()
    print("Vše v pořádku." if not P else f"Chyby: {len(P)}")
    return not P


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    sys.exit(0 if asyncio.run(kontrola(sys.argv[1])) else 1)
