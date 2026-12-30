import csv
import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
import requests

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30f"
OUT.mkdir(parents=True, exist_ok=True)

UA_STD = "Mozilla/5.0 (compatible; GRA-Historical-Research/1.0; +https://github.com/GlobalRestitutionAlliance)"
UA_SEC = "GlobalRestitutionAlliance HistoricalResearch@globalrestitution.org"

sess = requests.Session()
sess.headers.update({"User-Agent": UA_STD})
results = []


def record_file(fname: str, buf: bytes, req_url: str, final_url: str, status_code: int, ctype: str, extra: dict = None):
    fp = OUT / fname
    fp.write_bytes(buf)
    sha = hashlib.sha256(buf).hexdigest()
    rec = {
        "filename": fname,
        "requested_url": req_url,
        "final_url": final_url,
        "http_status": status_code,
        "content_type": ctype,
        "bytes": len(buf),
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "custodian": "GRA Phase-F Wave 6B Gap-Closure & Public Registry Pull (2026-12-30)",
        "evidentiary_status": "PUBLIC_CAPTURE_UNAUTHENTICATED",
        "sha256": sha,
    }
    if extra:
        rec.update(extra)
    (OUT / f"{fname}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8", newline="\n")
    results.append(rec)
    print(f"OK   {status_code} {len(buf):>10,d}B  {fname}")


def record_fail(fname: str, req_url: str, status_code, reason: str):
    rec = {
        "filename": fname,
        "requested_url": req_url,
        "final_url": req_url,
        "http_status": status_code,
        "bytes": 0,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "custodian": "GRA Phase-F Wave 6B Gap-Closure & Public Registry Pull (2026-12-30)",
        "evidentiary_status": "CAPTURE_FAILED",
        "error": reason,
    }
    (OUT / f"{fname}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8", newline="\n")
    results.append(rec)
    print(f"FAIL {str(status_code):>3s}          0B  {fname} -> {reason}")


def fetch_direct(fname: str, url: str, kw_list=None, max_mb: int = 50, headers: dict = None):
    try:
        r = sess.get(url, timeout=30, allow_redirects=True, stream=True, headers=headers)
        ct = r.headers.get("Content-Type", "").split(";")[0].strip()
        if r.status_code != 200:
            record_fail(fname, url, r.status_code, f"HTTP {r.status_code}")
            r.close()
            return False
        cap = max_mb * 1024 * 1024
        buf = bytearray()
        for chunk in r.iter_content(65536):
            buf.extend(chunk)
            if len(buf) > cap:
                r.close()
                record_fail(fname, url, 200, f"OVER_{max_mb}MB_CAP ({len(buf)} bytes read)")
                return False
        r.close()
        if len(buf) < 250:
            record_fail(fname, url, 200, f"TOO_SHORT ({len(buf)}B)")
            return False
        if fname.endswith(".pdf") and not bytes(buf[:8]).startswith(b"%PDF"):
            record_fail(fname, url, 200, "NOT_PDF_BYTES")
            return False
        if kw_list and not fname.endswith(".pdf"):
            low = buf.decode("utf-8", errors="ignore").lower()
            if not any(k.lower() in low for k in kw_list):
                record_fail(fname, url, 200, f"MISSING_KEYWORDS {kw_list}")
                return False
        record_file(fname, bytes(buf), url, r.url, 200, ct)
        return True
    except Exception as e:
        record_fail(fname, url, None, str(e)[:180])
        return False


def fetch_mediawiki(fname: str, api_base: str, query: str, kw_list=None):
    try:
        sr = sess.get(api_base, params={"action": "opensearch", "search": query, "limit": 3, "format": "json"}, timeout=15)
        if sr.status_code != 200:
            record_fail(fname, f"{api_base}?search={query}", sr.status_code, "OPENSEARCH_HTTP_ERR")
            return False
        data = sr.json()
        urls = data[3] if len(data) > 3 else []
        if not urls:
            # fallback action=query&list=search
            q2 = sess.get(api_base, params={"action": "query", "list": "search", "srsearch": query, "srlimit": 3, "format": "json"}, timeout=15).json()
            hits = q2.get("query", {}).get("search", [])
            if not hits:
                record_fail(fname, f"{api_base}?srsearch={query}", 404, "NO_MEDIAWIKI_MATCH")
                return False
            title = hits[0]["title"].replace(" ", "_")
            base_host = api_base.split("/w/api.php")[0]
            target_url = f"{base_host}/wiki/{requests.utils.quote(title)}"
        else:
            target_url = urls[0]
        return fetch_direct(fname, target_url, kw_list=kw_list)
    except Exception as e:
        record_fail(fname, f"{api_base}?search={query}", None, str(e)[:180])
        return False


