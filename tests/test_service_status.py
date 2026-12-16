import unittest
from fixbyte_community.service_status import CLOSED, DELIVERED, READY, decorate, progress, status_group, status_label, transitions

STATUSES = [{"name": name, "order": i} for i, name in enumerate(("Teslim alındı", "İnceleniyor", "Müşteri onayı bekleniyor", "Onarım devam ediyor", READY, DELIVERED, "İptal edildi"))]

class ServiceStatusTests(unittest.TestCase):
    def test_label(self):
        self.assertEqual(status_label("Teslim alındı"), "Cihaz kabul edildi")
        self.assertEqual(status_label("custom"), "custom")
    def test_group(self):
        for status, expected in [("Teslim alındı", "active"), ("Müşteri onayı bekleniyor", "waiting"), (READY, "ready"), ("İptal edildi", "closed")]:
            self.assertEqual(status_group({"status": status}), expected)
        self.assertEqual(status_group({"status": DELIVERED, "delivered": True}), "done")
    def test_progress(self):
        self.assertEqual(progress({"status": "Teslim alındı"}, STATUSES), 0)
        self.assertEqual(progress({"status": READY}, STATUSES), 90)
        self.assertEqual(progress({"delivered": True}, STATUSES), 100)
        for status in CLOSED | {"unknown"}:
            self.assertIsNone(progress({"status": status}, STATUSES))
    def test_transitions(self):
        self.assertEqual(transitions({"status": READY, "delivered": True}, STATUSES), [])
        result = transitions({"status": READY}, list(reversed(STATUSES)))
        self.assertNotIn(DELIVERED, result)
        self.assertNotIn(READY, result)
        self.assertEqual(result[0], "Teslim alındı")
    def test_decorate_does_not_mutate_input(self):
        order = {"status": READY, "status_version": 2}
        self.assertEqual(decorate(order, STATUSES), {**order, "status_label": READY, "status_group": "ready", "progress": 90})
        self.assertEqual(order, {"status": READY, "status_version": 2})

if __name__ == "__main__":
    unittest.main()
