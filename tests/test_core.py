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