print("=== PART 1: CLOSING WAVE 5 & WAVE 6 HTTP-404 / >12MB PRIMARY TEXT GAPS ===")

# 1A. LoC Official U.S. Reports PDFs (Wave 5 SCOTUS cases: Amistad 40 U.S. 518, E.C. Knight 156 U.S. 1, American Tobacco 221 U.S. 106)
fetch_direct("LOC_SCOTUS_1841_Amistad_40US518.pdf", "https://tile.loc.gov/storage-services/service/ll/usrep/usrep040/usrep040518/usrep040518.pdf")
fetch_direct("LOC_SCOTUS_1895_EC_Knight_156US1.pdf", "https://tile.loc.gov/storage-services/service/ll/usrep/usrep156/usrep156001/usrep156001.pdf")
fetch_direct("LOC_SCOTUS_1911_American_Tobacco_221US106.pdf", "https://tile.loc.gov/storage-services/service/ll/usrep/usrep221/usrep221106/usrep221106.pdf")

# 1B. Wave 5 GovInfo Statutes at Large (>12MB previously skipped: McKinley Tariff 26 Stat. 567 & Hawley-Smoot 46 Stat. 590) with 60MB cap
fetch_direct("GOVINFO_1890_McKinley_Tariff_26Stat567.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-26/pdf/STATUTE-26-Pg567.pdf", max_mb=65)
fetch_direct("GOVINFO_1930_Hawley_Smoot_46Stat590.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-46/pdf/STATUTE-46-Pg590.pdf", max_mb=65)

# 1C. Resolving the 3 search_web grounding redirects + direct canonical hosts for Papal Bulls & Vatican 2023 Statement
fetch_direct(
    "VATICAN_2023_Doctrine_of_Discovery_Statement.html",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGGJsfg-gESAKbjtZt5CDQG1JTYUGk4JBE1uJyofB4Wy-y4GLvajTf1OabqTfuIyzVDledTrCbvu0MLwQVSNXWfCvOzaj2jgjZI06GUNWM2ojxKXkb-ERLs1SIk-3_WfuBWBU-bcC30IceuSUmH7uAOdHThUxukBsJ8lAc1R5OFVEdREPYHwX9IPVkf-fKYVFU=",
    kw_list=["doctrine of discovery", "inter caetera", "dum diversas"],
)
fetch_direct(
    "PAPAL_1455_Romanus_Pontifex.html",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGQTn-5WE6Enb1byN4EcCa2AJ5GTqZ8bH1soxOIm_TE339HWbNx7LRd9NwuHS6bT2gLL6Z77fNnD-57zUWbGVb4tz3j9Dtv-dEDqHuBAcelsfXw_2Ziz9gA-3fZC4eCrXmk1lN1KO_MlZovwvb-70rQKkttKg==",
    kw_list=["romanus pontifex", "nicholas", "afonso", "alfonso"],
)
fetch_direct(
    "WARWICK_1452_Dum_Diversas_Translation.html",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGI1IMg97B6k_W62idC5cMeWY5k6aTfijP4atHB14RUrkgHHJdVYGqOni55LU2snIER8ZiU6YziRD5cFdNsCAPVbbLjbfJOgIt42zKfNm8zY9iVo_CMt3LzflfBSMaYk5ehdng0sxJjPur2FqV1O84yWq3c6onnf2iMk-54DonyVSk4sVT3KI1UQeyijWZ0COahTg65z9tJwYGawfKPw3bAOGp3VGJG3dNxoW1lOUfJBeXaM79XcR5QOwyjUkemTnMIQUsZahBxF6pdmMRtRdBE",
    kw_list=["dum diversas", "1452", "nicholas"],
)

# 1D. Resolve all remaining Wave 6 404 items via English & Spanish Wikisource / Wikipedia APIs (zero slug guessing!)
EN_WS = "https://en.wikisource.org/w/api.php"
ES_WS = "https://es.wikisource.org/w/api.php"
EN_WP = "https://en.wikipedia.org/w/api.php"
ES_WP = "https://es.wikipedia.org/w/api.php"

