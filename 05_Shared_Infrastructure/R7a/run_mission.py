import argparse
from pathlib import Path
from bridgewell_core.mission import run,ROOT
from bridgewell_core.integrity import load,verify,review,release
p=argparse.ArgumentParser(description="Bridgewell R7a integrated synthetic/public-data research packet")
s=p.add_subparsers(dest="cmd",required=True)
a=s.add_parser("run");a.add_argument("--repo",type=Path,required=True);a.add_argument("--config",type=Path,default=ROOT/"data/mission.json");a.add_argument("--out",type=Path,required=True)
a=s.add_parser("verify");a.add_argument("--bundle",type=Path,required=True);a.add_argument("--expected")
a=s.add_parser("review");a.add_argument("--bundle",type=Path,required=True);a.add_argument("--record",type=Path,required=True);a.add_argument("--reviewer",required=True);a.add_argument("--decision",choices=["APPROVED_DEMO_ONLY","REJECTED"],required=True);a.add_argument("--reason",required=True)
a=s.add_parser("release-demo");a.add_argument("--bundle",type=Path,required=True);a.add_argument("--record",type=Path,required=True);a.add_argument("--out",type=Path,required=True);a.add_argument("--expected",required=True)
args=p.parse_args()
if args.cmd=="run":print("R7A PACKET MANIFEST SHA256:",run(args.repo,load(args.config),args.out))
elif args.cmd=="verify":print("PACKET VERIFIED:",verify(args.bundle,args.expected))
elif args.cmd=="review":print("LOCAL REVIEW RECORDED:",review(args.bundle,args.record,args.reviewer,args.decision,args.reason))
else:print("LOCAL DEMO EXPORT VERIFIED:",release(args.bundle,args.record,args.out,args.expected))
