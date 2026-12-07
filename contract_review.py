"""Descriptive contract review: compare payment status on a common year mix."""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

PRODUCTS=["Life","Health","Car","Household"]
YEARS=list(range(1991,1997))
COLORS={"Life":"#173f62","Health":"#bd752e","Car":"#6f8ba0","Household":"#8a5d64"}
INK="#182c40"
MIN_CELL=10

def payment_summary(frame):
    status=frame["First Rate Paid"].str.upper()
    rows=[]
    for product in PRODUCTS:
        g=frame[frame.Product.eq(product)]
        s=status.loc[g.index]
        known=s.isin(["Y","N"])
        rows.append({"product":product,"records":len(g),"known":int(known.sum()),
            "paid":int(s.eq("Y").sum()),"unpaid":int(s.eq("N").sum()),
            "unknown":int((~known).sum()),"paid_share":float(s.eq("Y").sum()/known.sum()) if known.sum() else None})
    return pd.DataFrame(rows)

def year_comparison(frame):
    f=frame.assign(year=frame["Closing month"].dt.year, status=frame["First Rate Paid"].str.upper())
    f=f[f.year.isin(YEARS)&f.Product.isin(PRODUCTS)&f.status.isin(["Y","N"])].copy()
    f["paid"]=f.status.eq("Y")
    t=f.groupby(["year","Product"],observed=True).paid.agg(["size","sum"]).reindex(pd.MultiIndex.from_product([YEARS,PRODUCTS],names=["year","Product"])).fillna(0)
    if (t["size"]<MIN_CELL).any():
        raise ValueError("Insufficient product-year coverage for standardisation")
    t=t.rename(columns={"size":"known","sum":"paid"})
    t["known"]=t.known.astype(int);t["paid"]=t.paid.astype(int)
    t["rate"]=t.paid/t.known
    weights=t.known.groupby(level="year").sum()
    weights=weights/weights.sum()
    t["year_weight"]=t.index.get_level_values("year").map(weights)
    rows=[]
    for p in PRODUCTS:
        g=t.xs(p,level="Product")
        rows.append({"product":p,"known":int(g.known.sum()),"paid":int(g.paid.sum()),
            "raw":float(g.paid.sum()/g.known.sum()),"standardised":float((g.rate*g.year_weight).sum())})
    return t.reset_index(),pd.DataFrame(rows)

def value_summary(frame):
    rows=[]
    for p in PRODUCTS:
        g=frame.loc[frame.Product.eq(p),"Contract sum"].dropna()
        q=g.quantile([.1,.25,.5,.75,.9])
        rows.append({"product":p,"n":len(g),"p10":float(q.loc[.1]),"p25":float(q.loc[.25]),
            "median":float(q.loc[.5]),"p75":float(q.loc[.75]),"p90":float(q.loc[.9])})
    return pd.DataFrame(rows)

def age_mix(frame):
    t=pd.crosstab(frame["Age band"],frame.Product).reindex(columns=PRODUCTS,fill_value=0)
    totals=t.sum(axis=1)
    # Suppress the entire age band if any product cell is below ten.
    keep=t.min(axis=1).ge(MIN_CELL)
    return t.loc[keep].div(totals.loc[keep],axis=0), totals.loc[keep]

