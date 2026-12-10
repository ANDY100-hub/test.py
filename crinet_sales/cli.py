import argparse, json, sys
from . import db, messages
from .config import STAGES
from .scoring import explain

def main(argv=None):
    ap = argparse.ArgumentParser(prog="crinet", description="크리넷 산업용마스크 영업 자동화")
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("import"); a.add_argument("csv")
    sp.add_parser("list")
    a = sp.add_parser("draft"); a.add_argument("id", type=int); a.add_argument("--channel", choices=["email", "sms", "call"], default="email")
    a = sp.add_parser("stage"); a.add_argument("id", type=int); a.add_argument("stage", choices=STAGES)
    a = sp.add_parser("why"); a.add_argument("id", type=int)
    sp.add_parser("report")
    a = sp.add_parser("convert"); a.add_argument("src"); a.add_argument("dst"); a.add_argument("--source", default="산업단지 입주기업"); a.add_argument("--only", nargs="*", help="남길 세그먼트")
    a = sp.add_parser("bids"); a.add_argument("json")
    args = ap.parse_args(argv)
    if args.cmd == "convert":
        from . import kicox
        print(f"{kicox.convert(args.src, args.dst, args.source, set(args.only) if args.only else None)}건 변환"); return 0
    con = db.connect()
    if args.cmd == "import":
        print(f"{db.import_csv(con, args.csv)}건 신규 등록")
    elif args.cmd == "list":
        for r in con.execute("SELECT * FROM leads ORDER BY score DESC"):
            print(f"{r['id']:>3} {r['score']:>3}점 [{r['stage']}] {r['name']} / {r['segment']} / {r['region']}")
    elif args.cmd == "draft":
        r = dict(con.execute("SELECT * FROM leads WHERE id=?", (args.id,)).fetchone())
        if args.channel in ("email", "sms") and not messages.can_send_ad(r):
            print("※ 수신동의 없음: 광고성 이메일·문자 발송 불가. 전화/방문 스크립트를 사용하세요.\n")
        if args.channel == "email":
            s, b = messages.email(r); print("제목:", s, "\n\n" + b)
        elif args.channel == "sms":
            print(messages.sms(r))
        else:
            print("\n".join(messages.call_script(r)))
        db.log(con, r["id"], "draft", args.channel)
    elif args.cmd == "stage":
        db.set_stage(con, args.id, args.stage); print("변경 완료")
    elif args.cmd == "why":
        for k, v in explain(dict(con.execute("SELECT * FROM leads WHERE id=?", (args.id,)).fetchone())):
            print(f"{k}: +{v}")
    elif args.cmd == "report":
        for st in STAGES:
            n = con.execute("SELECT COUNT(*) FROM leads WHERE stage=?", (st,)).fetchone()[0]
            print(f"{st:<8}{n}")
    elif args.cmd == "bids":
        for b in sorted(json.load(open(args.json, encoding="utf-8")), key=lambda x: x["deadline"]):
            print(f"{b['deadline'][:10]} {b['title']} / {b['agency']} / {b.get('estimated_price_krw','-'):,}원\n   {b['url']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
