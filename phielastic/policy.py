"""Pure shadow decisions. No model calls, permissions, or automatic fallback."""
from dataclasses import asdict, dataclass
import hashlib
import json
from .contracts import (Request, Snapshot, ConsentFixture, Profile, LIMITS_MS,
                        RESERVE_GPU_MIB, RESERVE_RAM_MIB)

@dataclass(frozen=True)
class Decision:
    status: str
    reason: str
    proposed_loops: int | None = None
    profile_id: str | None = None
    eligible_loops: tuple[int, ...] = ()
    evidence_sha256: str | None = None
    execution_allowed: bool = False
    production_authorized: bool = False
    source: str = "SYNTHETIC_FIXTURE"

def hold(reason):
    return Decision("HOLD", reason)

def recommend(request, snapshot, consent, profiles, *, now_s):
    if type(request) is not Request or not request.valid():
        return hold("INVALID_REQUEST")
    if request.risk != "low":
        return hold("HUMAN_REVIEW_REQUIRED")
    if type(snapshot) is not Snapshot or not snapshot.valid(now_s):
        return hold("INVALID_OR_STALE_RESOURCE_SNAPSHOT")
    if type(consent) is not ConsentFixture or not consent.valid(request, now_s):
        return hold("INVALID_SYNTHETIC_CONSENT")
    if type(profiles) not in (tuple, list) or not 1 <= len(profiles) <= 16:
        return hold("INVALID_PROFILE_SET")
    if any(type(p) is not Profile or not p.valid(now_s) for p in profiles):
        return hold("INVALID_OR_STALE_PROFILE")
    if len({p.profile_id for p in profiles}) != len(profiles):
        return hold("DUPLICATE_PROFILE")
    matching = [p for p in profiles if p.task_class == request.task_class]
    if len({p.loops for p in matching}) != len(matching):
        return hold("AMBIGUOUS_LOOP_PROFILE")
    budget = min(request.deadline_ms, LIMITS_MS[request.task_class])
    eligible = [p for p in matching if
                p.model_sha256 == request.expected_model_sha256
                and p.backend_sha256 == request.expected_backend_sha256
                and p.context_limit >= request.context_limit
                and p.critical_checks_pass and p.score_bp >= p.baseline_score_bp - 500
                and p.p95_ms <= budget
                and p.gpu_mib + RESERVE_GPU_MIB <= snapshot.free_gpu_mib
                and p.ram_mib + RESERVE_RAM_MIB <= snapshot.free_ram_mib]
    if not eligible:
        return hold("NO_QUALIFIED_FIXTURE_PROFILE")
    eligible.sort(key=lambda p: (p.loops, p.p95_ms, p.profile_id))
    selected = eligible[0]
    payload = {"request": asdict(request), "snapshot": asdict(snapshot),
               "consent": asdict(consent), "profiles": [asdict(p) for p in sorted(profiles,key=lambda p:p.profile_id)],
               "now_s": now_s}
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return Decision("SHADOW_ONLY", "LOWEST_ELIGIBLE_FIXTURE_DEPTH", selected.loops,
                    selected.profile_id, tuple(p.loops for p in eligible), digest)
