"""Radar Affitti Maranello: genera la pagina pubblica index.html dai dati della dashboard.

Uso: python3 build_page.py template.html <annunci> <report.json> index.html
- <annunci>: cartella con un file JSON per annuncio (export ArtifactData di "annunci")
  oppure un file JSON con la lista degli annunci.
- <report.json>: il documento report/<AAAA-MM-GG> del giorno.
Nella pagina entrano solo gli annunci attivi. Il badge rosso NEW lo calcola la pagina:
compare sugli annunci con prima_vista uguale alla data di oggi (ora italiana).
"""
import json, os, re, sys, glob

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]
CAMPI = ["id", "titolo", "tipo_soluzione", "categoria", "comune", "localita", "indirizzo", "minuti",
         "canone", "spese", "spese_incluse", "costo_mensile", "mq", "locali", "camere", "bagni", "piano",
         "arredato", "stato", "contratto", "residenza", "posto_auto", "riscaldamento", "classe",
         "coinquilini", "bagno_privato", "disponibile_dal", "deposito", "utenze", "animali", "requisiti",
         "inserzionista", "voto", "note", "fonti", "segnali_truffa", "da_verificare", "prima_vista"]
DONNE = re.compile(r"donn|ragazz[ae]\b|lavoratric|studentess", re.I)


def carica_annunci(path):
    if os.path.isdir(path):
        rows = []
        for f in sorted(glob.glob(os.path.join(path, "**", "*.json"), recursive=True)):
            d = json.load(open(f))
            d = d.get("data", d) if isinstance(d, dict) and "data" in d and isinstance(d["data"], dict) else d
            d.setdefault("id", os.path.splitext(os.path.basename(f))[0])
            rows.append(d)
        return rows
    return json.load(open(path))


def main(template, annunci_path, report_path, out):
    rep = json.load(open(report_path))
    rep = rep.get("data", rep) if isinstance(rep.get("data"), dict) else rep
    attivi = [a for a in carica_annunci(annunci_path)
              if (a.get("stato_annuncio") in (None, "attivo")) and not a.get("escluso")]
    annunci = []
    for a in attivi:
        d = {k: a.get(k) for k in CAMPI if a.get(k) not in (None, "", [])}
        d["criteri"] = [[c.get("nome"), c.get("esito"), c.get("descrizione"), c.get("punti"), c.get("peso")]
                        for c in (a.get("criteri") or [])]
        req = a.get("requisiti") or ""
        d["solo_donne"] = bool(DONNE.search(req)) and "uomini" not in req.lower()
        annunci.append(d)
    y, m, g = (int(x) for x in rep["data"][:10].split("-"))
    data = {"aggiornato": f"{g} {MESI[m - 1]} {y}", "titolo": rep.get("titolo", ""),
            "sintesi": rep.get("sintesi", ""), "punti": rep.get("punti", []), "annunci": annunci}
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = open(template).read()
    assert "__DATA__" in html, "segnaposto __DATA__ mancante nel template"
    open(out, "w").write(html.replace("__DATA__", js))
    nuovi = sum(1 for a in annunci if a.get("prima_vista") == rep["data"][:10])
    print(f"{out}: {len(annunci)} annunci attivi, {nuovi} nuovi del {rep['data'][:10]}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
