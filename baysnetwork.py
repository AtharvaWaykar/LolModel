import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# -----------------------------
# 1. Load data
# -----------------------------
df = pd.read_csv("matches_clean.csv")

# Create team lists
df["team0"] = df[[f"participant{i}ChampionName" for i in range(5)]].values.tolist()
df["team1"] = df[[f"participant{i}ChampionName" for i in range(5, 10)]].values.tolist()

# -----------------------------
# 2. Encode champion presence
# -----------------------------
mlb = MultiLabelBinarizer()

# Encode each team
X0 = pd.DataFrame(mlb.fit_transform(df["team0"]), columns=[f"t0_{c}" for c in mlb.classes_])
X1 = pd.DataFrame(mlb.transform(df["team1"]), columns=[f"t1_{c}" for c in mlb.classes_])

# -----------------------------
# 3. Create matchup interaction features
# -----------------------------
# For each champion pair across teams, mark if they are both present (light interaction model)
def compute_interactions(row, champs):
    t0 = row["team0"]
    t1 = row["team1"]
    interactions = {}
    for c0 in t0:
        for c1 in t1:
            interactions[f"{c0}_vs_{c1}"] = 1
    return interactions

# Compute interactions for a small sample (you can limit to top 100 champions to save memory)
unique_champs = list(mlb.classes_)[:100]  # truncate for speed
interaction_cols = [f"{c0}_vs_{c1}" for c0 in unique_champs for c1 in unique_champs]
interaction_df = pd.DataFrame(0, index=df.index, columns=interaction_cols)

for idx, row in df.iterrows():
    for c0 in row["team0"]:
        for c1 in row["team1"]:
            if c0 in unique_champs and c1 in unique_champs:
                interaction_df.at[idx, f"{c0}_vs_{c1}"] = 1

# -----------------------------
# 4. Combine features
# -----------------------------
X = pd.concat([X0, X1, interaction_df], axis=1)
y = df["team0Win"].astype(int)

# -----------------------------
# 5. Train/test split
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# -----------------------------
# 6. Choose model
# -----------------------------
# Naive Bayes (simple, interpretable)
nb = GaussianNB()
nb.fit(X_train, y_train)
y_pred_nb = nb.predict(X_test)

# Logistic Regression (more flexible)
logreg = LogisticRegression(max_iter=1000, solver="lbfgs")
logreg.fit(X_train, y_train)
y_pred_lr = logreg.predict(X_test)

# -----------------------------
# 7. Evaluate
# -----------------------------
acc_nb = accuracy_score(y_test, y_pred_nb)
acc_lr = accuracy_score(y_test, y_pred_lr)

print(f"Naive Bayes Accuracy: {acc_nb:.4f}")
print(f"Logistic Regression Accuracy: {acc_lr:.4f}")
