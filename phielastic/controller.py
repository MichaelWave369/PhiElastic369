"""Convenience fixture builder and safe default no-op controller."""
from .contracts import Request, Snapshot, ConsentFixture, Profile, TASKS
from .policy import recommend
import hashlib

def fixture(task, now_s=1000):
    if task not in TASKS:
        raise ValueError("unknown task")
    model = hashlib.sha256(b"synthetic-model").hexdigest()
    backend = hashlib.sha256(b"synthetic-backend").hexdigest()
    request = Request("demo-001","lab",task,"low","fixture-consent",
                      hashlib.sha256(b"fixture prompt").hexdigest(),64,128,120000,
                      4096,model,backend)
    snapshot = Snapshot(now_s, 12000, 24000)
    consent = ConsentFixture("fixture-consent","lab",request.request_id,now_s+60)
    rank = TASKS.index(task)+1
    profiles = tuple(Profile(f"fixture-{task}-L{k}",k,task,model,backend,4096,
                             400*k,9000 if k>=rank else 7000,9000,2400+500*k,2048,
                             now_s,True) for k in range(1,5))
    return request,snapshot,consent,profiles

def demo(task):
    return recommend(*fixture(task),now_s=1000)
