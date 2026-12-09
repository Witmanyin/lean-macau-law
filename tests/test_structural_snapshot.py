import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from structural_snapshot import FORMAT, load_inputs, observations, pack, restore, save_inputs, unpack


class StructuralSnapshotTests(unittest.TestCase):
    def test_address_roundtrip_and_reject_out_of_range(self):
        c = (2, 652, 4, 3, 101)
        self.assertEqual(unpack(pack(c)), c)
        with self.assertRaises(ValueError):
            pack((0, 19, 0, 1000, 0))

    def test_alarms_are_recalculated_from_observations(self):
        enact = ("BL", 1, 0, 1993, False)
        src, dst = pack((0,89,0,0,0)), pack((0,19,0,3,0))
        obs = dict(bo_id="BL-1993", numeric_id=19930331, code="BL:1/1993", enact=enact,
                   language="cn", edition_scope="source_text", articles=[[src,1,[]]],
                   internal=[[src,dst]], external=[], relative=[])
        doc = restore(obs, {enact:0}, 1)
        self.assertEqual(len(doc["intFaults"]), 1)
        obs["articles"].append([pack((0,19,0,0,0)), 3, [dst]])
        zh = restore(obs, {enact:0}, 1)
        self.assertEqual(zh["intFaults"], [])
        self.assertNotIn("intFaults", observations(zh))
        pt = restore({**obs, "language":"pt"}, {enact:0}, 1)
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "test.gz"
            save_inputs(p, [enact], zh, pt, [], [], [])
            self.assertEqual(load_inputs(p), ([enact], zh, pt, [], [], []))


if __name__ == "__main__":
    unittest.main()
