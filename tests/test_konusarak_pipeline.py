"""Offline tests for konusarak-video-uretme/scripts/pipeline.py.
Run from the repository root: python -B tests/test_konusarak_pipeline.py"""
import contextlib, hashlib, io, json, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "konusarak-video-uretme" / "scripts"))
import pipeline  # noqa: E402

SCENE = dict(voice="v", goal="g", action="a", camera="c", sound="s", focus="f", transition="t", claims=[], lock=None,
             cue_word="word", pattern="birebir", prop="pencere")


def board(mode="review"):
    return {"mode": mode, "format": "dikey", "source": "source.wav", "fps": 30, "thesis": "thesis", "claims": [],
            "scenes": [dict(SCENE, id="01", source=[{"start": 0, "end": 2000}], edit={"start": 0, "end": 2000}),
                       dict(SCENE, id="02", source=[{"start": 2500, "end": 4500}], edit={"start": 2000, "end": 4000})]}


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "source.wav").write_bytes(b"RIFF")
        self.write("storyboard_draft", board())
        self.write("storyboard_final", board())
        self.write("critique", {"round": 1, "gemini": "g", "claude": "c", "decision": "d"})

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, key, data):
        (self.root / f"{key}.json").write_text(json.dumps(data), encoding="utf-8")

    def approve(self):
        h = hashlib.sha256((self.root / "storyboard_final.json").read_bytes()).hexdigest()
        self.write("approval", {"by": "user", "sha256": h, "evidence": "approved by the user"})

    def status(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = pipeline.status(self.root)
        return code, out.getvalue()

    def quiet(self, gate):
        with contextlib.redirect_stdout(io.StringIO()):
            pipeline.check(self.root, gate)

    def test_lock_gate_passes(self):
        self.quiet("lock")

    def test_status_names_missing_alignment(self):
        self.approve()
        code, out = self.status()
        self.assertEqual(code, 1)
        self.assertIn("passed gate: lock", out)
        self.assertIn("word_timestamps.json", out)
        self.assertIn("hizala.py", out)

    def test_build_passes_with_alignment_and_prosody(self):
        self.approve()
        self.write("word_timestamps", {"engine": "test", "words": [
            {"span": {"start": 0, "end": 400}, "text": "hello"}, {"span": {"start": 400, "end": 900}, "text": "world"}]})
        self.write("prosody", {"model": "gemini", "listened": True, "beats": [
            {"span": {"start": 0, "end": 900}, "cue": "intro", "tone": "calm", "wpm": 120, "pause_ms": 300}]})
        self.quiet("build")
        code, out = self.status()
        self.assertIn("passed gate: build", out)
        self.assertIn("architecture.json", out)

    def test_unapproved_change_is_rejected(self):
        self.approve()
        changed = board()
        changed["thesis"] = "another thesis"
        self.write("storyboard_final", changed)
        code, out = self.status()
        self.assertEqual(code, 1)
        self.assertIn("rule violated: approval", out)

    def test_edit_gap_is_rejected(self):
        bad = board()
        bad["scenes"][1]["edit"] = {"start": 2100, "end": 4100}
        self.write("storyboard_draft", bad)
        with self.assertRaises(ValueError):
            self.quiet("draft")


if __name__ == "__main__":
    unittest.main()
