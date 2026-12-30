import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import requests

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30e"
OUT.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; GRA-Historical-Research/1.0; +https://github.com/GlobalRestitutionAlliance)",
    "Accept": "text/html,application/xhtml+xml,text/plain,application/pdf,*/*",
}

TARGETS = [
    ("PAPAL_1452_Dum_Diversas.html", "https://www.papalencyclicals.net/nichol05/dum_diversas.htm", ["dum diversas", "nicolaus", "nicholas", "saracen", "pagan"]),
    ("PAPAL_1455_Romanus_Pontifex.html", "https://www.papalencyclicals.net/nichol05/romanus_pontifex.htm", ["romanus pontifex", "nicholas", "alfonso", "portugal"]),
    ("PAPAL_1493_Inter_Caetera.html", "https://www.papalencyclicals.net/alex06/alex06inter.htm", ["inter caetera", "alexander", "ferdinand", "isabella"]),
    ("AVALON_1493_Inter_Caetera.html", "https://avalon.law.yale.edu/15th_century/mod001.asp", ["inter caetera", "alexander", "ferdinand"]),
    ("AVALON_1492_Capitulations_Santa_Fe.html", "https://avalon.law.yale.edu/15th_century/santafe.asp", ["santa fe", "columbus", "ferdinand"]),
    ("AVALON_1492_Columbus_Letter_1493.html", "https://avalon.law.yale.edu/15th_century/columbus.asp", ["columbus", "juana", "cuba", "hispaniola"]),
    ("AVALON_1494_Treaty_of_Tordesillas.html", "https://avalon.law.yale.edu/15th_century/mod002.asp", ["tordesillas", "leagues", "castile", "portugal"]),
    ("AVALON_1648_Peace_of_Westphalia.html", "https://avalon.law.yale.edu/17th_century/westphal.asp", ["westphalia", "munster", "spain", "empire"]),
    ("AVALON_1713_Treaty_of_Utrecht_Asiento.html", "https://avalon.law.yale.edu/18th_century/utrecht.asp", ["utrecht", "spain", "asiento", "assiento", "britain"]),
    ("VATICAN_2023_Doctrine_of_Discovery_Statement.html", "https://press.vatican.va/content/salastampa/en/bollettino/pubblico/2023/03/30/0238/00515.html", ["doctrine of discovery", "inter caetera", "indigenous"]),
    ("AVALON_1795_Pinckney_Treaty.html", "https://avalon.law.yale.edu/18th_century/sp1795.asp", ["spain", "navigation", "mississippi"]),
    ("AVALON_1823_Monroe_Doctrine.html", "https://avalon.law.yale.edu/19th_century/monroe.asp", ["monroe", "european powers", "hemisphere"]),
    ("GUTENBERG_1552_Las_Casas_Brief_Account.txt", "https://www.gutenberg.org/cache/epub/20321/pg20321.txt", ["casas", "cuba", "indians", "hispaniola"]),
    ("WIKISOURCE_1513_Requerimiento.html", "https://en.wikisource.org/wiki/El_Requerimiento", ["requerimiento", "alexander", "spain"]),
    ("WIKISOURCE_1512_Laws_of_Burgos.html", "https://en.wikisource.org/wiki/Laws_of_Burgos", ["burgos", "encomienda", "indians"]),
    ("WIKISOURCE_1542_New_Laws_of_the_Indies.html", "https://en.wikisource.org/wiki/New_Laws_of_the_Indies", ["new laws", "charles", "indians"]),
    ("WIKISOURCE_1670_Treaty_of_Madrid.html", "https://en.wikisource.org/wiki/Treaty_of_Madrid_(1670)", ["madrid", "spain", "america"]),
    ("WIKISOURCE_1479_Treaty_of_Alcacovas.html", "https://en.wikisource.org/wiki/Treaty_of_Alc%C3%A1%C3%A7ovas", ["alca", "castile", "portugal"]),
    ("WIKISOURCE_1494_Treaty_of_Tordesillas.html", "https://en.wikisource.org/wiki/Treaty_of_Tordesillas", ["tordesillas", "leagues", "castile"]),
    ("WIKISOURCE_1555_Jacques_de_Sores.html", "https://en.wikipedia.org/wiki/Jacques_de_Sores", ["havana", "1555", "corsair"]),
    ("WIKIPEDIA_1492_Columbus_Cuba_Bariay.html", "https://en.wikipedia.org/wiki/Bariay", ["cuba", "columbus", "1492"]),
    ("WIKIPEDIA_1511_Hatuey_Cuba.html", "https://en.wikipedia.org/wiki/Hatuey", ["cuba", "vel", "1512"]),
    ("WIKIPEDIA_1530_El_Cobre_Mine.html", "https://en.wikipedia.org/wiki/El_Cobre,_Cuba", ["copper", "cuba", "mine"]),
    ("WIKIPEDIA_1662_Asiento_Grillo_Lomellino.html", "https://en.wikipedia.org/wiki/Asiento_de_Negros", ["asiento", "spain", "slave"]),
    ("WIKIPEDIA_1713_Real_Astillero_Havana.html", "https://en.wikipedia.org/wiki/Havana_Shipyard", ["havana", "shipyard", "trinidad"]),
    ("WIKIPEDIA_1817_Anglo_Spanish_Slave_Treaty.html", "https://en.wikipedia.org/wiki/Anglo-Spanish_treaty_for_the_abolition_of_the_slave_trade", ["spain", "slave", "1817"]),
    ("WIKIPEDIA_CARICOM_10_Point_Plan.html", "https://en.wikipedia.org/wiki/CARICOM_Reparations_Commission", ["caricom", "reparations", "ten"]),
    ("WIKIPEDIA_1503_Casa_de_Contratacion.html", "https://en.wikipedia.org/wiki/Casa_de_Contrataci%C3%B3n", ["seville", "indies", "1503"]),
    ("WIKIPEDIA_1524_Council_of_the_Indies.html", "https://en.wikipedia.org/wiki/Council_of_the_Indies", ["indies", "1524", "charles"]),
    ("WIKIPEDIA_1561_Spanish_Treasure_Fleet.html", "https://en.wikipedia.org/wiki/Spanish_treasure_fleet", ["havana", "fleet", "flota"]),
    ("WIKIPEDIA_1558_Fugger_Welser_Americas.html", "https://en.wikipedia.org/wiki/Welser", ["charles", "venezuela", "banker"]),
    ("WIKIPEDIA_1523_Jean_Fleury.html", "https://en.wikipedia.org/wiki/Jean_Fleury", ["fleury", "corsair", "cort"]),
    ("WIKIPEDIA_1553_Francois_Le_Clerc.html", "https://en.wikipedia.org/wiki/Fran%C3%A7ois_Le_Clerc", ["havana", "santiago", "1554"]),
    ("WIKIPEDIA_1522_Guama_Cuba.html", "https://en.wikipedia.org/wiki/Guam%C3%A1", ["cuba", "1522", "rebel"]),
    ("WIKIPEDIA_1508_Sebastian_de_Ocampo.html", "https://en.wikipedia.org/wiki/Sebasti%C3%A1n_de_Ocampo", ["cuba", "1508", "circumnavig"]),
    ("WIKIPEDIA_1855_Antonio_Lopez_Comillas.html", "https://en.wikipedia.org/wiki/Antonio_L%C3%B3pez_y_L%C3%B3pez,_1st_Marquess_of_Comillas", ["cuba", "transatl", "slave"]),
    ("WIKIPEDIA_1835_Julian_Zulueta.html", "https://en.wikipedia.org/wiki/Juli%C3%A1n_Zulueta", ["cuba", "slave", "sugar"]),
]

