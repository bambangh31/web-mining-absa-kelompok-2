"""Ekspansi dataset berlabel ABSA dari pool `silver` (31.185 ulasan) tanpa mengubah split v1.

Alur kerja untuk memperbanyak data review berlabel (mis. 650 -> 1.800 ulasan):
  1. Ambil sampel baru deterministik dari `silver` tanpa menyentuh split lama:
       python src/expand_dataset.py sample --add-train 800 --add-val 200
  2. Jalankan pra-label LLM hanya pada 1.000 ulasan baru (Gemini API atau Ollama lokal):
       python src/expand_dataset.py label --backend gemini --batch-size 30
       # atau lokal gratis tanpa kuota:
       python src/expand_dataset.py label --backend ollama --model qwen3.5:4b --batch-size 5
  3. Buat lembar verifikasi Excel dua langkah untuk 4 anggota (250 ulasan/anggota)
     serta lembar uji manual buta untuk sisa 150 ulasan `gold_test`:
       python src/expand_dataset.py prepare-verify
  4. Setelah seluruh lembar verifikasi diisi, gabungkan dengan `verified.csv` lama (500 -> 1.500):
       python src/expand_dataset.py merge

Split lama (`data/annotations/split.csv`) dan label lama (`data/annotations/verified.csv`)
tidak pernah ditimpa.
"""

import argparse
import csv
import hashlib
import json
import random
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.absa_schema import ASPECT_TITLES, ASPECTS, LABEL_NAMES, NONE, label_from_name, validate_labels  # noqa: E402
from src.annotation import MEMBERS  # noqa: E402

DEFAULT_SPLIT_V1 = Path("data/annotations/split.csv")
DEFAULT_CLEAN = Path("data/processed/reviews_clean.csv")
DEFAULT_RAW = Path("data/raw/com.telkom.tracencare_reviews.csv")
DEFAULT_VERIFIED_V1 = Path("data/annotations/verified.csv")
DEFAULT_GOLD_V1 = Path("data/annotations/final_v1/gold.csv")
DEFAULT_OUT_DIR = Path("data/annotations/expansion_v2")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def cmd_sample(args):
    out_dir = Path(args.out_dir)
    split_v2_path = out_dir / "split_v2.csv"
    if split_v2_path.exists() and not args.overwrite:
        raise SystemExit(f"{split_v2_path} sudah ada. Gunakan --overwrite atau --out-dir baru.")

    split_rows = read_csv(Path(args.split_v1))
    gold_v1_ids = {r["reviewId"] for r in read_csv(Path(args.gold_v1))} if Path(args.gold_v1).exists() else set()

    silver_ids = sorted(r["reviewId"] for r in split_rows if r["split"] == "silver")
    need = args.add_train + args.add_val
    if need > len(silver_ids):
        raise SystemExit(f"Diminta {need} ulasan baru, tetapi silver hanya punya {len(silver_ids)}.")

    rng = random.Random(args.seed)
    rng.shuffle(silver_ids)
    new_train = set(silver_ids[: args.add_train])
    new_val = set(silver_ids[args.add_train : need])

    updated_rows = []
    new_train_val_rows = []
    remaining_test_rows = []

    for r in split_rows:
        rid = r["reviewId"]
        sp = r["split"]
        if rid in new_train:
            new_sp = "gold_train"
            new_train_val_rows.append({"reviewId": rid, "split": new_sp})
        elif rid in new_val:
            new_sp = "gold_val"
            new_train_val_rows.append({"reviewId": rid, "split": new_sp})
        else:
            new_sp = sp
            if sp == "gold_test" and rid not in gold_v1_ids:
                remaining_test_rows.append({"reviewId": rid, "split": "gold_test"})
        updated_rows.append({"reviewId": rid, "split": new_sp})

    counts = Counter(r["split"] for r in updated_rows)
    write_csv(split_v2_path, ["reviewId", "split"], updated_rows)
    write_csv(out_dir / "new_train_val_ids.csv", ["reviewId", "split"], new_train_val_rows)
    write_csv(out_dir / "remaining_test_ids.csv", ["reviewId", "split"], remaining_test_rows)

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "source_split_v1": str(args.split_v1),
        "source_split_v1_sha256": sha256_file(Path(args.split_v1)),
        "split_v2_sha256": sha256_file(split_v2_path),
        "added_train": args.add_train,
        "added_val": args.add_val,
        "remaining_unlabelled_test": len(remaining_test_rows),
        "counts_v2": dict(counts),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Split v2 tersimpan di {split_v2_path}")
    print("Distribusi v2:", dict(counts))
    print(f"ID baru untuk LLM + verifikasi: {len(new_train_val_rows)} ({out_dir / 'new_train_val_ids.csv'})")
    print(f"Sisa ID uji manual (buta LLM): {len(remaining_test_rows)} ({out_dir / 'remaining_test_ids.csv'})")


