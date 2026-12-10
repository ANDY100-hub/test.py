import tempfile, os, unittest
from crinet_sales import db, messages
from crinet_sales.scoring import score_lead

class T(unittest.TestCase):
    def test_flow(self):
        con = db.connect(os.path.join(tempfile.mkdtemp(), "t.db"))
        self.assertEqual(db.import_csv(con, "data/seed_leads.csv"), 13)
        self.assertEqual(db.import_csv(con, "data/seed_leads.csv"), 0)  # 중복 방지
        r = {"name": "A", "segment": "용접·금속가공", "employees": "120", "email": "a@b.c", "consent": "1"}
        self.assertGreater(score_lead(r), score_lead({"name": "B"}))
        self.assertTrue(messages.can_send_ad(r)); self.assertFalse(messages.can_send_ad({"consent": 0}))
        self.assertIn("수신", messages.email(r)[1])

class K(unittest.TestCase):
    def test_convert(self):
        from crinet_sales import kicox
        d = tempfile.mkdtemp(); src = os.path.join(d, "s.csv"); dst = os.path.join(d, "o.csv")
        open(src, "w", encoding="utf-8").write("기업명,주소,업종명,생산품,전화번호,종업원수\n가나표면처리,안산시 단원구,표면처리업,도금,031-000-0000,35명\n다라식품,안산시,식품,과자,,10\n")
        self.assertEqual(kicox.convert(src, dst), 2)
        self.assertEqual(kicox.convert(src, dst, only={"도장·도금"}), 1)
        self.assertEqual(kicox.classify("선박 블록 제조"), "조선·플랜트")
