"""
Run with:  venv\\Scripts\\python.exe -m unittest discover tests
Uses a throwaway in-memory database and stubs the Meshy call, so it never touches dev.db or Meshy credits.
"""
import io
import os
import unittest
from unittest.mock import patch

# Must be set before the app is imported, because Config reads it at import time.
os.environ["DATABASE_URL"] = "sqlite://"

from app import create_app
from app.db import db
from app.models.generation import Generation
from app.models.iteration import Iteration


class UploadRouteTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        self.created_files = []
        # The route looks up generate_sculpture in its own module, so stub it there.
        stub = patch("app.routes.generation_routes.generate_sculpture",
                     return_value={"sculpture_url": "test.glb", "stl_url": "test.stl"})
        stub.start()
        self.addCleanup(stub.stop)

    def tearDown(self):
        for path in self.created_files:
            if path and os.path.exists(path):
                os.remove(path)

    def new_generation(self):
        self.client.set_cookie("session_id", "test")
        return int(self.client.post("/api/generation").data)

    def upload(self, generation_id, filename, content=b"fake image bytes"):
        return self.client.post(
            f"/api/generation/{generation_id}/upload",
            data={"image": (io.BytesIO(content), filename)},
            content_type="multipart/form-data",
        )

    def test_upload_goes_straight_to_sculpture(self):
        gen_id = self.new_generation()
        response = self.upload(gen_id, "my dragon.jpg")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.created_files += [data["source_image_url"], data["sculpture_url"], data["stl_url"]]

        with self.app.app_context():
            gen = db.session.get(Generation, gen_id)
            self.assertEqual(gen.name, "my dragon")
            self.assertTrue(gen.source_image_url.endswith(".jpg"))
            self.assertNotIn("my dragon", gen.source_image_url)  # saved under a random name
            self.assertIsNotNone(gen.sculpted_at)
            self.assertEqual(Iteration.query.filter_by(generation_ID=gen_id).count(), 0)

    def test_rejects_wrong_file_type(self):
        response = self.upload(self.new_generation(), "notes.gif")
        self.assertEqual(response.status_code, 400)

    def test_rejects_missing_file(self):
        response = self.client.post(f"/api/generation/{self.new_generation()}/upload")
        self.assertEqual(response.status_code, 400)

    def test_rejects_generation_that_already_has_images(self):
        gen_id = self.new_generation()
        with self.app.app_context():
            db.session.add(Iteration(generation_ID=gen_id, image_url="x.png", prompt="p", iteration_order=1))
            db.session.commit()
        self.assertEqual(self.upload(gen_id, "a.png").status_code, 409)

    def test_rejects_second_upload(self):
        gen_id = self.new_generation()
        data = self.upload(gen_id, "a.png").get_json()
        self.created_files += [data["source_image_url"], data["sculpture_url"], data["stl_url"]]
        self.assertEqual(self.upload(gen_id, "b.png").status_code, 409)

    def test_rejects_files_over_10mb(self):
        response = self.upload(self.new_generation(), "big.png", b"0" * (10 * 1024 * 1024 + 1))
        self.assertEqual(response.status_code, 413)

    def test_unknown_generation_is_404(self):
        self.assertEqual(self.upload(99999, "a.png").status_code, 404)


if __name__ == "__main__":
    unittest.main()
