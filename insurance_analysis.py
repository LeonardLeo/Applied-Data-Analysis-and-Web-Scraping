"""Aggregate insurance product analysis; missing values are not fabricated."""
from pathlib import Path
import re,json,hashlib
import numpy as np,pandas as pd
from scipy.stats import chi2_contingency,kruskal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"COURSE WORK - 1/coursework_1/Insurance_Data_and_Description_CW1.csv"
def amount(value):
    if pd.isna(value):return np.nan
    s=str(value).strip().replace(",","").upper()
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?K?",s):return np.nan
    return float(s[:-1])*1000 if s.endswith("K") else float(s)
def prepare(path=SOURCE):
    f=pd.read_csv(path,encoding="utf-8-sig")
    if f.ID.isna().any() or not f.ID.is_unique:raise ValueError("Invalid record identifiers")
    q={"rows":len(f),"missing_source":{c:int(f[c].isna().sum()) for c in f}}
    for c in ["Product","Profession","First Rate Paid"]:f[c]=f[c].astype("string").str.strip().replace("",pd.NA)
    f["Profession"]=f.Profession.replace("Executive emplyee","Executive employee")
    original=f["Contract sum"];f["Contract sum"]=original.map(amount)
    q["unparseable_amounts"]=int((original.notna()&f["Contract sum"].isna()).sum())
    f["Age"]=pd.to_numeric(f.Age,errors="coerce").where(lambda a:a.between(0,120))
    f["Age band"]=pd.cut(f.Age,[-1,16,24,29,39,49,59,120],labels=["0–16","17–24","25–29","30–39","40–49","50–59","60+"])
    f["Region"]=f.Region.astype("string")
    f["Closing month"]=pd.to_datetime(f["Closing Date"],format="%b-%y",errors="coerce").dt.to_period("M")
    q["unparseable_dates"]=int(f["Closing month"].isna().sum())
    return f,q
def association(f,a,b):
    tab=pd.crosstab(f[a],f[b]);chi,p,df,e=chi2_contingency(tab,correction=False)
    n=int(tab.to_numpy().sum());v=float(np.sqrt(chi/(n*min(tab.shape[0]-1,tab.shape[1]-1))))
    return {"n":n,"chi2":float(chi),"p":float(p),"df":int(df),"cramers_v":v,"expected_below_5":int((e<5).sum())}
def contract_test(f,c):
    g=[v["Contract sum"].dropna().to_numpy() for _,v in f.groupby(c,observed=True)]
    g=[x for x in g if len(x)>=5];h,p=kruskal(*g);n=sum(map(len,g))
    return {"n":n,"groups":len(g),"h":float(h),"p":float(p),"epsilon_squared":max(0,float((h-len(g)+1)/(n-len(g))))}
def run():
    f,q=prepare();out=ROOT/"results";out.mkdir(exist_ok=True)
    # no raw row output or identifiers; small count cells are suppressed
    product=f.groupby("Product",observed=True).agg(records=("ID","size"),amount_n=("Contract sum","count"),median_amount=("Contract sum","median"),first_paid_rate=("First Rate Paid",lambda x:x[x.isin(["Y","N"])].eq("Y").mean())).reset_index()
    product.to_csv(out/"product_summary.csv",index=False)
    tab=pd.crosstab(f["Age band"],f.Product);tab.where(tab>=10).to_csv(out/"age_product_counts.csv")
    region=pd.crosstab(f.Region,f.Product);region.where(region>=10).to_csv(out/"region_product_counts.csv")
    tests={"product_profession":association(f,"Product","Profession"),"product_region":association(f,"Product","Region"),"contract_by_product":contract_test(f,"Product"),"contract_by_profession":contract_test(f,"Profession")}
    # Holm multiplicity adjustment across the four prespecified tests
    ordered=sorted(tests,key=lambda k:tests[k]["p"]);prev=0
    for i,k in enumerate(ordered):
        prev=max(prev,min(1,tests[k]["p"]*(len(ordered)-i)));tests[k]["holm_p"]=prev
    report={"quality":q,"sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),"tests":tests,"product_summary":product.to_dict("records")}
    fig,ax=plt.subplots(figsize=(8,4.5),constrained_layout=True)
    ax.bar(product.Product,product.records,color="#173f62");ax.set(title="Recorded contracts by product",ylabel="Records");fig.savefig(out/"product_mix.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5),constrained_layout=True)
    tab.where(tab>=10).plot.bar(ax=ax);ax.set(title="Product counts by age band (cells under 10 suppressed)",ylabel="Records",xlabel="Age band");ax.tick_params(axis="x",rotation=0);fig.savefig(out/"age_product.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5),constrained_layout=True)
    ax.bar(product.Product,product.median_amount,color="#173f62");ax.set(title="Median contract sum by product",ylabel="Source amount units");fig.savefig(out/"median_amount.png",dpi=160);plt.close(fig)
    (out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");print(json.dumps(report,indent=2,allow_nan=False))
    from contract_review import run_review
    run_review(f,out)
if __name__=="__main__":run()