MAX_BYTES = 12 * 1024 * 1024
results = []
sess = requests.Session()
sess.headers.update(HEADERS)

for fname, url, kw_list in TARGETS:
    rec = {
        "filename": fname,
        "requested_url": url,
        "final_url": url,
        "http_status": None,
        "content_type": "",
        "bytes": 0,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "custodian": "GRA Phase-F Wave 6 (2026-12-30)",
    }
    try:
        r = sess.get(url, timeout=20, allow_redirects=True, stream=True)
        rec["http_status"] = r.status_code
        rec["final_url"] = r.url
        rec["content_type"] = r.headers.get("Content-Type", "").split(";")[0].strip()
        if r.status_code != 200:
            rec["evidentiary_status"] = "CAPTURE_FAILED"
            rec["error"] = f"HTTP {r.status_code}"
        else:
            buf = bytearray()
            too_big = False
            for chunk in r.iter_content(65536):
                buf.extend(chunk)
                if len(buf) > MAX_BYTES:
                    too_big = True
                    break
            rec["bytes"] = len(buf)
            if too_big:
                rec["evidentiary_status"] = "CAPTURE_SKIPPED_OVER_12MB"
            elif len(buf) < 400:
                rec["evidentiary_status"] = "CAPTURE_TOO_SHORT"
            else:
                text_low = buf.decode("utf-8", errors="ignore").lower()
                hits = [k for k in kw_list if k in text_low]
                if not hits:
                    rec["evidentiary_status"] = "CAPTURE_CONTENT_MISMATCH"
                    rec["error"] = f"missing all keywords: {kw_list}"
                else:
                    fp = OUT / fname
                    fp.write_bytes(buf)
                    sha = hashlib.sha256(buf).hexdigest()
                    rec["sha256"] = sha
                    rec["keyword_hits"] = hits
                    rec["evidentiary_status"] = "PUBLIC_CAPTURE_UNAUTHENTICATED"
    except Exception as e:
        rec["evidentiary_status"] = "CAPTURE_FAILED"
        rec["error"] = str(e)[:200]
    (OUT / f"{fname}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8", newline="\n")
    results.append(rec)
    print(f"{rec['evidentiary_status']:30s} HTTP={str(rec['http_status']):>4s} {rec['bytes']:>9d}B  {fname}")

(OUT / "_harvest_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8", newline="\n")
ok = [x for x in results if x["evidentiary_status"] == "PUBLIC_CAPTURE_UNAUTHENTICATED"]
print(f"\nWAVE 6 HARVEST SUMMARY: {len(ok)} OK / {len(results)-len(ok)} FAIL-SKIP / {len(results)} TOTAL | {sum(x['bytes'] for x in ok):,} bytes")
