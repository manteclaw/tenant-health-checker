import unittest
from tenant_health_checker import label

class T(unittest.TestCase):
    def test_healthy(self):
        r = label({"namespace": "a", "quota": 100, "used": 10, "keys": 1, "last_activity_days_ago": 1})
        self.assertEqual(r["status"], "healthy")
    def test_near_quota_and_no_key(self):
        r = label({"namespace": "b", "quota": 100, "used": 90, "keys": 0, "last_activity_days_ago": 1})
        self.assertIn("near-quota", r["issues"]); self.assertIn("no-key", r["issues"])
    def test_over_quota_critical(self):
        r = label({"namespace": "c", "quota": 10, "used": 11, "keys": 1, "last_activity_days_ago": 0})
        self.assertEqual(r["status"], "critical")
    def test_dormant_never_used(self):
        r = label({"namespace": "d", "quota": 100, "used": 0, "keys": 1, "last_activity_days_ago": 45})
        self.assertIn("dormant", r["issues"]); self.assertIn("never-used", r["issues"])

if __name__ == "__main__":
    unittest.main()