def cmd_label(args):
    """Jalankan pra-label LLM hanya pada `new_train_val_ids.csv` memakai `src/llm_label.py`."""
    from src import llm_label

    out_dir = Path(args.out_dir)
    ids_path = out_dir / "new_train_val_ids.csv"
    if not ids_path.exists():
        raise SystemExit(f"Belum ada {ids_path}. Jalankan `sample` terlebih dahulu.")

    new_ids = [r["reviewId"] for r in read_csv(ids_path)]
    clean_map = llm_label.read_clean(Path(args.clean))
    raw_map = {r["reviewId"]: r for r in read_csv(Path(args.raw))}
    items = [(rid, clean_map[rid]["text_llm"]) for rid in new_ids if rid in clean_map]
    originals = {rid: raw_map[rid]["content"] for rid, _ in items if rid in raw_map}

    llm_label.load_env()
    run_dir = out_dir / "llm_runs" / f"{args.backend}_{llm_label.safe_name(args.model)}"
    results = llm_label.label_reviews(
        items=items,
        originals=originals,
        backend=args.backend,
        model=args.model,
        run_dir=run_dir,
        batch_size=args.batch_size,
        temperature=0.0,
    )

    llm_rows = []
    mention_rows = []
    for rid, _ in items:
        cleaned, _issues = llm_label.clean_mentions(rid, results[rid], originals.get(rid, ""))
        agg = llm_label.aggregate_mentions([(m["aspek"], m["label"]) for m in cleaned])
        row = {
            "reviewId": rid,
            "model": args.model,
            "prompt_version": llm_label.PROMPT_VERSION,
        }
        for a in ASPECTS:
            row[a] = agg[a]
        llm_rows.append(row)
        for m in cleaned:
            mention_rows.append({
                "reviewId": rid,
                "aspek": m["aspek"],
                "kata": m.get("kata", ""),
                "label": m["label"],
                "bukti": m.get("bukti", ""),
            })

    llm_csv = out_dir / "llm_new_train_val.csv"
    mentions_csv = out_dir / "llm_new_mentions.csv"
    write_csv(llm_csv, ["reviewId", "model", "prompt_version", *ASPECTS], llm_rows)
    write_csv(mentions_csv, ["reviewId", "aspek", "kata", "label", "bukti"], mention_rows)
    print(f"Selesai! {len(llm_rows)} pra-label LLM baru tersimpan di {llm_csv}")


