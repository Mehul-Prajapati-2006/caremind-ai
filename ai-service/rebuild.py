import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

print("⚙️ Analyzing dataset structure...")
df = pd.read_csv('dataset.csv')

# 1. Extract all unique symptoms from the dataset
symptom_cols = [col for col in df.columns if col != 'Disease']
unique_symptoms = set()
for col in symptom_cols:
    for val in df[col].dropna():
        unique_symptoms.add(str(val).strip())

print(f"🔍 Found {len(unique_symptoms)} unique symptoms. Translating to numbers (0s and 1s)...")

# 2. Build a clean, math-friendly dataset
binary_data = []
for _, row in df.iterrows():
    row_data = {symptom: 0 for symptom in unique_symptoms}
    row_data['Disease'] = row['Disease']
    for col in symptom_cols:
        val = row[col]
        if pd.notna(val):
            row_data[str(val).strip()] = 1
    binary_data.append(row_data)

clean_df = pd.DataFrame(binary_data)
# Save the math-friendly version for the server to read later!
clean_df.to_csv('clean_dataset.csv', index=False)
print("✅ Created 'clean_dataset.csv'!")

# 3. Train the Model on the Numbers
print("🧠 Training Random Forest Model...")
X = clean_df.drop('Disease', axis=1)
y = clean_df['Disease']

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

pickle.dump(model, open('disease_model.pkl', 'wb'))
print("🎉 Success! disease_model.pkl is ready!")