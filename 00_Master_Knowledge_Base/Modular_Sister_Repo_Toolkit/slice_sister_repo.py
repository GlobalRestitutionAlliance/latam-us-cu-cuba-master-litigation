"""
slice_sister_repo.py — Modular Multi-Power Evidence Slicer & Sister-Repo Exporter.

Reads any GRA master corpus (default: W:\\Legal\\LATIN_AMERICA\\US_CU_CUBA) and tags
EVERY vector across all shards with standardized oppressor_nations ISO-2 codes and
stratum_tags defined in MODULAR_COLONIAL_STRATA_SCHEMA.yaml.

Exports:
  - Master_CrossPower_Strata_Index.csv (all vectors in corpus)
  - exported_packs/<OFFENDER>/ (starter vector YAML, timeline CSV, actor slice CSV,
    REPLICATION_MANIFEST.json, README.md)

Usage:
  python slice_sister_repo.py --all-europe
  python slice_sister_repo.py --offender ES --out ./exported_packs/ES
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import yaml

REPO_DEFAULT = Path(r"W:\Legal\LATIN_AMERICA\US_CU_CUBA")
TOOLKIT_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = TOOLKIT_DIR / "MODULAR_COLONIAL_STRATA_SCHEMA.yaml"

NATION_PATTERNS = {
    "ES": r"\b(spain|spanish|castile|castilian|aragon|seville|c[aá]diz|madrid|habana|habsburg|bourbon|encomienda|vel[aá]zquez|cort[eé]s|zulueta|comillas|banco espa[nñ]ol|meli[aá]|iberostar|barcel[oó]|platt|foraker|treaty of paris|1898|flota|reconcentraci[oó]n|requerimiento|burgos|new laws|casa de contrataci[oó]n|consejo de indias)\b",
    "PT": r"\b(portugal|portuguese|lisbon|madeira|s[aã]o tom[eé]|cape verde|angola|luanda|elmina|alc[aá][cç]ovas|tordesillas|iberian union|macau|torre do tombo|g[oó]mez reinel)\b",
    "VA": r"\b(pope|papal|vatican|holy see|inter caetera|dum diversas|romanus pontifex|sublimis deus|borgia|alexander vi|nicholas v|paul iii|inquisition|jesuit|franciscan|dominican|doctrine of discovery|dicastery)\b",
    "FR": r"\b(france|french|dieppe|nantes|bordeaux|la rochelle|saint-malo|marseille|fleury|le clerc|de sores|tortuga|boucanier|saint-domingue|rys[wv]ick|pyrenees|cateau-cambr[eé]sis|vervins|compagnie|guin[eé]e|bouygues|pernod ricard|accor|paris club|taubira|aranjuez|basel)\b",
    "GB": r"\b(england|english|britain|british|uk|united kingdom|london|liverpool|bristol|glasgow|plymouth|elizabeth i|james i|charles i|charles ii|hawkins|drake|raleigh|gilbert|virginia company|jamestown|roanoke|somers isles|providence island|morgan|myngs|royal african|south sea|utrecht|lloyd'?s|bank of england|barings|rothschild|schr[oö]der|kleinwort|treaty of madrid|1762|vernon|unilever|caricom|lyons.seward|anglo-spanish)\b",
    "NL": r"\b(dutch|netherlands|holland|amsterdam|cura[cç]ao|st\.? eustatius|new amsterdam|new netherland|wic|west india company|piet hein|matanzas|wisselbank|westphalia|m[uü]nster|damen|unilever|sea beggars|eighty years|surinam)\b",
    "DE": r"\b(german|germany|augsburg|fugger|welser|loman|brandenburg|prussia|daimler|mercedes|kempinski|schr[oö]der|holy alliance)\b",
    "IT": r"\b(genoa|genoese|venice|venetian|florence|florentine|italian|columbus|berardi|pinelli|grillo|lomellino|spinola|centurione|antonelli|cabot|bottomry|doria)\b",
    "BE": r"\b(belgium|belgian|antwerp|bruges|flanders|flemish|ab inbev|bucanero|gouvenot)\b",
    "DK": r"\b(danish|denmark|st\.? thomas|charlotte amalie)\b",
    "SE": r"\b(sweden|swedish|st\.? barth[eé]lemy|gustavia|gustav iii)\b",
    "RU": r"\b(russia|russian|soviet|ussr|tsar|alexander i|holy alliance|khrushchev|putin|moscow)\b",
    "CA": r"\b(canada|canadian|sherritt|royal bank of canada|van horne|sunwing|blue diamond)\b",
    "US": r"\b(u\.s\.|united states|american|washington|congress|trump|biden|obama|eisenhower|kennedy|monroe|donroe|ieepa|twea|ofac|southcom|pentagon|cia|fbi|ncsc|scotus|helms-burton|torricelli|tsra|platt|foraker|teller|guant[aá]namo|newport|boston|salem|providence|bristol, ri|philadelphia|baltimore|charleston|savannah|new orleans|virginia|massachusetts|rhode island|connecticut|maryland|carolina|pennsylvania|dewolf|wall street|citibank|national city|chase|j\.?p\.? morgan|united fruit|havemeyer|lockheed|boeing|rtx|northrop|general dynamics|woodward|exxon|chevron|havana docks)\b",
}

STRATUM_PATTERNS = {
    "DISCOVERY_DOCTRINE": r"\b(discovery|papal bull|inter caetera|dum diversas|romanus pontifex|sublimis deus|requerimiento|letters patent|terra nullius|charter)\b",
    "CONQUEST_AND_DISPOSSESSION": r"\b(conquest|massacre|dispossess|expulsi[oó]n|land grant|repartimiento|hacienda|latifundia|annex|coloniz|powhatan|ta[ií]no|hatuey|caonao|guanche)\b",
    "ENCOMIENDA_AND_FORCED_LABOR": r"\b(encomienda|forced labor|indentur|coolie|reducci[oó]n|burgos|new laws|patronato|corv[eé]e|convict|forzados|labor regime|martial law)\b",
    "TRANSATLANTIC_SLAVE_TRADE": r"\b(slave|enslav|african|barracoon|bozal|negrero|amistad|wanderer|lyons.seward|abolition|maroon|middle passage|chattel|pieza de india)\b",
    "ASIENTO_AND_MONOPOLY_CHARTER": r"\b(asiento|monopoly|charter|casa de contrataci[oó]n|consulado|estanco|factor[ií]a|real compa[nñ][ií]a|east india|south sea|royal african|wic|nav[ií]o de permiso|franchise)\b",
    "CORSAIR_PRIVATEER_PIRACY": r"\b(corsair|privateer|pirat|buccaneer|boucanier|letter of marque|sack|raid|ransom|blackbeard|morgan|drake|hawkins|de sores|fleury|le clerc|lafitte|piet hein)\b",
    "BULLION_AND_MINING_EXTRACTION": r"\b(gold|silver|bullion|copper|nickel|iron|mining|mine|el cobre|moa bay|nicaro|flota|treasure fleet|quinto real|placer|manganese)\b",
    "PLANTATION_AND_CASH_CROP": r"\b(sugar|tobacco|coffee|molasses|rum|cotton|timber|rice|staves|trapiche|ingenio|central|cafetal|plantation|banana|monoculture|cash-crop)\b",
    "BANKING_DEBT_AND_FINANCE": r"\b(bank|loan|bond|debt|credit|speyer|morgan|chase|citibank|national city|barings|rothschild|schr[oö]der|kleinwort|fugger|welser|wisselbank|paris club|genoese|florentine|sovereign debt|foreclos|kickback)\b",
    "INSURANCE_AND_MARITIME_RISK": r"\b(insurance|underwrit|lloyd'?s|p&i|bottomry|war-risk|royal exchange|polizza|indemnity)\b",
    "TREATY_CARVE_UP": r"\b(treaty|peace of|tordesillas|alc[aá][cç]ovas|utrecht|westphalia|m[uü]nster|ryswick|pyrenees|madrid|paris|adams-on[ií]s|guadalupe hidalgo|vervins|cateau-cambr[eé]sis|monroe doctrine|donroe|lines of amity|cession)\b",
    "SUBSIDIARY_AND_SUBCONTRACTOR": r"\b(subsidiar|sub-contract|subcontract|affiliate|joint venture|\bjv\b|front|shell|testaferro|sub-tier|parent|consortium|proxy|interlock|holding|double-check)\b",
    "MILITARY_BASE_AND_OCCUPATION": r"\b(fort|morro|la fuerza|shipyard|astillero|garrison|blockade|airstrike|bomb|strike|occupation|guant[aá]namo|gtmo|southcom|f-35|warship|marine|squadron|base|situado)\b",
    "TARIFF_AND_EMBARGO_COERCION": r"\b(tariff|quota|embargo|sanction|ieepa|twea|ofac|hawley-smoot|mckinley|jones-costigan|proclamation 3447|proclamation 6867|14380|14389|14404|part 516|torricelli|helms-burton|tsra|blocking)\b",
    "INFORMATION_AND_PRETEXT": r"\b(propaganda|prospectus|press|hearst|pulitzer|inquisition|censor|de l[oô]me|maine|northwoods|mongoose|jmwave|cia|intelligence|espionage|pretext|donroe|fact sheet)\b",
    "RESISTANCE_AND_ANTI_COLONIAL": r"\b(resist|rebel|revolt|uprising|palenque|cimarr[oó]n|hatuey|guam[aá]|mart[ií]|maceo|g[oó]mez|estenoz|ivonnet|veg[uü]ero|cobrero|repudiat|decoloniz|caricom|self-determination|1514|durban|taubira|apolog)\b",
}


def parse_explicit_tags(desc: str):
    nations, strata = [], []
    m1 = re.search(r"\[OPPRESSOR_NATIONS:\s*([^\]]+)\]", desc)
    if m1:
        nations = [x.strip() for x in m1.group(1).split(",") if x.strip()]
    m2 = re.search(r"\[STRATA:\s*([^\]]+)\]", desc)
    if m2:
        strata = [x.strip() for x in m2.group(1).split(",") if x.strip()]
    return nations, strata


def classify_vector(v: dict):
    desc = v.get("description", "")
    exp_n, exp_s = parse_explicit_tags(desc)
    hay = " ".join([
        str(v.get("vector_name", "")),
        str(v.get("era", "")),
        str(v.get("category", "")),
        desc,
        str(v.get("primary_source", "")),
        str(v.get("bluebook_citation", "")),
    ]).lower()
    if exp_n:
        nations = exp_n
    else:
        nations = [code for code, pat in NATION_PATTERNS.items() if re.search(pat, hay, re.I)]
        if not nations:
            nations = ["US"]
    if exp_s:
        strata = exp_s
    else:
        strata = [st for st, pat in STRATUM_PATTERNS.items() if re.search(pat, hay, re.I)]
        if not strata:
            strata = ["SUBSIDIARY_AND_SUBCONTRACTOR"]
    return sorted(set(nations)), sorted(set(strata))


def parse_year(hd: str) -> int:
    m = re.search(r"\b(1[3-9]\d{2}|20\d{2})\b", str(hd or ""))
    return int(m.group(1)) if m else 9999


def load_corpus(repo: Path):
    sdir = repo / ".antigravity" / "knowledge" / "vector-index"
    vectors = []
    for sp in sorted(sdir.glob("*.yaml")):
        d = yaml.safe_load(sp.read_text(encoding="utf-8"))
        for v in d["vector_index"]["vectors"]:
            vc = dict(v)
            vc["vector_id"] = str(v["vector_id"]).zfill(4)
            vc["_shard"] = sp.name
            nations, strata = classify_vector(vc)
            vc["_nations"] = nations
            vc["_strata"] = strata
            vc["_year"] = parse_year(vc.get("historical_date", ""))
            vectors.append(vc)
    vectors.sort(key=lambda x: (x["_year"], int(x["vector_id"]) if x["vector_id"].isdigit() else 99999))
    return vectors


def export_pack(vectors: list, offender: str, out_dir: Path, schema: dict, repo: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    off_u = offender.upper()
    if off_u == "ALL":
        sel = list(vectors)
    else:
        sel = [v for v in vectors if off_u in v["_nations"] or "MULTI" in v["_nations"]]

    sel_ids = {v["vector_id"] for v in sel}
    clean_vecs = []
    for v in sel:
        clean_vecs.append({
            "vector_id": v["vector_id"],
            "vector_name": v.get("vector_name", ""),
            "historical_date": v.get("historical_date", ""),
            "era": v.get("era", ""),
            "category": v.get("category", ""),
            "oppressor_nations": v["_nations"],
            "stratum_tags": v["_strata"],
            "description": v.get("description", ""),
            "primary_source": v.get("primary_source", ""),
            "bluebook_citation": v.get("bluebook_citation", ""),
            "status": v.get("status", ""),
            "linked_vectors_in_slice": [str(x).zfill(4) for x in (v.get("linked_vectors") or []) if str(x).zfill(4) in sel_ids],
            "source_sha256": v.get("sha256_hash", ""),
        })

    (out_dir / "vectors_pack.yaml").write_text(
        yaml.safe_dump({
            "sister_repo_pack": {
                "offender_iso2": off_u,
                "planned_repo_slug": f"latam-{off_u.lower()}-cu-cuba-master-litigation",
                "source_corpus": str(repo),
                "generated_utc": datetime.now(timezone.utc).isoformat(),
                "total_vectors_in_slice": len(clean_vecs),
                "year_span": [min((v["_year"] for v in sel if v["_year"] < 9999), default=None),
                              max((v["_year"] for v in sel if v["_year"] < 9999), default=None)],
                "vectors": clean_vecs,
            }
        }, sort_keys=False, allow_unicode=True, width=10000),
        encoding="utf-8", newline="\n"
    )

    with (out_dir / "timeline_slice.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "vector_id", "historical_date", "vector_name", "oppressor_nations", "stratum_tags", "era", "status", "source_shard"])
        for v in sel:
            w.writerow([v["_year"], v["vector_id"], v.get("historical_date", ""), v.get("vector_name", ""),
                        ";".join(v["_nations"]), ";".join(v["_strata"]), v.get("era", ""), v.get("status", ""), v["_shard"]])

    # Filter Actor Matrix if present
    mat_path = repo / "00_Master_Knowledge_Base" / "Master_Actor_Node_Matrix.yaml"
    actor_count = 0
    if mat_path.exists():
        mat = yaml.safe_load(mat_path.read_text(encoding="utf-8"))
        with (out_dir / "actor_matrix_slice.csv").open("w", encoding="utf-8", newline="\n") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["entity", "category", "traceability_tier", "slice_vector_count", "slice_vector_ids", "first_year", "last_year"])
            for e in mat["actor_node_matrix"]["entities"]:
                ev = [str(x).zfill(4) for x in (e.get("vector_ids") or []) if str(x).zfill(4) in sel_ids]
                if ev:
                    actor_count += 1
                    w.writerow([e["entity"], e.get("category", ""), e.get("traceability_tier", 1),
                                len(ev), ";".join(ev), e.get("first_year", ""), e.get("last_year", "")])

    stratum_cnt = Counter(st for v in sel for st in v["_strata"])
    info = schema["oppressor_nations"].get(off_u, {"label": off_u, "key_archives": []})
    yrs = [v["_year"] for v in sel if v["_year"] < 9999]
    manifest = {
        "offender_iso2": off_u,
        "label": info.get("label", off_u),
        "planned_slug": f"latam-{off_u.lower()}-cu-cuba-master-litigation",
        "key_archives": info.get("key_archives", []),
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "vector_count": len(sel),
        "actor_count": actor_count,
        "year_span": [min(yrs) if yrs else None, max(yrs) if yrs else None],
        "strata_counts": dict(sorted(stratum_cnt.items(), key=lambda x: -x[1])),
        "files_sha256": {
            fn: hashlib.sha256((out_dir / fn).read_bytes()).hexdigest()
            for fn in ["vectors_pack.yaml", "timeline_slice.csv", "actor_matrix_slice.csv"]
            if (out_dir / fn).exists()
        },
    }
    (out_dir / "REPLICATION_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8", newline="\n")

    md = [
        f"# Starter Pack — `{manifest['planned_slug']}`",
        "",
        f"**Target Power:** {manifest['label']} (`{off_u}`)  ",
        f"**Slice Vectors:** **{len(sel)}** · **Matched Entities:** **{actor_count}** · **Year Span:** `{manifest['year_span'][0]}–{manifest['year_span'][1]}`",
        f"**Key Primary Archives:** {', '.join(manifest['key_archives']) or 'See schema'}",
        "",
        "> Research & drafting starter slice only. Generated automatically from the Cuba master corpus (`US_CU_CUBA`) for volunteer researchers and counsel review.",
        "",
        "## Strata Distribution",
        "",
        "| Stratum | Vectors |",
        "| :--- | ---: |",
    ] + [f"| `{k}` | {c} |" for k, c in sorted(stratum_cnt.items(), key=lambda x: -x[1])]
    (out_dir / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(REPO_DEFAULT))
    ap.add_argument("--offender", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--all-europe", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo)
    schema = yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8"))
    vectors = load_corpus(repo)

    # Always refresh full Master_CrossPower_Strata_Index.csv
    idx_csv = TOOLKIT_DIR / "Master_CrossPower_Strata_Index.csv"
    n_cnt, s_cnt = Counter(), Counter()
    with idx_csv.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "vector_id", "historical_date", "oppressor_nations", "stratum_tags", "era", "status", "vector_name"])
        for v in vectors:
            for n in v["_nations"]: n_cnt[n] += 1
            for s in v["_strata"]: s_cnt[s] += 1
            w.writerow([v["_year"], v["vector_id"], v.get("historical_date", ""),
                        ";".join(v["_nations"]), ";".join(v["_strata"]),
                        v.get("era", ""), v.get("status", ""), v.get("vector_name", "")])
    print(f"Indexed {len(vectors)} vectors -> {idx_csv.name}")
    print("Top nations:", dict(n_cnt.most_common(12)))
    print("Top strata:", dict(s_cnt.most_common(16)))

    packs_root = TOOLKIT_DIR / "exported_packs"
    if args.all_europe:
        summary = []
        for code in ["ES", "GB", "FR", "NL", "PT", "VA", "DE", "IT", "BE", "DK", "SE"]:
            m = export_pack(vectors, code, packs_root / code, schema, repo)
            summary.append(m)
            print(f"  EXPORTED {code:3s} -> {m['vector_count']:4d} vectors | {m['actor_count']:4d} actors | span {m['year_span'][0]}-{m['year_span'][1]}")
        (packs_root / "_EXPORT_SUMMARY.json").write_text(json.dumps(summary, indent=2), encoding="utf-8", newline="\n")
    elif args.offender:
        out_dir = Path(args.out) if args.out else (packs_root / args.offender.upper())
        m = export_pack(vectors, args.offender, out_dir, schema, repo)
        print(f"EXPORTED {m['offender_iso2']} -> {m['vector_count']} vectors | {m['actor_count']} actors -> {out_dir}")


if __name__ == "__main__":
    main()
