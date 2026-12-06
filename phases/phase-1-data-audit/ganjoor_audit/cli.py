from __future__ import annotations
import argparse
from pathlib import Path
from .pipeline import run_audit
from .modules.settings import RunConfig

def build_parser():
    parser=argparse.ArgumentParser(
        prog="ganjoor-audit",
        description="Progressive, memory-conscious audit and preprocessing for Ganjoor poetry data."
    )
    parser.add_argument("--data",type=Path,default=Path("./ganjoor-data"),
        help="Path to a local clone of ganjoor/ganjoor-data.")
    parser.add_argument("--out",type=Path,default=Path("./ganjoor_audit_output"),
        help="Output directory. Existing run database is replaced.")
    parser.add_argument("--sample",type=int,default=0,
        help="Optional sample size for debugging. 0 processes all discovered poem JSON files.")
    parser.add_argument("--sample-mode",choices=["random","first"],default="random",
        help="Random uses seeded reservoir sampling; first is only for quick smoke tests.")
    parser.add_argument("--seed",type=int,default=42,help="Seed for reproducible random sampling.")
    parser.add_argument("--commit-every",type=int,default=500,
        help="Commit extracted records after this many poem files (default: 500).")
    parser.add_argument("--log-level",choices=["INFO","DEBUG"],default="INFO")
    return parser

def main():
    args=build_parser().parse_args()
    if args.commit_every<1:
        raise SystemExit("--commit-every must be at least 1")
    config=RunConfig(data_dir=args.data.resolve(),output_dir=args.out.resolve(),
        sample_size=args.sample,sample_mode=args.sample_mode,seed=args.seed,
        commit_every=args.commit_every,log_level=args.log_level)
    try:
        run_audit(config)
    except Exception as exc:
        raise SystemExit(f"Audit failed: {exc}") from exc

if __name__=="__main__":
    main()
