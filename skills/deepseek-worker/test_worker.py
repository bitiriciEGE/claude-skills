"""Offline worker tests."""
import json, os, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
import worker


class WorkerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "logs").mkdir(parents=True)
        env = patch.dict(os.environ, AI_HUB=str(self.root))
        env.start()
        self.addCleanup(env.stop)
        self.jobs = self.client()
        self.spec = dict(job_id="test", subtask_id="a", task="ok", acceptance_criteria="ok")

    def client(self):
        jobs = worker.Jobs(self.root, self.root, False)
        self.addCleanup(jobs.pool.shutdown)
        return jobs

    def test_isolation_deadline_and_receipts(self):
        self.jobs.limit = 2
        self.jobs.command = [sys.executable, "-B", "-c", """
import json,sys,time
if json.load(sys.stdin)['subtask_id']=='a':time.sleep(30)
print(json.dumps(dict(status='ok',summary='done')))
"""]
        fast = dict(self.spec, subtask_id="b")
        self.assertEqual(self.jobs.request("produce", self.spec)["status"], "pending")
        self.assertEqual(self.jobs.request("produce", dict(fast, wait_seconds=1))["status"], "ok")
        self.assertEqual(self.jobs.request("get_result", dict(self.spec,wait_seconds=4))["stage"], "deadline/startup")
        other = self.client()
        with patch.object(other.pool, "submit", side_effect=AssertionError):
            self.assertEqual(other.request("produce", fast)["summary"], "done")
        self.assertIn("deadline/startup", (self.root / "logs/comms_trace.jsonl").read_text("utf8"))

    def test_actual_child_validation(self):
        result = self.jobs.request("produce", dict(self.spec, acceptance_criteria="", wait_seconds=3))
        self.assertEqual(result["stage"], "validation")
        self.assertFalse((self.root / "attempts.sqlite3").exists())
        self.assertEqual(self.jobs.request("get_result", dict(self.spec, subtask_id="missing"))["stage"], "lookup")

    def test_preprocess_and_single_attempt(self):
        (self.root / "sample.txt").write_text("example", encoding="utf8")
        spec = dict(self.spec, files=["sample.txt"], allow_direct=True)
        def fake(payload, key):
            content = json.dumps(dict(summary="ok", evidence=["sample"], gaps=[]))
            return dict(choices=[dict(finish_reason="stop", message=dict(content=content))])
        with patch.dict(os.environ, DEEPSEEK_API_KEY="offline"):
            for stage in ("ok", "reservation"):
                result = worker.handle("preprocess", spec, self.root, self.root, api=fake)
                self.assertEqual(result.get("stage", result["status"]), stage)

    def test_two_slots_across_clients(self):
        with self.jobs.connect() as db:
            for sub in ("a","b"):
                db.execute("INSERT INTO jobs VALUES ('test',?,'produce','provider',?,NULL)", (sub,time.time()+10))
        other = self.client()
        third = dict(self.spec, subtask_id="c", acceptance_criteria="")
        self.assertEqual(other.request("produce",dict(third,wait_seconds=1))["stage"],"queued")
        with self.jobs.connect() as db:
            db.execute("UPDATE jobs SET deadline=0 WHERE sub='a'")
        self.assertEqual(other.request("get_result",third)["stage"],"validation")
        self.assertEqual(other.request("get_result",self.spec)["status"],"fallback")

    def test_mcp_wire(self):
        requests = [
            ("initialize", {}), ("tools/list", {}),
            ("tools/call", {"name":"produce","arguments":dict(self.spec, acceptance_criteria="")}),
            ("ping", {}),
            ("tools/call", {"name":"get_result","arguments":{"job_id":"test","subtask_id":"a","wait_seconds":4}})
        ]
        lines = [json.dumps(dict(jsonrpc="2.0", id=i, method=m, params=p))
                 for i,(m,p) in enumerate(requests)]
        result = subprocess.run([sys.executable,"-B",worker.__file__,"--root",str(self.root),
                                 "--state",str(self.root),"--job-folders","mcp"],
                                input=chr(10).join(lines)+chr(10), text=True, capture_output=True,
                                check=True, timeout=10)
        replies = [json.loads(line)["result"] for line in result.stdout.splitlines()]
        self.assertEqual([x["name"] for x in replies[1]["tools"]], ["preprocess","produce","get_result"])
        self.assertFalse(replies[2]["isError"])
        self.assertEqual(replies[3], {})
        self.assertEqual(json.loads(replies[4]["content"][0]["text"])["stage"],"validation")
