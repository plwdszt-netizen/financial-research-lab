import unittest
from risk import summarize,recovery
class RiskTests(unittest.TestCase):
    def test_drawdown(self):
        r=summarize([100,120,90,110]); self.assertAlmostEqual(r['max_drawdown'],.25); self.assertAlmostEqual(r['total_return'],.1)
    def test_flat(self):
        self.assertEqual(summarize([100,100,100])['period_volatility'],0)
    def test_recovery(self):
        self.assertAlmostEqual(recovery(.2),.25)
    def test_invalid(self):
        for x in ([100,0],[100,float('nan')],[100]):
            with self.assertRaises(ValueError): summarize(x)
    def test_monotonic(self):
        self.assertEqual(summarize([100,110,120])['max_drawdown'],0)
if __name__=='__main__': unittest.main()
