import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import pickle

# Load dataset
df = pd.read_csv("dataset.csv")

# ---------- PREPROCESSING ----------

# Fill missing values
df.fillna({
    'Gender': 'Male',
    'Married': 'No',
    'Self_Employed': 'No',
    'LoanAmount': df['LoanAmount'].median(),
    'Credit_History': 0
}, inplace=True)

# Convert categorical
df['Gender'] = df['Gender'].map({'Male':1, 'Female':0})
df['Married'] = df['Married'].map({'Yes':1, 'No':0})
df['Education'] = df['Education'].map({'Graduate':1, 'Not Graduate':0})
df['Self_Employed'] = df['Self_Employed'].map({'Yes':1, 'No':0})

# ---------- FEATURE ENGINEERING ----------

df['Income_to_Loan_Ratio'] = df['ApplicantIncome'] / (df['LoanAmount'] + 1)
df['Loan_Risk'] = df['LoanAmount'] / (df['ApplicantIncome'] + 1)

# Simulated EMI (approx)
df['EMI'] = df['LoanAmount'] / 12

# Simulated Loan Duration
df['Loan_Term'] = 12  # default (can improve later)

# ---------- TARGET ----------
df['Loan_Status'] = df['Loan_Status'].map({'Y':1, 'N':0})

# ---------- FEATURES ----------
features = [
    'ApplicantIncome',
    'LoanAmount',
    'Credit_History',
    'Income_to_Loan_Ratio',
    'Loan_Risk',
    'EMI',
    'Loan_Term'
]

X = df[features]
y = df['Loan_Status']

# ---------- SPLIT ----------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# ---------- MODEL ----------
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=5,
    random_state=42
)

model.fit(X_train, y_train)

# ---------- EVALUATION ----------
pred = model.predict(X_test)
accuracy = accuracy_score(y_test, pred)

print("Model Accuracy:", accuracy)

# ---------- SAVE ----------
pickle.dump(model, open("model.pkl", "wb"))

print("Model Trained and save✅")