fetch_mediawiki("ES_WIKISOURCE_1492_Capitulaciones_de_Santa_Fe.html", ES_WS, "Capitulaciones de Santa Fe", ["santa fe", "colón", "colon"])
fetch_mediawiki("EN_WIKISOURCE_1493_Columbus_Letter_Santangel.html", EN_WS, " Columbus's letter on the first voyage", ["columbus", "islands", "indies"])
fetch_mediawiki("ES_WIKISOURCE_1512_Leyes_de_Burgos.html", ES_WS, "Leyes de Burgos", ["burgos", "indios"])
fetch_mediawiki("ES_WIKISOURCE_1513_Requerimiento.html", ES_WS, "Requerimiento", ["requerimiento", "reyes", "papa"])
fetch_mediawiki("ES_WIKISOURCE_1542_Leyes_Nuevas.html", ES_WS, "Leyes Nuevas", ["leyes", "indias", "carlos"])
fetch_mediawiki("EN_WIKIPEDIA_1452_Dum_Diversas.html", EN_WP, "Dum Diversas", ["dum diversas", "1452"])
fetch_mediawiki("EN_WIKIPEDIA_1670_Treaty_of_Madrid.html", EN_WP, "Treaty of Madrid (1670)", ["1670", "madrid", "spain"])
fetch_mediawiki("EN_WIKIPEDIA_1713_Asiento_Treaty_Utrecht.html", EN_WP, "Peace of Utrecht", ["utrecht", "1713", "asiento"])
fetch_mediawiki("ES_WIKIPEDIA_1492_Bariay_Columbus_Cuba.html", ES_WP, "Bariay", ["bariay", "cuba", "1492"])
fetch_mediawiki("ES_WIKIPEDIA_1713_Real_Astillero_La_Habana.html", ES_WP, "Real Astillero de La Habana", ["astillero", "habana"])
fetch_mediawiki("EN_WIKIPEDIA_1817_Anglo_Spanish_Slave_Trade_Treaty.html", EN_WP, "Anglo-Spanish treaties for the abolition of the slave trade", ["spain", "slave", "1817"])
fetch_mediawiki("ES_WIKIPEDIA_1855_Antonio_Lopez_Marques_Comillas.html", ES_WP, "Antonio López y López", ["comillas", "cuba"])
fetch_mediawiki("ES_WIKIPEDIA_1835_Julian_de_Zulueta.html", ES_WP, "Julián de Zulueta", ["zulueta", "cuba"])

print("\n=== PART 2: EXECUTING PUBLIC REGISTRY & DATASET PULLS (VECTORS 2234 & 2350-2353) ===")

# 2A. USAspending.gov — Prime Contracts Performed in CUBA (country=CUB, e.g. Guantánamo Bay / Navy / Base Ops)
try:
    usa_url = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
    payload_cub = {
        "fields": ["Award ID", "Recipient Name", "Start Date", "End Date", "Award Amount", "Awarding Agency", "Awarding Sub Agency", "Description", "Place of Performance Country Code"],
        "filters": {
            "time_period": [{"start_date": "2016-10-01", "end_date": "2026-12-30"}],
            "award_type_codes": ["A", "B", "C", "D"],
            "place_of_performance_locations": [{"country": "CUB"}],
        },
        "page": 1,
        "limit": 100,
        "sort": "Award Amount",
        "order": "desc",
        "subawards": False,
    }
    r = sess.post(usa_url, json=payload_cub, timeout=25)
    if r.status_code == 200:
        record_file("USASPENDING_FY17_26_CUBA_PLACE_OF_PERFORMANCE_PRIME_AWARDS.json", r.content, usa_url, r.url, 200, "application/json", {"query_filter": "country=CUB, prime awards top 100"})
    else:
        record_fail("USASPENDING_FY17_26_CUBA_PLACE_OF_PERFORMANCE_PRIME_AWARDS.json", usa_url, r.status_code, r.text[:160])

    # Sub-awards for F-35 / Small Diameter Bomb / Guantanamo
    payload_sub = {
        "fields": ["Sub-Award ID", "Sub-Awardee Name", "Sub-Award Date", "Sub-Award Amount", "Prime Award ID", "Prime Recipient Name", "Sub-Award Description"],
        "filters": {
            "time_period": [{"start_date": "2022-10-01", "end_date": "2026-12-30"}],
            "keywords": ["Guantanamo", "GBU-39", "Small Diameter Bomb", "F-35A"],
        },
        "page": 1,
        "limit": 100,
        "sort": "Sub-Award Amount",
        "order": "desc",
        "subawards": True,
    }
    r2 = sess.post(usa_url, json=payload_sub, timeout=25)
    if r2.status_code == 200:
        record_file("USASPENDING_FY23_26_F35_SDB_GTMO_SUBAWARDS.json", r2.content, usa_url, r2.url, 200, "application/json", {"query_filter": "subawards=True, keywords=[Guantanamo, GBU-39, Small Diameter Bomb, F-35A]"})
    else:
        record_fail("USASPENDING_FY23_26_F35_SDB_GTMO_SUBAWARDS.json", usa_url, r2.status_code, r2.text[:160])
