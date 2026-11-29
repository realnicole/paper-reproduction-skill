import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"


def run(script, *args, cwd=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)


class TestScripts(unittest.TestCase):
    def test_trace_demo(self):
        import importlib.util
        if importlib.util.find_spec("torch") is None:
            self.skipTest("torch not installed")
        r = run("trace_shapes.py", "--demo", "--grad")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Tensor trace", r.stdout)
        self.assertIn("Grad norms", r.stdout)

    def test_stats(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "seed_metrics.csv"
            p.write_text("method,seed,metric,value\n"
                         "ours,0,OA,88.0\nours,1,OA,88.5\nours,2,OA,88.7\n"
                         "base,0,OA,86.0\nbase,1,OA,86.4\nbase,2,OA,86.2\n", encoding="utf-8")
            r = run("stats.py", p, "--compare", "ours", "base")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("95% CI", r.stdout)
            self.assertIn("p=", r.stdout)

    def test_audit_out_is_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            repo.mkdir()
            (repo / "README.md").write_text("readme", encoding="utf-8")
            (repo / "train.py").write_text("x = 1  # —\n", encoding="utf-8")
            out = Path(d) / "audit.md"
            r = run("audit_repo.py", repo, "--out", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            text = out.read_text(encoding="utf-8")
            self.assertIn("# Auto audit", text)
            self.assertIn("—", text)


    def test_check_pptx_overlap(self):
        import importlib.util
        if importlib.util.find_spec("pptx") is None or importlib.util.find_spec("PIL") is None:
            self.skipTest("python-pptx/Pillow not installed")
        from PIL import Image
        from pptx import Presentation
        from pptx.util import Inches
        with tempfile.TemporaryDirectory() as d:
            img = Path(d) / "x.png"
            Image.new("RGB", (20, 20), (255, 255, 255)).save(img)
            deck = Path(d) / "deck.pptx"
            prs = Presentation()
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            tb = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
            tb.text = "important text"
            slide.shapes.add_picture(str(img), Inches(1), Inches(1), Inches(4), Inches(3))
            prs.save(deck)
            r = run("check_pptx.py", deck, "--strict")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("picture covers text/table", r.stdout)

    def test_stats_rejects_mismatched_seeds(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "seed_metrics.csv"
            p.write_text("method,seed,metric,value\n"
                         "A,0,OA,88.0\nA,1,OA,88.5\nA,2,OA,88.7\n"
                         "B,0,OA,86.0\nB,1,OA,86.4\nB,3,OA,86.2\n", encoding="utf-8")
            r = run("stats.py", p, "--compare", "A", "B")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("seed sets differ", r.stdout)
            self.assertNotIn("p=", r.stdout)

    def test_evidence_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            paper = Path(d)
            (paper / "05_metrics").mkdir()
            (paper / "04_logs").mkdir()
            (paper / "04_logs" / "run.log").write_text("ok", encoding="utf-8")
            p = paper / "05_metrics" / "metrics.csv"
            p.write_text("metric,paper_value,repro_value,source,notes\n"
                         "OA,90,88,paper:Table 1,\n"
                         "OA,90,88,file:04_logs/run.log,\n", encoding="utf-8")
            r = run("check_evidence.py", paper)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("valid source", r.stdout)
            p.write_text("metric,paper_value,repro_value,source,notes\n"
                         "OA,90,88,file:04_logs/missing.log,\n", encoding="utf-8")
            r = run("check_evidence.py", paper, "--strict")
            self.assertEqual(r.returncode, 1)
            self.assertIn("not found", r.stdout)

    def test_contract_level(self):
        with tempfile.TemporaryDirectory() as d:
            paper = Path(d)
            (paper / "00_meta").mkdir()
            contract = {
                "target_level": "L1", "paper": {"title": "x"}, "repo": {"url": "x"},
                "environment": {"python": "3.11"}, "data": [{"name": "x"}],
                "seeds": [0], "commands": [{"cmd": "x"}],
                "metrics": [{"name": "OA", "source": "paper:Table 1"}],
                "model_selection": "source-val",
                "expected": [{"metric": "OA", "paper": 90}],
                "artifacts": {"logs": "x"}, "evidence": [{"claim": "C0", "source": "paper:Table 1"}],
            }
            (paper / "00_meta" / "repro_contract.json").write_text(json.dumps(contract), encoding="utf-8")
            r = run("check_contract.py", paper, "--level", "L1")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("seeds < 3", r.stdout)
            r = run("check_contract.py", paper, "--level", "L2")
            self.assertIn("seeds < 3", r.stdout)

    def test_freeze_criteria(self):
        with tempfile.TemporaryDirectory() as d:
            paper = Path(d)
            (paper / "00_meta").mkdir()
            (paper / "00_meta" / "success_criteria.md").write_text(
                "# criteria\n\nOA tolerance ±1.0; direction A>B; 3 seeds; qualitative rubric; pre-registered.\n",
                encoding="utf-8")
            (paper / "00_meta" / "repro_contract.json").write_text(
                json.dumps({"target_level": "L2", "seeds": [0, 1, 2]}), encoding="utf-8")
            r = run("freeze_criteria.py", paper)
            self.assertEqual(r.returncode, 0, r.stderr)
            (paper / "00_meta" / "success_criteria.md").write_text("# criteria\n\nchanged after the run\n", encoding="utf-8")
            r = run("check_contract.py", paper, "--level", "L2")
            self.assertIn("changed after freeze", r.stdout)

    def test_manifest_no_ellipsis(self):
        d = json.loads((REPO / "skills_manifest.json").read_text(encoding="utf-8"))
        for s in d["skills"]:
            self.assertNotIn("...", s.get("entry", ""))
            for sub in s.get("subskills", []):
                self.assertNotIn("...", sub)


if __name__ == "__main__":
    unittest.main()
