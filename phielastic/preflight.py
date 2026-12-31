"""R02 Windows read-only inventory. This never starts a model or WSL distribution."""
from __future__ import annotations
import argparse
import csv
import ctypes
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess

SCHEMA = "elastic.windows-preflight.v1"
GPU_FIELDS = "name,driver_version,memory.total,memory.free,utilization.gpu"
MODEL_NAME = "NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4.gguf"
SHA256 = re.compile(r"[a-f0-9]{64}\Z")
MAX_MODEL_BYTES = 12 * 1024**3
MIN_GPU_FREE_MIB = 2048
MIN_RAM_FREE_MIB = 4096
MIN_DISK_FREE_MIB = 12288

def decode_console(raw: bytes) -> str:
    if len(raw) > 65536:
        raise ValueError("oversized console output")
    if raw.startswith((b"\xff\xfe",b"\xfe\xff")):
        return raw.decode("utf-16")
    if b"\x00" in raw:
        return raw.decode("utf-16-le")
    return raw.decode("utf-8-sig")

def parse_gpu(text: str) -> list[dict]:
    rows = list(csv.reader(io.StringIO(text), skipinitialspace=True))
    if not 1 <= len(rows) <= 16:
        raise ValueError("unexpected GPU row count")
    gpus = []
    for row in rows:
        if len(row)!=5:
            raise ValueError("malformed GPU row")
        name,driver,total,free,util = (x.strip() for x in row)
        if not re.fullmatch(r"[A-Za-z0-9 ._()+-]{1,96}",name) or not re.fullmatch(r"[0-9.]{1,24}",driver):
            raise ValueError("invalid GPU identity")
        if not all(re.fullmatch(r"[0-9]{1,8}",x) for x in (total,free,util)):
            raise ValueError("unavailable GPU metric")
        total,free,util = map(int,(total,free,util))
        if not 0 <= free <= total <= 2**20 or total==0 or not 0 <= util <= 100:
            raise ValueError("invalid GPU metric")
        gpus.append({"name":name,"driver_version":driver,"total_mib":total,"free_mib":free,"utilization_pct":util})
    return gpus

def parse_wsl(text: str) -> list[int]:
    lines=[s.replace("\ufeff","").strip() for s in text.splitlines() if s.strip()]
    if not lines or not re.search(r"\bVERSION\s*$",lines[0],re.IGNORECASE):
        raise ValueError("unsupported or localized WSL listing")
    versions=[]
    for line in lines[1:]:
        m=re.search(r"\s([12])\s*$",line)
        if not m:
            raise ValueError("malformed WSL listing")
        versions.append(int(m.group(1)))
    if len(versions)>64:
        raise ValueError("too many distributions")
    return versions

def query(exe: Path, args: list[str]) -> str:
    if not exe.is_file():
        raise FileNotFoundError("system utility unavailable")
    p=subprocess.run([str(exe),*args],capture_output=True,check=False,timeout=12,shell=False)
    if p.returncode:
        raise ValueError("utility failed")
    return decode_console(p.stdout)

def available_ram_mib():
    class MemoryStatus(ctypes.Structure):
        _fields_=[("length",ctypes.c_uint32),("load",ctypes.c_uint32)]+[(n,ctypes.c_uint64) for n in
          ("total_phys","avail_phys","total_page","avail_page","total_virtual","avail_virtual","avail_extended")]
    m=MemoryStatus();m.length=ctypes.sizeof(m)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        raise OSError("RAM query unavailable")
    return m.avail_phys//1024**2

def model_identity(path: Path, expected: str|None):
    """Only read an explicitly named local regular file; never download or load."""
    if expected is not None and not SHA256.fullmatch(expected):
        raise ValueError("invalid expected digest")
    if path.name != MODEL_NAME:
        raise ValueError("unexpected model filename")
    if not path.is_absolute() or path.drive.upper() != "D:" or not path.exists():
        raise ValueError("expected an existing absolute D: path")
    # Reject reparse points in the full path, including mapped junctions.
    for p in (path,*path.parents):
        s=p.lstat()
        if p.is_symlink() or getattr(s,"st_file_attributes",0)&0x400:
            raise ValueError("reparse point refused")
    before=path.stat()
    if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= MAX_MODEL_BYTES:
        raise ValueError("invalid model file")
    h=hashlib.sha256()
    count=0
    with path.open("rb") as f:
        if f.read(4)!=b"GGUF":
            raise ValueError("not a GGUF header")
        f.seek(0)
        for chunk in iter(lambda:f.read(1024**2),b""):
            count+=len(chunk)
            if count>MAX_MODEL_BYTES:
                raise ValueError("model exceeded bound")
            h.update(chunk)
    after=path.stat()
    if (before.st_size,before.st_mtime_ns,before.st_ino,before.st_dev)!=(after.st_size,after.st_mtime_ns,after.st_ino,after.st_dev) or count!=before.st_size:
        raise ValueError("file changed during read")
    actual=h.hexdigest()
    return {"name":MODEL_NAME,"bytes":count,"sha256":actual,
            "expected_sha256_supplied":expected is not None,
            "matches_operator_digest":None if expected is None else actual==expected,
            "origin_authenticated":False}