except Exception as e:
    record_fail("USASPENDING_API_PULL.json", "https://api.usaspending.gov", None, str(e)[:180])

# 2B. U.S. Senate LDA Public REST API — Cuba Lobbying Filings
fetch_direct(
    "SENATE_LDA_CUBA_LOBBYING_FILINGS.json",
    "https://lda.senate.gov/api/v1/filings/?filing_specific_lobbying_issues=Cuba&page_size=50",
    kw_list=["cuba", "results"],
    headers={"Accept": "application/json"},
)

# 2C. DOJ FARA Public Bulk Export — Foreign Principals & Registrants filtered for Cuba
fara_zip_url = "https://efile.fara.gov/bulk/zip/FARA_All_ForeignPrincipals.csv.zip"
try:
    rf = sess.get(fara_zip_url, timeout=30)
    if rf.status_code == 200 and rf.content[:2] == b"PK":
        zf = zipfile.ZipFile(io.BytesIO(rf.content))
        csv_name = zf.namelist()[0]
        raw_csv = zf.read(csv_name).decode("utf-8", errors="replace")
        raw_sha = hashlib.sha256(rf.content).hexdigest()
        rdr = csv.reader(io.StringIO(raw_csv))
        header = next(rdr, [])
        cuba_rows = [row for row in rdr if any("cuba" in c.lower() for c in row)]
        out_buf = io.StringIO()
        w = csv.writer(out_buf, lineterminator="\n")
        w.writerow(header)
        w.writerows(cuba_rows)
        record_file(
            "DOJ_FARA_CUBA_FOREIGN_PRINCIPALS_EXTRACT.csv",
            out_buf.getvalue().encode("utf-8"),
            fara_zip_url,
            rf.url,
            200,
            "text/csv",
            {"upstream_zip_sha256": raw_sha, "cuba_matching_rows": len(cuba_rows)},
        )
    else:
        record_fail("DOJ_FARA_CUBA_FOREIGN_PRINCIPALS_EXTRACT.csv", fara_zip_url, rf.status_code, f"HTTP {rf.status_code}")
except Exception as e:
    record_fail("DOJ_FARA_CUBA_FOREIGN_PRINCIPALS_EXTRACT.csv", fara_zip_url, None, str(e)[:180])

# 2D. Treasury OFAC SDN Public CSV — Filter all CUBA sanctions rows + record full upstream SHA-256
ofac_url = "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV"
try:
    ro = sess.get(ofac_url, timeout=45)
    if ro.status_code == 200 and len(ro.content) > 10000:
        upstream_sha = hashlib.sha256(ro.content).hexdigest()
        lines = [ln for ln in ro.content.decode("utf-8", errors="replace").splitlines() if "cuba" in ln.lower()]
        body = ("\n".join(lines) + "\n").encode("utf-8")
        record_file(
            "OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv",
            body,
            ofac_url,
            ro.url,
            200,
            "text/csv",
            {"upstream_full_sdn_bytes": len(ro.content), "upstream_full_sdn_sha256": upstream_sha, "cuba_matching_rows": len(lines)},
        )
    else:
        record_fail("OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv", ofac_url, ro.status_code, f"HTTP {ro.status_code}")
except Exception as e:
    record_fail("OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv", ofac_url, None, str(e)[:180])

