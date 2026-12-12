"""Build the LaTeX tables for the Part 3 report from the CSVs written by notebooks 10 and 11.

Run from the project root after the notebooks:  python reports/assignment3/make_tables.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
A3 = ROOT / "outputs" / "assignment3"
OUT = ROOT / "reports" / "assignment3" / "tables"
OUT.mkdir(parents=True, exist_ok=True)


def tex(s):
    return (str(s).replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("%", r"\%")
            .replace("&", r"\&").replace("{", r"\{").replace("}", r"\}").replace("#", r"\#").replace("->", r"$\rightarrow$")
            .replace("<", r"$<$").replace(">", r"$>$").replace("..", "--"))


def write(name, body):
    (OUT / name).write_text(body + "\n")
    print("wrote", name)


# ---------------------------------------------------------------- clustering results
cr = pd.read_csv(A3 / "clustering_results.csv")
rows = "\n".join(
    f"{r.method} & {tex(r.settings)} & {r.clusters} & {r.noise_pct:.1f} & {r.silhouette:.3f} & {r.davies_bouldin:.3f}\\\\"
    for r in cr.itertuples())
write("clustering_results.tex", r"""\begin{tabular}{@{}llrrrr@{}}\toprule
Clustering method & Settings & Clusters & Noise (\%) & Silhouette & Davies--Bouldin\\\midrule
""" + rows + r"""
\bottomrule\end{tabular}""")

# ---------------------------------------------------------------- cluster profile + readmission
prof = pd.read_csv(A3 / "cluster_profiles.csv", dtype={"cluster": str})
rd = pd.read_csv(A3 / "cluster_readmission.csv")
rd["cluster"] = rd["cluster"].astype(str)
names = {("K-means", "0"): "Younger, low-utilisation", ("K-means", "1"): "Recurrent admitters",
         ("K-means", "2"): "Metabolic / abnormal labs", ("K-means", "3"): "Long, intensive stays",
         ("DBSCAN", "0"): "No prior admissions", ("DBSCAN", "1"): "Previously admitted",
         ("DBSCAN", "-1"): "Noise (atypical)"}
lines = []
for method in ["K-means", "DBSCAN"]:
    p = prof[prof.method == method].set_index("cluster")
    order = [c for c in p.index if c != "All"]
    order = sorted(order, key=lambda c: (c == "-1", int(c)))
    for c in order:
        r = p.loc[c]
        q = rd[(rd.method == method) & (rd.cluster == c)].iloc[0]
        label = "noise" if c == "-1" else c
        lines.append(
            f"{method} {label} & {tex(names[(method, c)])} & {r.share_pct:.1f} & {r.Age:.0f} & "
            f"{r['Prior admissions']:.0f} & {r['Length of stay (days)']:.0f} & {r.Medications:.0f} & "
            f"{r.Diagnoses:.0f} & {r['Mean glucose (mg/dL)']:.0f} & {r['Abnormal lab fraction']:.2f} & "
            f"{q.rate_pct:.1f} [{q.wilson_lo_pct:.1f}, {q.wilson_hi_pct:.1f}]\\\\")
    lines.append(r"\addlinespace")
allr = prof[(prof.method == "K-means") & (prof.cluster == "All")].iloc[0]
overall = rd.readmitted[rd.method == "K-means"].sum() / rd.n[rd.method == "K-means"].sum() * 100
lines.append(f"All & Training set & 100 & {allr.Age:.0f} & {allr['Prior admissions']:.0f} & "
             f"{allr['Length of stay (days)']:.0f} & {allr.Medications:.0f} & {allr.Diagnoses:.0f} & "
             f"{allr['Mean glucose (mg/dL)']:.0f} & {allr['Abnormal lab fraction']:.2f} & {overall:.1f}\\\\")
write("cluster_profiles.tex", r"""\begin{tabular}{@{}llrrrrrrrrl@{}}\toprule
Cluster & Profile & \% & Age & Prior & LOS & Meds & Dx & Glucose & Abn.\ lab & Readmit \% [95\% CI]\\\midrule
""" + "\n".join(lines) + r"""
\bottomrule\end{tabular}""")

# ---------------------------------------------------------------- classification results
res = pd.read_csv(A3 / "classification_results.csv")
def cell(r, m):
    return f"{r[m]:.3f}" if r[m + '_sd'] == 0 else f"{r[m]:.3f} $\\pm$ {r[m + '_sd']:.3f}"
rows = "\n".join(
    f"{r['model']} & {cell(r, 'precision')} & {cell(r, 'recall')} & {cell(r, 'f1')} & "
    f"{cell(r, 'accuracy')} & {cell(r, 'average_precision')}\\\\"
    for _, r in res.iterrows())
write("classification_results.tex", r"""\begin{tabular}{@{}lccccc@{}}\toprule
Classification model & Precision & Recall & F1 & Accuracy & AP\\\midrule
""" + rows + r"""
\bottomrule\end{tabular}""")

# ---------------------------------------------------------------- method specification
env = pd.read_csv(A3 / "environment.csv", index_col=0)["value"]
ct = pd.read_csv(A3 / "clustering_timing.csv").set_index("model")
cf = pd.read_csv(A3 / "clustering_features.csv")
cs = pd.read_csv(A3 / "clustering_results.csv").set_index("method")
spec_c = pd.read_csv(A3 / "method_spec_classification.csv", index_col=0)
hw = f"{env['OS']}, {env['CPU cores (physical/logical)']} cores, {env['RAM (GB)']} GB RAM, CPU only"
robust = ", ".join(cf.feature[cf.scaler == "RobustScaler"])
kset = cs.loc["K-means", "settings"]; dset = cs.loc["DBSCAN", "settings"]
k = int(cs.loc["K-means", "clusters"])
eps = dset.split(",")[0].split("=")[1]; ms = dset.split(",")[1].split("=")[1]
spec = {
    "K-means": {
        "Algorithm and library version": f"KMeans (k-means++), scikit-learn {env['scikit-learn']}",
        "Input features": f"{len(cf)} numeric (Appendix A)",
        "Preprocessing in pipeline": f"median impute; z-score (7 features), robust scaling ({robust})",
        "Hyperparameters searched -> chosen": f"k = 2..10 (n_init = 10) -> k = {k}; stability: 10 single starts",
        "Imbalance handling and threshold": "not applicable (unsupervised; target not used)",
        "Training time and hardware": f"{ct.loc['K-means','final_fit_time_s']:.2f} s final fit; search {ct.loc['K-means','search_time_s']:.0f} s; {hw}",
        "Saved model file": "kmeans_pipeline.joblib",
    },
    "DBSCAN": {
        "Algorithm and library version": f"DBSCAN (Euclidean), scikit-learn {env['scikit-learn']}",
        "Input features": f"{len(cf)} numeric (same as K-means)",
        "Preprocessing in pipeline": "same as K-means",
        "Hyperparameters searched -> chosen": f"eps 0.8..1.8 (step 0.2) x min_samples {{16, 24, 32}} (18) -> eps = {eps}, min_samples = {ms}",
        "Imbalance handling and threshold": "not applicable (unsupervised; target not used)",
        "Training time and hardware": f"{ct.loc['DBSCAN','final_fit_time_s']:.2f} s final fit; grid {ct.loc['DBSCAN','search_time_s']:.0f} s; same hardware",
        "Saved model file": "dbscan_pipeline.joblib",
    },
}
for m in ["Logistic regression", "Random forest"]:
    spec[m] = spec_c[m].to_dict()
    spec[m]["Saved model file"] = spec[m]["Saved model file"].split("/")[-1]
    spec[m]["Training time and hardware"] = spec[m]["Training time and hardware"].split("; " + env["OS"])[0] + "; same hardware"
items = list(spec["K-means"].keys())
body = "\n".join(
    f"{tex(item).replace('Hyperparameters', r'Hyper\-parameters')} & " + " & ".join(tex(spec[m][item]).replace(r"\_", r"\_\allowbreak{}") for m in spec) + r"\\" + ("\\midrule" if i < len(items) - 1 else "")
    for i, item in enumerate(items))
write("method_spec.tex", r"""\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash\bfseries}p{2.3cm}*{4}{>{\raggedright\arraybackslash}X}@{}}\toprule
Item & K-means & DBSCAN & Logistic regression & Random forest\\\midrule
""" + body + r"""
\bottomrule\end{tabularx}""")

# ---------------------------------------------------------------- appendix feature lists
feats = pd.read_csv(A3 / "classification_features.csv")
groups = []
for t in ["numeric", "binary", "categorical"]:
    f = feats.feature[feats.type == t].tolist()
    groups.append(f"\\textbf{{{t.capitalize()} ({len(f)}):}} " + ", ".join(r"\texttt{" + tex(x).replace(r"\_", r"\_\allowbreak{}") + "}" for x in f) + ".")
write("classification_features.tex", "\n\n".join(groups))
write("clustering_features.tex", ", ".join(r"\texttt{" + tex(x).replace(r"\_", r"\_\allowbreak{}") + "}" for x in cf.feature) + ".")