def screen(gpus, versions, ram, disk, model, errors):
    holds=[]
    if errors: holds.append("QUERY_ERROR")
    if not isinstance(gpus,list) or len(gpus)!=1 or gpus[0]["name"]!="NVIDIA GeForce RTX 5070":
        holds.append("TARGET_GPU_NOT_SOLE_OBSERVED_DEVICE")
    elif gpus[0]["free_mib"] < MIN_GPU_FREE_MIB or gpus[0]["utilization_pct"]>10:
        holds.append("GPU_HEADROOM_OR_ACTIVITY")
    if not versions or 2 not in versions: holds.append("WSL2_NOT_OBSERVED")
    if ram is None or ram < MIN_RAM_FREE_MIB: holds.append("RAM_RESERVE")
    if disk is None or disk < MIN_DISK_FREE_MIB: holds.append("DISK_SCREEN")
    if model is None: holds.append("MODEL_IDENTITY_MISSING")
    elif model.get("matches_operator_digest") is not True: holds.append("MODEL_DIGEST_NOT_MATCHED")
    return holds

def collect(model_path=None, expected_sha256=None):
    result={"schema":SCHEMA,"observed_at_utc":datetime.now(timezone.utc).isoformat(),
            "source":"OPERATOR_LOCAL_INVENTORY","windows_build":None,"gpus":None,"wsl_versions":None,
            "available_ram_mib":None,"d_free_mib":None,"model":None,"errors":[],
            "status":"HOLD","inference_executed":False,"cuda_kernel_tested":False,
            "wsl_gpu_tested":False,"production_authorized":False,"execution_allowed":False}
    # The cloud or CI environment is not the target; call no utilities there.
    if platform.system()!="Windows":
        result["errors"]=["WINDOWS_REQUIRED"]
        result["holds"]=["NOT_TARGET_ENVIRONMENT"]
        return result
    result["windows_build"]=platform.version()
    # Resolve utilities in known OS/vendor locations, never via PATH.
    sysroot=Path(os.environ.get("SystemRoot",r"C:\Windows"))
    smi=sysroot/"System32"/"nvidia-smi.exe"
    if not smi.is_file():
        smi=Path(os.environ.get("ProgramFiles",r"C:\Program Files"))/"NVIDIA Corporation"/"NVSMI"/"nvidia-smi.exe"
    operations={
        "gpus":lambda:parse_gpu(query(smi,["--query-gpu="+GPU_FIELDS,"--format=csv,noheader,nounits"])),
        "wsl_versions":lambda:parse_wsl(query(sysroot/"System32"/"wsl.exe",["--list","--verbose"])),
        "available_ram_mib":available_ram_mib,
        "d_free_mib":lambda:shutil.disk_usage("D:\\").free//1024**2,
    }
    if model_path is not None:
        operations["model"]=lambda:model_identity(Path(model_path),expected_sha256)
    elif expected_sha256 is not None:
        result["errors"].append("EXPECTED_DIGEST_WITHOUT_MODEL")
    for name,fn in operations.items():
        try: result[name]=fn()
        except (OSError,ValueError,subprocess.SubprocessError,UnicodeError,AttributeError):
            result["errors"].append(name.upper()+"_UNAVAILABLE")
    result["holds"]=screen(result["gpus"],result["wsl_versions"],result["available_ram_mib"],
                           result["d_free_mib"],result["model"],result["errors"])
    if not result["holds"]:
        result["status"]="INVENTORY_SCREEN_CLEAR_REVIEW_REQUIRED"
    return result

def main():
    p=argparse.ArgumentParser(description="Read-only Windows preflight, no inference")
    p.add_argument("--model",type=Path,help="Explicit existing local D: model; omit for hardware-only inventory")
    p.add_argument("--expected-sha256",help="Digest from separately reviewed source; never treated as authenticated")
    p.add_argument("--output",type=Path,required=True,help="New local JSON file; no overwrite")
    a=p.parse_args()
    if a.output.exists() or a.output.is_symlink():
        p.error("output already exists")
    if not a.output.parent.is_dir():
        p.error("output parent must exist")
    receipt=collect(a.model,a.expected_sha256)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(receipt,f,indent=2,allow_nan=False);f.write("\n")
    print(receipt["status"])
    return 0 if receipt["status"]=="INVENTORY_SCREEN_CLEAR_REVIEW_REQUIRED" else 2

if __name__=="__main__":
    raise SystemExit(main())
