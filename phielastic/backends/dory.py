"""Fixed-startup loop descriptor, not a live server adapter."""
from ..contracts import integer

PIN = "98738892f86939ae07284cf42bee617f5e3fa748"

def describe(loops):
    if not integer(loops, 1, 4):
        raise ValueError("loop count must be an integer from 1 to 4")
    return {"arm": f"D{loops}", "loops": loops, "layer_executions": 28+24*loops,
            "cache_mode": "per_loop", "loop_mode": "fixed_startup",
            "candidate_backend_pin": PIN, "execution_allowed": False,
            "status": "DEFERRED_REAL_BACKEND"}