def render(payment,annual,adjusted,values,mix,totals,out):
    fig=plt.figure(figsize=(13.5,8),facecolor="#f7f8fa")
    fig.text(.06,.94,"CONTRACT REGISTER   /   1990–1996",fontsize=12,weight="bold",color=INK)
    fig.text(.06,.87,"First payment status across the product portfolio",fontsize=24,weight="bold",color=INK)
    fig.text(.06,.82,"Known payment statuses only. Full calendar years 1991–1996 used for time comparisons.",fontsize=11,color=INK)
    ax=fig.add_axes([.08,.24,.51,.49],facecolor="white")
    for p in PRODUCTS:
        g=annual[annual.Product.eq(p)]
        ax.plot(g.year,g.rate,marker="o",lw=2.3,color=COLORS[p],label=p)
    ax.set_xticks(YEARS);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_ylim(0,1)
    ax.set_ylabel("Share recorded as paid");ax.grid(axis="y",alpha=.16);ax.spines[["top","right"]].set_visible(False)
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.13),ncol=4,frameon=False)
    ax.set_title("01   Annual payment status",loc="left",color=INK,weight="bold",pad=12)
    ax2=fig.add_axes([.67,.24,.27,.49],facecolor="white")
    for i,r in enumerate(adjusted.itertuples()):
        ax2.plot([r.raw,r.standardised],[i,i],lw=2,color="#b9c2c8")
        ax2.scatter(r.raw,i,facecolors="white",edgecolors=COLORS[r.product],s=80,lw=1.8,zorder=3)
        ax2.scatter(r.standardised,i,marker="D",color=COLORS[r.product],s=35,zorder=4)
    ax2.set_yticks(range(4),adjusted["product"]);ax2.invert_yaxis()
    ax2.set_xlim(0,.7);ax2.xaxis.set_major_formatter(PercentFormatter(1));ax2.grid(axis="x",alpha=.15)
    for i,r in enumerate(adjusted.itertuples()):
        ax2.text(.68,i,f"{100*(r.standardised-r.raw):+.1f} pp",ha="right",va="center",fontsize=10,color=INK)
    ax2.set_xticks(np.arange(0,.61,.2))
    ax2.spines[["top","right"]].set_visible(False);ax2.set_xlabel("Share recorded as paid")
    ax2.set_title("02   Common year mix",loc="left",color=INK,weight="bold",pad=12)
    fig.text(.67,.15,"○ Raw   ◆ Standardised   |   Difference",fontsize=10,color=INK)
    fig.text(.06,.065,"The status is a recorded first-payment flag, not a time-to-payment measure or a retention outcome.\nYear standardisation adjusts closing-year mix only; payment observation dates are unavailable.",fontsize=10,color=INK)
    fig.savefig(out/"payment_review.png",dpi=160);plt.close(fig)
    fig=plt.figure(figsize=(13.5,7.8),facecolor="#f7f8fa")
    fig.text(.06,.94,"CONTRACT REGISTER   /   PRODUCT MIX",fontsize=12,weight="bold",color=INK)
    fig.text(.06,.87,"Contract values and age composition",fontsize=25,weight="bold",color=INK)
    fig.text(.06,.82,"Health contracts have the highest median recorded sum; product composition differs by age band.",fontsize=11,color=INK)
    ax=fig.add_axes([.09,.25,.42,.49],facecolor="white")
    for i,r in enumerate(values.itertuples()):
        ax.plot([r.p10,r.p90],[i,i],lw=2,color=COLORS[r.product],alpha=.6)
        ax.plot([r.p25,r.p75],[i,i],lw=11,color=COLORS[r.product],solid_capstyle="butt")
        ax.scatter(r.median,i,c="white",edgecolors=INK,s=55,zorder=4)
    ax.set_yticks(range(4),values["product"]);ax.invert_yaxis();ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Contract sum (source units)");ax.grid(axis="x",alpha=.2);ax.spines[["top","right"]].set_visible(False)
    ax.set_title("03   Distribution of contract sums",loc="left",color=INK,weight="bold",pad=12)
    ax2=fig.add_axes([.63,.25,.31,.49],facecolor="white")
    left=np.zeros(len(mix))
    for p in PRODUCTS:
        v=mix[p].to_numpy();ax2.barh(range(len(mix)),v,left=left,color=COLORS[p],label=p,height=.65);left+=v
    ax2.set_yticks(range(len(mix)),[str(x) for x in mix.index]);ax2.invert_yaxis()
    ax2.set_xlim(0,1);ax2.xaxis.set_major_formatter(PercentFormatter(1))
    ax2.set_xlabel("Share of records with a known product");ax2.spines[["top","right"]].set_visible(False)
    ax2.set_title("04   Product mix within age bands",loc="left",color=INK,weight="bold",pad=12)
    ax2.legend(loc="upper center",bbox_to_anchor=(.5,-.13),ncol=2,frameon=False,fontsize=9)
    fig.text(.09,.15,"Thin line: 10th–90th percentile.\nThick line: middle 50%. Dot: median.",fontsize=10,color=INK)
    fig.text(.06,.06,"Currency is not established. Age bands are descriptive; bands with any product cell below ten are omitted.",fontsize=10,color=INK)
    fig.savefig(out/"contract_review.png",dpi=160);plt.close(fig)

def run_review(frame,out):
    p=payment_summary(frame);a,z=year_comparison(frame);v=value_summary(frame);m,n=age_mix(frame)
    p.to_csv(out/"payment_by_product.csv",index=False)
    a.to_csv(out/"payment_by_year_product.csv",index=False)
    z.to_csv(out/"payment_year_standardised.csv",index=False)
    v.to_csv(out/"contract_quantiles.csv",index=False)
    m.to_csv(out/"age_product_shares.csv")
    report={"payment":json.loads(p.to_json(orient="records")),"annual":json.loads(a.to_json(orient="records")),
        "adjusted":json.loads(z.to_json(orient="records")),"values":json.loads(v.to_json(orient="records")),
        "age_mix":json.loads(m.reset_index().to_json(orient="records")),
        "year_start":int(frame["Closing month"].dt.year.min()),"year_end":int(frame["Closing month"].dt.year.max()),
        "unknown_product":int(frame.Product.isna().sum()),"known_status":int(frame["First Rate Paid"].isin(["Y","N"]).sum())}
    (out/"contract_review.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("CONTRACT_REVIEW "+json.dumps(report,allow_nan=False),flush=True)
    render(p,a,z,v,m,n,out)
