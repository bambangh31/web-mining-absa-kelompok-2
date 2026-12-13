import csv
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from src import expand_dataset as ed
from src.absa_schema import ASPECTS, LABEL_NAMES, NONE
NEGATIVE = "negatif"


class TestExpandDataset(unittest.TestCase):
    def test_sample_prepare_verify_and_merge_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            split_v1 = root / "split.csv"
            gold_v1 = root / "gold.csv"
            raw_csv = root / "raw.csv"
            verified_v1 = root / "verified.csv"
            out_dir = root / "exp_v2"

            # Build synthetic split v1: 10 train, 4 val, 8 test (4 labelled), 40 silver
            split_rows = []
            raw_rows = []
            for i in range(62):
                rid = f"r{i:03d}"
                if i < 10:
                    sp = "gold_train"
                elif i < 14:
                    sp = "gold_val"
                elif i < 22:
                    sp = "gold_test"
                else:
                    sp = "silver"
                split_rows.append({"reviewId": rid, "split": sp})
                raw_rows.append({"reviewId": rid, "content": f"ulasan contoh login error {i}"})

            ed.write_csv(split_v1, ["reviewId", "split"], split_rows)
            ed.write_csv(raw_csv, ["reviewId", "content"], raw_rows)
            ed.write_csv(gold_v1, ["reviewId", *ASPECTS], [
                {"reviewId": f"r{i:03d}", **{a: NONE for a in ASPECTS}} for i in range(14, 18)
            ])
            ed.write_csv(verified_v1, ["reviewId", "verifier", *ASPECTS], [
                {"reviewId": f"r{i:03d}", "verifier": "jap", **{a: NONE for a in ASPECTS}} for i in range(14)
            ])

            # 1. Sample 8 train + 4 val from silver
            ed.cmd_sample(Namespace(
                split_v1=str(split_v1),
                gold_v1=str(gold_v1),
                out_dir=str(out_dir),
                add_train=8,
                add_val=4,
                seed=102,
                overwrite=False,
            ))

            new_ids = ed.read_csv(out_dir / "new_train_val_ids.csv")
            rem_test = ed.read_csv(out_dir / "remaining_test_ids.csv")
            self.assertEqual(len(new_ids), 12)
            self.assertEqual(len(rem_test), 4)
            # Zero overlap with original train/val/test
            orig_non_silver = {f"r{i:03d}" for i in range(22)}
            self.assertFalse({r["reviewId"] for r in new_ids} & orig_non_silver)

            # 2. Simulate LLM output CSV & run prepare-verify
            llm_rows = []
            for r in new_ids:
                row = {"reviewId": r["reviewId"], "model": "mock-llm", "prompt_version": "v1"}
                for a in ASPECTS:
                    row[a] = NEGATIVE if a == "akun_login" else NONE
                llm_rows.append(row)
            ed.write_csv(out_dir / "llm_new_train_val.csv", ["reviewId", "model", "prompt_version", *ASPECTS], llm_rows)

            ed.cmd_prepare_verify(Namespace(out_dir=str(out_dir), raw=str(raw_csv)))

            # Verify 4 member workbooks + 1 blind test workbook created
            ver_dir = out_dir / "verifikasi_xlsx"
            for m in ed.MEMBERS:
                self.assertTrue((ver_dir / f"verifikasi_v2_{m}.xlsx").exists())
            self.assertTrue((ver_dir / "uji_manual_sisa_150.xlsx").exists())

            # 3. Fill all verification workbooks (1 cell corrected on bambang row 2) & merge
            import openpyxl
            for m in ed.MEMBERS:
                p = ver_dir / f"verifikasi_v2_{m}.xlsx"
                wb = openpyxl.load_workbook(p)
                ws = wb["Verifikasi"]
                for r_i in range(2, ws.max_row + 1):
                    for k, a in enumerate(ASPECTS):
                        col = 6 + 3 * k
                        if m == "bambang" and r_i == 2 and a == "performa":
                            ws.cell(r_i, col + 1, "salah")
                            ws.cell(r_i, col + 2, LABEL_NAMES[NEGATIVE])
                        else:
                            ws.cell(r_i, col + 1, "setuju")
                wb.save(p)

            ed.cmd_merge(Namespace(out_dir=str(out_dir), verified_v1=str(verified_v1)))
            merged = ed.read_csv(out_dir / "verified_v2.csv")
            self.assertEqual(len(merged), 14 + 12)


if __name__ == "__main__":
    unittest.main()
