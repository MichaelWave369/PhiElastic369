"""Reproducible five-arm scheduling and mock receipts, no accuracy measurement."""
import hashlib
import json
import random
from .backends.mock import ARMS, respond

FAMILIES = ("reflex-json","network-reasoning","code-math","mock-tool-boundary")
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def manifest():
    # Fixture identifiers only: not a real private dataset or grading rubric.
    rows = []
    cases = [f"{f}-{n:02d}" for f in FAMILIES for n in range(12)]
    for rep in range(3):
        rng = random.Random(36900+rep)
        arms = list(ARMS)
        rng.shuffle(arms)
        groups = [[] for _ in range(5)]
        for j,f in enumerate(FAMILIES):
            ids = [c for c in cases if c.startswith(f+"-")]
            rng.shuffle(ids)
            for i,c in enumerate(ids):
                groups[(i+j)%5].append(c)
        for b,group in enumerate(groups):
            rng.shuffle(group)
            order = arms[b:]+arms[:b]
            for arm in order:
                for case in group:
                    rows.append({"repeat":rep,"block":b,"arm":arm,"case_id":case})
    payload = {"schema":"elastic.mock-manifest.v1","source":"SYNTHETIC_FIXTURE",
               "case_count":48,"repetitions":3,"arms":list(ARMS),"attempts":rows,
               "real_benchmark_authorized":False}
    return {**payload,"manifest_sha256":hashlib.sha256(canonical(payload)).hexdigest()}

def run_mock():
    plan = manifest()
    receipts = [respond(r["case_id"],r["arm"],r["repeat"]) for r in plan["attempts"]]
    return {"schema":"elastic.mock-run.v1","source":"SYNTHETIC_FIXTURE",
            "manifest_sha256":plan["manifest_sha256"],"attempt_count":len(receipts),
            "receipts":receipts,"accuracy":None,"gpu_measured":False,"production_authorized":False}