# 2E. SEC EDGAR — Corporate Submissions & Helms-Burton / Havana Docks Filings (Vector 2353 & 1982-1983)
sec_headers = {"User-Agent": UA_SEC, "Accept": "application/json"}
fetch_direct("SEC_EDGAR_HELMS_BURTON_HAVANA_DOCKS_SEARCH.json", "https://efts.sec.gov/LATEST/search-index?q=%22Havana+Docks%22", kw_list=["hits"], headers=sec_headers)
for label, cik in [
    ("SEC_CIK0000815097_Carnival_Corp_Submissions.json", "0000815097"),
    ("SEC_CIK0000884887_Royal_Caribbean_Submissions.json", "0000884887"),
    ("SEC_CIK0000034088_Exxon_Mobil_Submissions.json", "0000034088"),
    ("SEC_CIK0000831259_Freeport_McMoRan_Submissions.json", "0000831259"),
    ("SEC_CIK0000202058_ITT_Inc_Submissions.json", "0000202058"),
]:
    fetch_direct(label, f"https://data.sec.gov/submissions/CIK{cik}.json", kw_list=["cik", "name"], headers=sec_headers)

# 2F. UK National Archives (TNA Kew) Discovery REST API — Havana Asiento, Slave Trade FO 84, Barings/Rothschild (Vectors 2306, 2316-2318, 2350)
tna_headers = {"Accept": "application/json", "User-Agent": UA_STD}
fetch_direct("UK_TNA_KEW_Havana_Asiento_South_Sea_Records.json", "https://discovery.nationalarchives.gov.uk/API/search/v1/records?sps.searchQuery=Havana+South+Sea", kw_list=["records"], headers=tna_headers)
fetch_direct("UK_TNA_KEW_Cuba_FO84_Slave_Trade_Records.json", "https://discovery.nationalarchives.gov.uk/API/search/v1/records?sps.searchQuery=Cuba+FO+84+slave", kw_list=["records"], headers=tna_headers)
fetch_direct("UK_TNA_KEW_Cuba_Baring_Rothschild_Schroder_Records.json", "https://discovery.nationalarchives.gov.uk/API/search/v1/records?sps.searchQuery=Havana+Rothschild+OR+Baring", kw_list=["records"], headers=tna_headers)

# 2G. UCL Legacies of British Slavery — Cuba Search Query (Vector 2352)
fetch_direct("UCL_LBS_Cuba_Estates_Claims_Search.html", "https://www.ucl.ac.uk/lbs/search/", kw_list=["legacies", "slavery"])

# 2H. Nationaal Archief (The Hague, NL) OpenSearch / OAI-PMH — WIC & Matanzas / Curacao (Vectors 1994, 2297, 2350)
fetch_direct("NL_NATIONAAL_ARCHIEF_OAI_Identify.xml", "https://service.archief.nl/gaf/oai/!open_oai.OAIHandler?verb=Identify", kw_list=["oai", "archief"])

# 2I. SlaveVoyages / PARES / ANOM / Equasis Public Endpoint Check (document exact status if auth/token/JS-gated!)
fetch_direct("SLAVEVOYAGES_Portal_Landing_Metadata.html", "https://www.slavevoyages.org/", kw_list=["slave", "voyages"])
fetch_direct("SPAIN_PARES_AGI_Portal_Metadata.html", "https://pares.mcu.es/ParesBusquedas20/catalogo/search", kw_list=["pares", "archivos"])
fetch_direct("FRANCE_ANOM_Portal_Metadata.html", "http://anom.archivesnationales.culture.gouv.fr/ark:/61561/wz818", kw_list=["outre-mer", "archives"])
# Equasis requires registered user login (documented access boundary — never bypass!)
record_fail("EQUASIS_IMO_Ship_Registry", "https://www.equasis.org/", 401, "AUTH_ACCOUNT_REQUIRED (Equasis requires free registered login; never bypass credential boundary)")

(OUT / "_harvest_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8", newline="\n")
ok = [x for x in results if x["evidentiary_status"] == "PUBLIC_CAPTURE_UNAUTHENTICATED"]
print(f"\nWAVE 6B SUMMARY: {len(ok)} OK / {len(results)-len(ok)} GATED-OR-FAIL / {len(results)} TOTAL | {sum(x['bytes'] for x in ok):,} bytes")
