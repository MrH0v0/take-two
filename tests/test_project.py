"""Run from the project root. No GPU, archive downloads or generated files needed."""
import json
import subprocess
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from camera import camera
from shape import flower, guides, shape


class Film(unittest.TestCase):
    def test_exposures(self):
        info = self.probe("stock/exposures.mp4")
        self.assertEqual(info["avg_frame_rate"], "24/1")
        self.assertEqual(int(info["nb_frames"]), 1440)
        self.assertEqual((info["width"], info["height"]), (256, 144))
        self.assertAlmostEqual(float(info["duration"]), 60, places=2)

    def test_sound(self):
        audio = self.probe("stock/again.m4a")
        self.assertEqual(audio["channels"], 2)
        self.assertAlmostEqual(float(audio["duration"]), 54, places=2)

    @staticmethod
    def probe(path):
        return json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        ))["streams"][0]

    def test_camera(self):
        for t in (0., 5.5, 7.5, 13.5, 16., 20., 23.5, 26., 30., 36., 42.66, 46.28, 48.03, 53.96):
            c = camera(t)
            basis = np.array([c[k] for k in ("rightV", "upV", "front")])
            np.testing.assert_allclose(basis @ basis.T, np.eye(3), atol=1e-6)
            self.assertGreater(c["focus"], 0)

    def test_mesh_transitions(self):
        with Image.open("assets/eleven.png") as image:
            mask = np.asarray(image.resize((45, 32), Image.Resampling.LANCZOS)) > 126
        for t in (1., 11.5, 14., 21.4, 23.75, 27.79, 42.65, 42.66, 44.7, 46.27, 46.28, 48.7, 53.9):
            with self.subTest(time=t):
                meshes = shape(t, camera(t)["shot"], mask)
                self.assertTrue(meshes)
                for vertices, faces in meshes:
                    self.assertEqual(vertices.shape[1], 10)
                    self.assertTrue(np.isfinite(vertices).all())
                    self.assertEqual(faces.size % 3, 0)
                    self.assertGreaterEqual(int(faces.min()), 0)
                    self.assertLess(int(faces.max()), len(vertices))

    def test_petals_and_rails(self):
        path, width, u, normal = flower(42.65, fields=True)
        self.assertEqual(path.shape, (11, 284, 3))
        self.assertTrue((np.diff(u, axis=1) > 0).all())
        rails = guides()
        self.assertEqual(rails.shape, (6, 2, 284, 2))
        self.assertTrue((np.linalg.norm(rails[:, 0]-rails[:, 1], axis=-1) > 0).all())

    def test_archive_inventory(self):
        shots = json.loads(Path("sources.json").read_text("utf8"))
        self.assertEqual(len(shots), 57)
        self.assertEqual(len({x["plate"] for x in shots}), len(shots))
        motion = {x["plate"]: x["frames"] for x in shots if "sequence" in x}
        self.assertEqual(motion, {"s2": 96, "s4": 96, "s7": 96})
        self.assertEqual(len(json.loads(Path("stock/instruments.json").read_text("utf8"))), 87)


if __name__ == "__main__":
    unittest.main()
