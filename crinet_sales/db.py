import csv, sqlite3
from datetime import date
from .config import DB_PATH, STAGES
from .scoring import score_lead

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, segment TEXT DEFAULT '기타', region TEXT DEFAULT '',
 contact TEXT DEFAULT '', email TEXT DEFAULT '', phone TEXT DEFAULT '', source TEXT DEFAULT '',
 note TEXT DEFAULT '', employees INTEGER DEFAULT 0, consent INTEGER DEFAULT 0,
 stage TEXT DEFAULT '발굴', score INTEGER DEFAULT 0, next_action TEXT DEFAULT '', next_date TEXT DEFAULT '',
 created TEXT, UNIQUE(name, region));
CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY, lead_id INTEGER, at TEXT, kind TEXT, body TEXT);
"""

def connect(path=None):
    con = sqlite3.connect(path or DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con

def import_csv(con, path):
    n = 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            r = {k: (v or "").strip() for k, v in r.items()}
            if not r.get("name"):
                continue
            r["employees"] = int(r.get("employees") or 0)
            r["consent"] = 1 if r.get("consent", "").lower() in ("1", "y", "yes", "true", "동의") else 0
            r["score"] = score_lead(r)
            cur = con.execute(
                """INSERT OR IGNORE INTO leads(name,segment,region,contact,email,phone,source,note,employees,consent,score,created)
                   VALUES(:name,:segment,:region,:contact,:email,:phone,:source,:note,:employees,:consent,:score,:created)""",
                {**{k: r.get(k, "") for k in ("name", "segment", "region", "contact", "email", "phone", "source", "note")},
                 "employees": r["employees"], "consent": r["consent"], "score": r["score"], "created": date.today().isoformat()})
            n += cur.rowcount
    con.commit()
    return n

def set_stage(con, lead_id, stage):
    if stage not in STAGES:
        raise ValueError(f"단계는 {STAGES} 중 하나")
    con.execute("UPDATE leads SET stage=? WHERE id=?", (stage, lead_id))
    log(con, lead_id, "stage", stage)

def log(con, lead_id, kind, body):
    con.execute("INSERT INTO activity(lead_id,at,kind,body) VALUES(?,?,?,?)", (lead_id, date.today().isoformat(), kind, body))
    con.commit()
