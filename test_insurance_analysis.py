import unittest
import numpy as np
from insurance_analysis import amount,prepare,association
class Tests(unittest.TestCase):
    def test_amount_formats(self):
        for x,y in [("4K",4000),("1.5k",1500),("12,000",12000),("500",500)]:self.assertEqual(amount(x),y)
        self.assertTrue(np.isnan(amount("bad")))
    def test_original_data(self):
        f,q=prepare();self.assertEqual(len(f),14845);self.assertEqual(q["unparseable_amounts"],0);self.assertEqual(f.Product.isna().sum(),11)
    def test_effect_size(self):
        f,_=prepare();r=association(f,"Product","Profession");self.assertTrue(0<=r["cramers_v"]<=1);self.assertLessEqual(r["n"],len(f))
if __name__=="__main__":unittest.main()
