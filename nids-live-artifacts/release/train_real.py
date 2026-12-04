"""Train ResFlowNet on the real CIC-IDS2017 flow table (Network-Flows/CICIDS_Flow.parquet).
Outputs go to ./release : best_nids_model.pth, scaler.joblib, label_encoder.joblib, metrics.json
"""
import json, os, sys, time
import numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F, joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import f1_score, accuracy_score, classification_report
from model import ResFlowNet

EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 else 25
CAP = 100_000          # max flows per class (keeps rare classes whole)
BATCH = 512
torch.manual_seed(42); np.random.seed(42)
os.makedirs("release", exist_ok=True)

df = pd.read_parquet("data/Network-Flows/CICIDS_Flow.parquet")
cols = list(df.columns)
feats = ["source_port", "destination_port"] + cols[cols.index("Flow Duration"):cols.index("attack_label")]
assert len(feats) == 78, len(feats)
df = df[feats + ["attack_label"]]
df[feats] = df[feats].replace([np.inf, -np.inf], np.nan)
df = df.dropna().drop_duplicates()
print("rows after cleaning:", len(df)); print(df.attack_label.value_counts().to_string(), flush=True)
df = pd.concat([g.sample(min(len(g), CAP), random_state=42) for _, g in df.groupby("attack_label")])
X = df[feats].values.astype(np.float64)
X = np.sign(X) * np.log1p(np.abs(X))                     # tame heavy tails
enc = LabelEncoder(); y = enc.fit_transform(df["attack_label"].values)
nc = len(enc.classes_); print("classes:", nc, list(enc.classes_), flush=True)

Xtr, Xtmp, ytr, ytmp = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
Xva, Xte, yva, yte = train_test_split(Xtmp, ytmp, test_size=0.5, random_state=42, stratify=ytmp)
sc = StandardScaler().fit(Xtr)
f32 = lambda a: torch.tensor(np.clip(sc.transform(a), -10, 10), dtype=torch.float32)
Xtr, Xva, Xte = f32(Xtr), f32(Xva), f32(Xte)
ytr_t, yva_t, yte_t = map(lambda a: torch.tensor(a, dtype=torch.long), (ytr, yva, yte))
print("train/val/test:", len(Xtr), len(Xva), len(Xte), flush=True)

dev = "cuda" if torch.cuda.is_available() else "cpu"
model = ResFlowNet(num_classes=nc).to(dev)
cnt = np.bincount(ytr, minlength=nc).astype(float)
alpha = torch.tensor((cnt.sum() / (nc * cnt)) ** 0.5, dtype=torch.float32, device=dev)  # softened class weights
def focal(logits, t, gamma=2.0):
    lp = F.log_softmax(logits, -1).gather(1, t[:, None])[:, 0]
    return (-alpha[t] * (1 - lp.exp()) ** gamma * lp).mean()
opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4)
steps = EPOCHS * (len(Xtr) // BATCH)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=2e-3, total_steps=steps, pct_start=0.1)

def predict(Xs):
    model.eval(); out = []
    with torch.no_grad():
        for i in range(0, len(Xs), 4096): out.append(model(Xs[i:i+4096].to(dev)).argmax(-1).cpu())
    return torch.cat(out).numpy()

best = -1; t0 = time.time()
for ep in range(1, EPOCHS + 1):
    model.train(); perm = torch.randperm(len(Xtr)); tl = 0; n = 0
    for i in range(0, len(perm) - BATCH + 1, BATCH):
        idx = perm[i:i+BATCH]; xb, yb = Xtr[idx].to(dev), ytr_t[idx].to(dev)
        opt.zero_grad(); loss = focal(model(xb), yb); loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
        tl += loss.item(); n += 1
    pv = predict(Xva); f1 = f1_score(yva, pv, average="macro", zero_division=0)
    print(f"ep {ep:2d}/{EPOCHS} loss {tl/n:.4f} val_acc {accuracy_score(yva,pv)*100:.2f} val_macroF1 {f1:.4f} [{time.time()-t0:.0f}s]", flush=True)
    if f1 > best:
        best = f1; torch.save(model.state_dict(), "release/best_nids_model.pth")

model.load_state_dict(torch.load("release/best_nids_model.pth", map_location=dev))
pt = predict(Xte)
rep = classification_report(yte, pt, target_names=[str(c) for c in enc.classes_], digits=4, zero_division=0, output_dict=True)
m = {"test_accuracy": accuracy_score(yte, pt), "test_macro_f1": f1_score(yte, pt, average="macro", zero_division=0),
     "test_weighted_f1": f1_score(yte, pt, average="weighted", zero_division=0), "epochs": EPOCHS,
     "train_rows": len(Xtr), "test_rows": len(Xte), "classes": list(enc.classes_), "per_class": rep,
     "params": sum(p.numel() for p in model.parameters())}
json.dump(m, open("release/metrics.json", "w"), indent=1, default=float)
joblib.dump(sc, "release/scaler.joblib"); joblib.dump(enc, "release/label_encoder.joblib")
print(f"TEST acc {m['test_accuracy']*100:.2f}% macroF1 {m['test_macro_f1']:.4f} weightedF1 {m['test_weighted_f1']:.4f}")
for c in enc.classes_: print(f"  {c:32s} f1 {rep[str(c)]['f1-score']:.3f} n={int(rep[str(c)]['support'])}")
