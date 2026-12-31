"""Strict, bounded, synthetic-only policy inputs."""
from dataclasses import dataclass
import re

TASKS = ("reflex", "routine", "analysis", "deep")
LIMITS_MS = dict(zip(TASKS, (2000, 8000, 30000, 120000)))
HEX = re.compile(r"[0-9a-f]{64}\Z")
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}\Z")
SOURCE = "SYNTHETIC_FIXTURE"
RESERVE_GPU_MIB = 2048
RESERVE_RAM_MIB = 4096
MAX_AGE_S = 300

def integer(v, low, high):
    return type(v) is int and low <= v <= high

def digest(v):
    return isinstance(v, str) and HEX.fullmatch(v) is not None

def identifier(v):
    return isinstance(v, str) and ID.fullmatch(v) is not None

@dataclass(frozen=True)
class Request:
    request_id: str
    room_id: str
    task_class: str
    risk: str
    consent_ref: str
    input_sha256: str
    prompt_tokens: int
    max_output_tokens: int
    deadline_ms: int
    context_limit: int
    expected_model_sha256: str
    expected_backend_sha256: str
    policy_version: str = "elastic-shadow-v1"

    def valid(self):
        return (identifier(self.request_id) and self.room_id == "lab"
                and self.task_class in TASKS and self.risk in ("low", "review", "restricted")
                and identifier(self.consent_ref) and digest(self.input_sha256)
                and integer(self.prompt_tokens, 1, 4096)
                and integer(self.max_output_tokens, 1, 512)
                and integer(self.deadline_ms, 1, 120000)
                and integer(self.context_limit, 2, 4096)
                and self.prompt_tokens + self.max_output_tokens <= self.context_limit
                and digest(self.expected_model_sha256) and digest(self.expected_backend_sha256)
                and self.policy_version == "elastic-shadow-v1")

@dataclass(frozen=True)
class Snapshot:
    observed_at_s: int
    free_gpu_mib: int
    free_ram_mib: int
    source: str = SOURCE
    contended: bool = False

    def valid(self, now_s):
        return (self.source == SOURCE and integer(now_s, 0, 2**63-1)
                and integer(self.observed_at_s, 0, now_s)
                and now_s - self.observed_at_s <= MAX_AGE_S
                and integer(self.free_gpu_mib, 0, 65536)
                and integer(self.free_ram_mib, 0, 2**20)
                and type(self.contended) is bool and not self.contended)

@dataclass(frozen=True)
class ConsentFixture:
    reference: str
    subject: str
    request_id: str
    expires_at_s: int
    source: str = SOURCE

    def valid(self, request, now_s):
        return (self.source == SOURCE and self.reference == request.consent_ref
                and self.subject == "lab" and self.request_id == request.request_id
                and integer(self.expires_at_s, now_s+1, 2**63-1))

@dataclass(frozen=True)
class Profile:
    profile_id: str
    loops: int
    task_class: str
    model_sha256: str
    backend_sha256: str
    context_limit: int
    p95_ms: int
    score_bp: int
    baseline_score_bp: int
    gpu_mib: int
    ram_mib: int
    observed_at_s: int
    critical_checks_pass: bool
    cache_mode: str = "per_loop"
    source: str = SOURCE

    def valid(self, now_s):
        return (identifier(self.profile_id) and integer(self.loops, 1, 4)
                and self.task_class in TASKS and digest(self.model_sha256)
                and digest(self.backend_sha256) and integer(self.context_limit, 2, 4096)
                and integer(self.p95_ms, 1, 120000)
                and integer(self.score_bp, 0, 10000) and integer(self.baseline_score_bp, 0, 10000)
                and integer(self.gpu_mib, 1, 65536) and integer(self.ram_mib, 1, 2**20)
                and integer(self.observed_at_s, 0, now_s)
                and now_s-self.observed_at_s <= MAX_AGE_S
                and type(self.critical_checks_pass) is bool
                and self.cache_mode == "per_loop" and self.source == SOURCE)
