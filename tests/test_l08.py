from pathlib import Path
import csv
import unittest
from src import l08


class EchoTests(unittest.TestCase):
    def test_request(self):
        self.assertEqual(l08.QUERY, bytes.fromhex("01 03 01 23 00 06 35 fe"))

    def test_frame(self):
        frame = bytes.fromhex("01 03 0c 02 bd ff fd ff fd 09 2c 00 00 00 00 9c 2a")
        self.assertEqual(l08.decode(frame), (701, 65533, 65533, 2348, 0, 0))
        self.assertIsNone(l08.decode(frame[:-1]))
        self.assertIsNone(l08.decode(frame[:-1] + bytes([0])))

    def test_replay(self):
        root = Path(__file__).resolve().parents[1] / "data/raw"
        for name, expected in {"vertical_30s": (300,299,298,2,0),
                               "plate_20cm": (50,49,46,0,0),
                               "plate_40cm": (50,49,45,2,0),
                               "no_plate_unknown_distance": (50,49,0,0,0),
                               "water_echo": (50,49,0,0,0),
                               "echo_slow": (61,60,0,0,0)}.items():
            with self.subTest(name=name), (root / (name + ".csv")).open() as f:
                rows = [r for r in csv.DictReader(f) if bytes.fromhex(r["tx"]) == l08.QUERY]
                good = []
                for r in rows:
                    values = l08.decode(bytes.fromhex(r["rx"]))
                    self.assertEqual(values is not None, r["valid"] == "True")
                    if values:
                        self.assertEqual(values, tuple(int(r[k]) for k in l08.FIELDS[5:]))
                        good.append(values)
                counts = [sum(50 <= v[i] <= 8000 for v in good) for i in range(3)]
                self.assertEqual((len(rows), len(good), *counts), expected)
