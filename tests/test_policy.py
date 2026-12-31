from dataclasses import replace
import unittest
from phielastic.controller import fixture,demo
from phielastic.policy import recommend

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.r,self.s,self.c,self.p=fixture("routine")
    def decide(self,r=None,s=None,c=None,p=None,now=1000):
        return recommend(self.r if r is None else r,self.s if s is None else s,
                         self.c if c is None else c,self.p if p is None else p,now_s=now)
    def assertHeld(self,d):
        self.assertEqual(d.status,"HOLD")
        self.assertFalse(d.execution_allowed)
        self.assertFalse(d.production_authorized)
        self.assertIsNone(d.proposed_loops)
    def test_all_four_fixture_depths(self):
        for i,task in enumerate(("reflex","routine","analysis","deep"),1):
            d=demo(task)
            self.assertEqual(d.status,"SHADOW_ONLY")
            self.assertEqual(d.proposed_loops,i)
            self.assertFalse(d.execution_allowed)
            self.assertFalse(d.production_authorized)
    def test_lowest_and_deterministic(self):
        d=self.decide()
        self.assertEqual(d.proposed_loops,2)
        self.assertEqual(d.eligible_loops,(2,3,4))
        self.assertEqual(d,self.decide(p=tuple(reversed(self.p))))
    def test_risk(self):
        for risk in ("review","restricted","bogus"):
            self.assertHeld(self.decide(r=replace(self.r,risk=risk)))
    def test_spoof_room(self):
        self.assertHeld(self.decide(r=replace(self.r,room_id="R35")))
    def test_unknown_class(self):
        self.assertHeld(self.decide(r=replace(self.r,task_class="other")))
    def test_wrong_policy(self):
        self.assertHeld(self.decide(r=replace(self.r,policy_version="other")))
    def test_expired_consent(self):
        self.assertHeld(self.decide(c=replace(self.c,expires_at_s=1000)))
    def test_wrong_consent(self):
        self.assertHeld(self.decide(c=replace(self.c,request_id="wrong")))
    def test_claimed_real_consent(self):
        self.assertHeld(self.decide(c=replace(self.c,source="REAL")))
    def test_stale_resource(self):
        self.assertHeld(self.decide(s=replace(self.s,observed_at_s=699)))
    def test_future_resource(self):
        self.assertHeld(self.decide(s=replace(self.s,observed_at_s=1001)))
    def test_contended(self):
        self.assertHeld(self.decide(s=replace(self.s,contended=True)))
    def test_low_gpu(self):
        self.assertHeld(self.decide(s=replace(self.s,free_gpu_mib=2048)))
    def test_low_ram(self):
        self.assertHeld(self.decide(s=replace(self.s,free_ram_mib=4096)))
    def test_bad_fingerprint(self):
        self.assertHeld(self.decide(r=replace(self.r,expected_model_sha256="f"*64)))
    def test_invalid_digest(self):
        self.assertHeld(self.decide(r=replace(self.r,input_sha256="bad")))
    def test_backend_mismatch(self):
        self.assertHeld(self.decide(r=replace(self.r,expected_backend_sha256="e"*64)))
    def test_no_profiles(self):
        self.assertHeld(self.decide(p=()))
    def test_invalid_loops(self):
        for n in (0,5,True):
            self.assertHeld(self.decide(p=(replace(self.p[0],loops=n),)))
    def test_profile_stale(self):
        self.assertHeld(self.decide(p=(replace(self.p[0],observed_at_s=699),)))
    def test_claimed_actual_evidence(self):
        self.assertHeld(self.decide(p=(replace(self.p[0],source="PHYSICAL"),)))
    def test_cache_mode(self):
        self.assertHeld(self.decide(p=(replace(self.p[0],cache_mode="last_loop"),)))
    def test_critical_fail(self):
        self.assertHeld(self.decide(p=tuple(replace(p,critical_checks_pass=False) for p in self.p)))
    def test_deadline(self):
        self.assertHeld(self.decide(r=replace(self.r,deadline_ms=100)))
    def test_context_overflow(self):
        self.assertHeld(self.decide(r=replace(self.r,prompt_tokens=4096)))
    def test_duplicate_profile(self):
        self.assertHeld(self.decide(p=(self.p[0],self.p[0])))
    def test_ambiguous_loop(self):
        self.assertHeld(self.decide(p=(self.p[0],replace(self.p[0],profile_id="alternate"))))
    def test_bool_rejected(self):
        self.assertHeld(self.decide(s=replace(self.s,free_gpu_mib=True)))
    def test_malformed_profiles(self):
        self.assertHeld(self.decide(p=[{}]))
