import json
import tempfile
import unittest
from app import create_app

class BouquetAppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".sqlite3")
        self.app = create_app({"TESTING": True, "DATABASE": self.tmp.name, "SECRET_KEY": "test"})
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.close()

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_save_and_retrieve(self):
        config = {"flowers":[{"id":"x","type":"garden-rose","color":"#b8324d","x":300,"y":200,"rotation":0,"scale":1}],"wrapping":"cream","greenery":False,"note":{"text":"Hello"},"background":"#ead8c5","gradient":None,"sparkles":False}
        response = self.client.post("/api/bouquets", json={"config":config})
        self.assertEqual(response.status_code, 201)
        public_id = response.get_json()["id"]
        fetched = self.client.get(f"/api/bouquets/{public_id}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.get_json()["config"]["note"]["text"], "Hello")
        self.assertEqual(self.client.get(f"/b/{public_id}").status_code, 200)

    def test_reject_twenty_one_stems(self):
        flowers=[{"type":"rose"} for _ in range(21)]
        response=self.client.post("/api/bouquets",json={"config":{"flowers":flowers}})
        self.assertEqual(response.status_code,400)

if __name__ == "__main__":
    unittest.main()
