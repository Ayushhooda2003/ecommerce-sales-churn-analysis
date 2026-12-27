"""Test which behaviours actually predict churn."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from config import CHARTS, TABLES

sns.set_theme(style="whitegrid")
df = pd.read_csv(TABLES / "churn_features.csv")
features = ["orders", "completed_orders", "recency_days", "spend", "discount_rate",
            "avg_rating", "return_rate", "cancel_rate", "delay_rate"]
overall = df.churned.mean() * 100

fig, axes = plt.subplots(2, 3, figsize=(15, 8), sharey=True)
show = ["orders", "recency_days", "spend", "avg_rating", "discount_rate", "delay_rate"]
for ax, col in zip(axes.flat, show):
    # rank() splits tied values evenly into four groups
    q = pd.qcut(df[col].rank(method="first"), 4, labels=["Low", "Q2", "Q3", "High"])
    rate = df.groupby(q, observed=False).churned.mean() * 100
    ax.bar(rate.index.astype(str), rate.values, color="#2e86c1")
    ax.axhline(overall, color="#c0392b", ls="--")
    ax.set(title=f"Churn % by {col}", ylim=(0, 100))
plt.tight_layout()
plt.savefig(CHARTS / "05_churn_drivers.png", dpi=150)
plt.close()

model = make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression(max_iter=1000))
cv = StratifiedKFold(5, shuffle=True, random_state=42)
prob = cross_val_predict(model, df[features], df.churned, cv=cv, method="predict_proba")[:, 1]
auc = roc_auc_score(df.churned, prob)

summary = pd.DataFrame({"metric": ["customers tested", "churn rate %", "model ROC-AUC"],
                        "value": [len(df), round(overall, 2), round(auc, 3)]})
summary.to_csv(TABLES / "churn_summary.csv", index=False)
compare = df.groupby("churned")[features].mean().T.round(3)
compare.columns = ["retained", "churned"]
compare.to_csv(TABLES / "churn_comparison.csv", index_label="feature")
(df.groupby("customer_segment").churned.mean() * 100).round(2).to_csv(
    TABLES / "churn_by_segment.csv")
print(summary.to_string(index=False))
print(compare.to_string())
