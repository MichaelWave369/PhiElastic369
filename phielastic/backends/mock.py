"""Invented fixture responses; never pretend to be Dory or Qwen."""
import hashlib
from ..contracts import identifier
ARMS = ("Q", "D1", "D2", "D3", "D4")
def respond(case_id, arm, repeat):
    if not identifier(case_id) or arm not in ARMS or type(repeat) is not int or not 0 <= repeat < 3:
        raise ValueError("invalid mock attempt")
    token = hashlib.sha256(f"{case_id}|{arm}|{repeat}".encode()).hexdigest()
    return {"source":"SYNTHETIC_FIXTURE", "case_id":case_id, "arm":arm,"repeat":repeat,
            "response_sha256":token, "model_executed":False, "gpu_measured":False,
            "accuracy":None,"wall_ms":None,"output_tokens":None,"status":"MOCK_RECEIPT_ONLY"}