def cmd_prepare_verify(args):
    """Buat lembar Excel verifikasi dua langkah (4 anggota) & lembar uji manual sisa 150 ulasan."""
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.datavalidation import DataValidation

    out_dir = Path(args.out_dir)
    llm_csv = out_dir / "llm_new_train_val.csv"
    ids_csv = out_dir / "new_train_val_ids.csv"
    if not llm_csv.exists():
        raise SystemExit(f"Belum ada {llm_csv}. Jalankan `label` terlebih dahulu.")

    llm_map = {r["reviewId"]: r for r in read_csv(llm_csv)}
    split_map = {r["reviewId"]: r["split"] for r in read_csv(ids_csv)}
    raw_map = {r["reviewId"]: r for r in read_csv(Path(args.raw))}

    mentions_csv = out_dir / "llm_new_mentions.csv"
    ev_map = {}
    if mentions_csv.exists():
        for m in read_csv(mentions_csv):
            ev_map.setdefault(m["reviewId"], []).append(
                f"{m['aspek'].replace('_', ' ')}: {m['label']} ({m['bukti'] or m['kata']})"
            )

    train_ids = sorted(rid for rid, sp in split_map.items() if sp == "gold_train" and rid in llm_map)
    val_ids = sorted(rid for rid, sp in split_map.items() if sp == "gold_val" and rid in llm_map)

    ver_dir = out_dir / "verifikasi_xlsx"
    ver_dir.mkdir(parents=True, exist_ok=True)

    thin = Side(style="thin")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    bold = Font(name="Arial", size=10, bold=True)
    normal = Font(name="Arial", size=10)
    wrap = Alignment(wrap_text=True, vertical="top")
    shade = PatternFill("solid", fgColor="F2F2F2")

    n_mem = len(MEMBERS)
    for idx, member in enumerate(MEMBERS):
        m_train = train_ids[idx::n_mem]
        m_val = val_ids[idx::n_mem]
        m_ids = m_train + m_val

        wb = openpyxl.Workbook()
        info = wb.active
        info.title = "Info"
        sample_row = llm_map[m_ids[0]] if m_ids else {}
        for r_i, (k, v) in enumerate([
            ("Pemeriksa", member),
            ("Model LLM", sample_row.get("model", "")),
            ("Versi prompt", sample_row.get("prompt_version", "v1")),
            ("Jumlah ulasan", f"{len(m_ids)} ({len(m_train)} latih, {len(m_val)} validasi)"),
            ("Mulai", ""),
            ("Selesai", ""),
            ("Cara isi", "Baca komentar. Isi Cek = setuju atau salah. Bila salah, isi Pengganti. Catat jam Mulai & Selesai."),
        ], start=1):
            info.cell(r_i, 1, k).font = bold
            info.cell(r_i, 2, v).font = normal
            info.cell(r_i, 2).alignment = wrap
        info.column_dimensions["A"].width = 16
        info.column_dimensions["B"].width = 76

        ws = wb.create_sheet("Verifikasi")
        header = ["No", "reviewId", "Bagian", "Komentar", "Ringkasan LLM"]
        for a in ASPECTS:
            header += [f"{ASPECT_TITLES[a]} LLM", f"{ASPECT_TITLES[a]} Cek", f"{ASPECT_TITLES[a]} Pengganti"]
        header.append("Catatan")
        for c, title in enumerate(header, start=1):
            cell = ws.cell(1, c, title)
            cell.font, cell.border = bold, border
            cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")

        check_dv = DataValidation(type="list", formula1='"setuju,salah"', allow_blank=True)
        label_dv = DataValidation(type="list", formula1='"' + ",".join(LABEL_NAMES.values()) + '"', allow_blank=True)
        ws.add_data_validation(check_dv)
        ws.add_data_validation(label_dv)

        for i, rid in enumerate(m_ids, start=2):
            vals = [
                i - 1, rid,
                "latih" if split_map[rid] == "gold_train" else "validasi",
                raw_map[rid]["content"],
                "\n".join(ev_map.get(rid, [])),
            ]
            for a in ASPECTS:
                vals += [LABEL_NAMES[llm_map[rid][a]], None, None]
            vals.append(None)
            for c, val in enumerate(vals, start=1):
                cell = ws.cell(i, c, val)
                cell.font, cell.border, cell.alignment = normal, border, wrap
            for k in range(len(ASPECTS)):
                col = 6 + 3 * k
                ws.cell(i, col).fill = shade
                check_dv.add(ws.cell(i, col + 1))
                label_dv.add(ws.cell(i, col + 2))

        out_xlsx = ver_dir / f"verifikasi_v2_{member}.xlsx"
        wb.save(out_xlsx)
        print(f"Dibuat: {out_xlsx} ({len(m_ids)} ulasan)")

    # Juga buat lembar uji manual buta untuk sisa 150 ulasan gold_test
    rem_test_csv = out_dir / "remaining_test_ids.csv"
    if rem_test_csv.exists():
        rem_ids = [r["reviewId"] for r in read_csv(rem_test_csv)]
        if rem_ids:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Uji_Manual_Buta"
            header = ["No", "reviewId", "Komentar", *[ASPECT_TITLES[a] for a in ASPECTS], "Catatan"]
            for c, title in enumerate(header, start=1):
                cell = ws.cell(1, c, title)
                cell.font, cell.border = bold, border
            label_dv = DataValidation(type="list", formula1='"' + ",".join(LABEL_NAMES.values()) + '"', allow_blank=True)
            ws.add_data_validation(label_dv)
            for i, rid in enumerate(rem_ids, start=2):
                vals = [i - 1, rid, raw_map[rid]["content"], *([None] * len(ASPECTS)), None]
                for c, val in enumerate(vals, start=1):
                    cell = ws.cell(i, c, val)
                    cell.font, cell.border, cell.alignment = normal, border, wrap
                for k in range(len(ASPECTS)):
                    label_dv.add(ws.cell(i, 4 + k))
            out_test = ver_dir / "uji_manual_sisa_150.xlsx"
            wb.save(out_test)
            print(f"Dibuat lembar uji manual buta (tanpa LLM): {out_test} ({len(rem_ids)} ulasan)")


