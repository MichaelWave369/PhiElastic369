import hashlib
import unittest
from collections import Counter
from phielastic.benchmark import manifest,canonical,run_mock
from phielastic.backends import dory,qwen,mock

class BenchmarkTests(unittest.TestCase):
    def test_manifest_deterministic(self):
        self.assertEqual(manifest(),manifest())
    def test_checksum(self):
        m=manifest(); h=m.pop("manifest_sha256")
        self.assertEqual(h,hashlib.sha256(canonical(m)).hexdigest())
    def test_complete_unique_pairs(self):
        rows=manifest()["attempts"]
        self.assertEqual(len(rows),720)
        self.assertEqual(len({(r["case_id"],r["arm"],r["repeat"]) for r in rows}),720)
        self.assertEqual(set(Counter(r["arm"] for r in rows).values()),{144})
        self.assertEqual(set(Counter(r["case_id"] for r in rows).values()),{15})
    def test_balanced_arm_positions(self):
        for rep in range(3):
            seen=Counter()
            for block in range(5):
                rows=[r for r in manifest()["attempts"] if r["repeat"]==rep and r["block"]==block]
                arms=list(dict.fromkeys(r["arm"] for r in rows))
                seen.update((i,a) for i,a in enumerate(arms))
            self.assertEqual(len(seen),25)
            self.assertEqual(set(seen.values()),{1})
    def test_mock_no_claim(self):
        r=run_mock()
        self.assertEqual(r["attempt_count"],720)
        self.assertIsNone(r["accuracy"])
        for rec in r["receipts"]:
            self.assertFalse(rec["model_executed"])
            self.assertFalse(rec["gpu_measured"])
            self.assertIsNone(rec["wall_ms"])
    def test_dory_descriptors(self):
        self.assertEqual([dory.describe(i)["layer_executions"] for i in range(1,5)],[52,76,100,124])
        self.assertFalse(dory.describe(2)["execution_allowed"])
        for v in (True,0,5):
            with self.assertRaises(ValueError):dory.describe(v)
    def test_qwen_descriptor(self):
        self.assertFalse(qwen.describe()["execution_allowed"])
        self.assertIsNone(qwen.describe()["loops"])
    def test_mock_invalid_attempt(self):
        with self.assertRaises(ValueError):mock.respond("a","D5",0)
