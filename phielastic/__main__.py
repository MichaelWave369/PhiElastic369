import argparse
from dataclasses import asdict
import json
from .controller import demo
from .benchmark import manifest,run_mock
from .contracts import TASKS

def main():
    p=argparse.ArgumentParser(description="Offline synthetic PhiElastic369 research")
    sub=p.add_subparsers(dest="command",required=True)
    d=sub.add_parser("demo"); d.add_argument("task",choices=TASKS)
    sub.add_parser("manifest")
    sub.add_parser("mock-run")
    args=p.parse_args()
    result=asdict(demo(args.task)) if args.command=="demo" else manifest() if args.command=="manifest" else run_mock()
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":
    main()
