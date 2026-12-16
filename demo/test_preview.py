import os
import unittest
from datetime import timedelta

from fastapi.testclient import TestClient
from demo.app import app, database, ensure_indexes, now

ORIGIN = "https://demo.example.test"
HEADERS = {"Origin": ORIGIN, "X-FixByte-Demo": "1"}

@unittest.skipUnless(os.getenv("FIXBYTE_TEST_MONGO") == "1", "requires disposable CI MongoDB")
class PreviewIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.environ.get("MONGO_URL") != "mongodb://127.0.0.1:27017":
            raise RuntimeError("Refusing to test against a non-local database")
        os.environ.update(DB_NAME="fixbyte_community", PUBLIC_APP_URL=ORIGIN, FIXBYTE_ENABLE_DEMO="true")
        ensure_indexes()

    def setUp(self):
        database().preview_sessions.delete_many({})
        database().preview_limits.delete_many({})
        self.client = TestClient(app, base_url=ORIGIN)

    def start(self, client=None):
        r=(client or self.client).post("/api/demo/start", json={}, headers=HEADERS)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["orders"]

    def test_health_and_home(self):
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        self.assertIn("Demoyu aç", self.client.get("/").text)
        self.assertIn("no-store", self.client.get("/").headers["cache-control"])
        self.assertEqual(self.client.post("/api/auth/register", json={}).status_code, 404)

    def test_guard_and_isolation(self):
        self.assertEqual(self.client.post("/api/demo/start", json={}).status_code, 403)
        self.assertEqual(self.client.get("/api/demo").status_code, 401)
        first=self.start()
        self.assertEqual(first, self.start())
        other=TestClient(app, base_url=ORIGIN)
        second=self.start(other)
        self.assertNotEqual(first[0]["code"], second[0]["code"])
        self.assertEqual(database().preview_sessions.count_documents({}), 2)

    def test_status_tracking_and_qr(self):
        first=self.start()[0]
        path="/api/demo/orders/"+first["id"]+"/status"
        payload={"status":"Onarım devam ediyor","version":0}
        r=self.client.post(path,json=payload,headers=HEADERS)
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()["orders"][0]["status_version"],1)
        self.assertNotEqual(self.client.post(path,json=payload,headers=HEADERS).status_code,200)
        p="/api/demo/track/"+first["code"]
        public=self.client.get(p).json()
        self.assertEqual(public["status_label"],"Onarım yapılıyor")
        self.assertNotIn("customer",public)
        self.assertNotIn("price",public)
        image=self.client.get(p+"/qr")
        self.assertEqual(image.status_code,200)
        self.assertTrue(image.content.startswith(b"\x89PNG"))
        database().preview_sessions.update_many({}, {"$set":{"expires":now()-timedelta(seconds=1)}})
        self.assertEqual(self.client.get(p).status_code,404)
        self.assertEqual(self.client.get("/api/demo").status_code,401)

    def test_invalid_status_and_disabled(self):
        first=self.start()[0]
        self.assertEqual(self.client.post("/api/demo/orders/"+first["id"]+"/status",json={"status":"not allowed","version":0},headers=HEADERS).status_code,400)
        os.environ["FIXBYTE_ENABLE_DEMO"]="false"
        try:
            self.assertEqual(self.client.get("/api/health").status_code,503)
            self.assertEqual(self.client.post("/api/demo/start",json={},headers=HEADERS).status_code,503)
        finally:
            os.environ["FIXBYTE_ENABLE_DEMO"]="true"

if __name__ == "__main__":
    unittest.main()
