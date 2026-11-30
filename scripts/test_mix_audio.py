import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from mix_audio import load_intervals,envelope

class MixTests(unittest.TestCase):
    def test_hash_bound_and_merge(self):
        with tempfile.TemporaryDirectory() as d:
            voice=Path(d)/"voice.wav"; voice.write_bytes(b"test")
            p=Path(d)/"speech.json"
            data={"audio_sha256":hashlib.sha256(b"test").hexdigest(),"intervals":[{"start":0.2,"end":1},{"start":1.1,"end":2},{"start":3,"end":4}]}
            p.write_text(json.dumps(data))
            self.assertEqual(load_intervals(p,voice,5),[(0.2,2.0),(3.0,4.0)])
            voice.write_bytes(b"changed")
            with self.assertRaises(ValueError):load_intervals(p,voice,5)
    def test_reject_overlap(self):
        with tempfile.TemporaryDirectory() as d:
            v=Path(d)/"v";v.write_bytes(b"x");p=Path(d)/"p"
            p.write_text(json.dumps({"audio_sha256":hashlib.sha256(b"x").hexdigest(),"intervals":[{"start":1,"end":2},{"start":1.9,"end":3}]}))
            with self.assertRaises(ValueError):load_intervals(p,v,5)
    def test_approved_gains(self):
        music=10**(-11/20);duck=music*10**(-3/20)
        self.assertAlmostEqual(duck,10**(-14/20))
        self.assertIn("0.281838293126",envelope([(1,2)],music,duck))
        with self.assertRaises(ValueError):envelope([(1,2)],.1,.2)
if __name__=="__main__":unittest.main()
