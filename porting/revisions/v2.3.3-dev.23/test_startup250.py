import unittest
from startup250 import *
class Startup(unittest.TestCase):
    def test_initial(self):
        src="call "+METER+"->getInitialBitrateEstimateForNetworkType(I)J"
        self.assertIn("cachedInitial250",initial(src))
        with self.assertRaises(ValueError):initial(src+src)
    def test_transfer(self):
        src=".registers 14\n    invoke-direct/range {v4 .. v9}, "+METER+"->maybeNotifyBandwidthSample(IJJ)V"
        self.assertIn("invoke-direct {p0, v5}",transfer(src))
        with self.assertRaises(ValueError):transfer(src.replace("v4","v3"))
    def test_threshold(self):
        src="Le/e/a/FlatUi191;->headroom235(IIIJF)Z\n0x1e8480"
        self.assertIn("0x7a120",threshold(src))
        with self.assertRaises(ValueError):threshold(src+src)
    def test_retry(self):
        src=".registers 9\n->page249(\n    const-wide/16 v1, 0x4b"
        self.assertIn("retry250",retry(src))
        with self.assertRaises(ValueError):retry(src.replace("0x4b","0x32"))
if __name__=="__main__":unittest.main()