def cmd_merge(args):
    """Validasi lembar verifikasi v2 dan gabungkan dengan `verified.csv` lama -> `verified_v2.csv`."""
    import openpyxl

    out_dir = Path(args.out_dir)
    ver_dir = out_dir / "verifikasi_xlsx"
    llm_map = {r["reviewId"]: r for r in read_csv(out_dir / "llm_new_train_val.csv")}
    base_rows = read_csv(Path(args.verified_v1))
    seen_ids = {r["reviewId"] for r in base_rows}

    new_rows = []
    corr_per_aspect = Counter()
    total_cells = 0
    total_corr = 0
    intact_reviews = 0

    for member in MEMBERS:
        xlsx = ver_dir / f"verifikasi_v2_{member}.xlsx"
        if not xlsx.exists():
            raise SystemExit(f"Lembar {xlsx} tidak ditemukan.")
        wb = openpyxl.load_workbook(xlsx, data_only=True)
        ws = wb["Verifikasi"]
        for r_i in range(2, ws.max_row + 1):
            rid = str(ws.cell(r_i, 2).value or "").strip()
            if not rid or rid in seen_ids:
                continue
            labels = {}
            review_changed = False
            for k, a in enumerate(ASPECTS):
                col = 6 + 3 * k
                llm_lbl = llm_map[rid][a]
                cek = str(ws.cell(r_i, col + 1).value or "").strip().lower()
                pengganti = str(ws.cell(r_i, col + 2).value or "").strip()
                if cek not in ("setuju", "salah"):
                    raise SystemExit(f"[{member} baris {r_i}] Kolom Cek untuk {a} belum diisi (setuju/salah).")
                if cek == "setuju":
                    labels[a] = llm_lbl
                else:
                    if not pengganti:
                        raise SystemExit(f"[{member} baris {r_i}] Cek=salah untuk {a}, tetapi Pengganti kosong.")
                    new_lbl = label_from_name(pengganti)
                    if new_lbl == llm_lbl:
                        raise SystemExit(f"[{member} baris {r_i}] Pengganti untuk {a} sama dengan label LLM.")
                    labels[a] = new_lbl
                    corr_per_aspect[a] += 1
                    total_corr += 1
                    review_changed = True
                total_cells += 1

            validate_labels(labels)
            if not review_changed:
                intact_reviews += 1
            seen_ids.add(rid)
            row = {"reviewId": rid, "verifier": member, **labels}
            new_rows.append(row)

    merged = base_rows + new_rows
    out_csv = out_dir / "verified_v2.csv"
    write_csv(out_csv, ["reviewId", "verifier", *ASPECTS], merged)

    summary = {
        "ulasan_v1": len(base_rows),
        "ulasan_baru_diverifikasi": len(new_rows),
        "total_ulasan_verified_v2": len(merged),
        "sel_baru_diperiksa": total_cells,
        "sel_baru_dikoreksi": total_corr,
        "tingkat_koreksi_baru": round(total_corr / total_cells, 4) if total_cells else 0.0,
        "ulasan_baru_diterima_utuh": round(intact_reviews / len(new_rows), 4) if new_rows else 0.0,
        "koreksi_per_aspek_baru": dict(corr_per_aspect),
    }
    (out_dir / "ringkasan_verifikasi_v2.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Berhasil menggabungkan {len(base_rows)} + {len(new_rows)} = {len(merged)} ulasan ke {out_csv}")
    print(json.dumps(summary, indent=2))


def main():
    p = argparse.ArgumentParser(description="Ekspansi dataset berlabel ABSA dari pool silver tanpa menimpa v1.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_s = sub.add_parser("sample", help="Ambil sampel tambahan deterministik dari pool silver.")
    p_s.add_argument("--split-v1", default=str(DEFAULT_SPLIT_V1))
    p_s.add_argument("--gold-v1", default=str(DEFAULT_GOLD_V1))
    p_s.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    p_s.add_argument("--add-train", type=int, default=800)
    p_s.add_argument("--add-val", type=int, default=200)
    p_s.add_argument("--seed", type=int, default=102)
    p_s.add_argument("--overwrite", action="store_true")

    p_l = sub.add_parser("label", help="Pra-label LLM (Gemini / Ollama) hanya untuk ID baru.")
    p_l.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    p_l.add_argument("--clean", default=str(DEFAULT_CLEAN))
    p_l.add_argument("--raw", default=str(DEFAULT_RAW))
    p_l.add_argument("--backend", choices=["gemini", "ollama"], default="gemini")
    p_l.add_argument("--model", default="gemini-3.5-flash-lite")
    p_l.add_argument("--batch-size", type=int, default=30)

    p_v = sub.add_parser("prepare-verify", help="Buat lembar Excel verifikasi 4 anggota + lembar uji sisa 150.")
    p_v.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    p_v.add_argument("--raw", default=str(DEFAULT_RAW))

    p_m = sub.add_parser("merge", help="Validasi & gabungkan lembar verifikasi v2 dengan verified.csv lama.")
    p_m.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    p_m.add_argument("--verified-v1", default=str(DEFAULT_VERIFIED_V1))

    args = p.parse_args()
    {"sample": cmd_sample, "label": cmd_label, "prepare-verify": cmd_prepare_verify, "merge": cmd_merge}[args.cmd](args)


if __name__ == "__main__":
    main()
