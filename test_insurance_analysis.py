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
    def test_payment_denominator(self):
        import pandas as pd
        from contract_review import payment_summary
        f=pd.DataFrame({"Product":["Life"]*4,"First Rate Paid":pd.Series(["Y","N",None,"unknown"],dtype="string")})
        r=payment_summary(f).iloc[0]
        self.assertEqual(r.known,2);self.assertEqual(r.unknown,2);self.assertEqual(r.paid_share,.5)
    def test_year_standardisation(self):
        from contract_review import year_comparison,YEARS,PRODUCTS
        f,_=prepare();a,z=year_comparison(f)
        self.assertEqual(len(a),len(YEARS)*len(PRODUCTS))
        self.assertTrue((a.known>=10).all())
        base=f[f["Closing month"].dt.year.isin(YEARS)&f.Product.isin(PRODUCTS)&f["First Rate Paid"].isin(["Y","N"])]
        weights=base.groupby(base["Closing month"].dt.year).size()/len(base)
        for p in PRODUCTS:
            sub=base[base.Product.eq(p)]
            rates=sub.groupby(sub["Closing month"].dt.year)["First Rate Paid"].apply(lambda x:x.eq("Y").mean())
            result=z[z["product"].eq(p)].iloc[0]
            self.assertAlmostEqual(result.standardised,float((rates*weights).sum()))
            self.assertEqual(result.known,len(sub))
        self.assertEqual(int(a.known.sum()),len(base))
        self.assertAlmostEqual(a.groupby("year").year_weight.first().sum(),1)
        self.assertTrue((a.paid<=a.known).all())
        self.assertEqual(int(a.paid.sum()),int(base["First Rate Paid"].eq("Y").sum()))
        for row in z.itertuples():
            self.assertAlmostEqual(row.raw,row.paid/row.known)
        from contract_review import payment_summary
        p=payment_summary(f)
        self.assertEqual(int(p.records.sum()),len(f)-int(f.Product.isna().sum()))
        self.assertEqual(int(p.known.sum()),int(p.paid.sum()+p.unpaid.sum()))
    def test_value_and_age_mix(self):
        from contract_review import value_summary,age_mix
        f,_=prepare();v=value_summary(f);m,n=age_mix(f)
        self.assertTrue(((v.p10<=v.p25)&(v.p25<=v["median"])&(v["median"]<=v.p75)&(v.p75<=v.p90)).all())
        np.testing.assert_allclose(m.sum(axis=1),1)
        self.assertTrue((m.mul(n,axis=0)>=9.999999).all().all())
if __name__=="__main__":unittest.main()
