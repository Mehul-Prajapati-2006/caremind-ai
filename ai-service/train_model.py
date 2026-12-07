import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

# 1. Create a folder to save our trained model
os.makedirs('models', exist_ok=True)

print("Step 1: Loading and processing the text dataset...")
# Load the dataset you downloaded (dataset.csv)
df = pd.read_csv('dataset.csv')

# Clean the text data: fill empty spots and remove extra spaces
df = df.fillna('')
for col in df.columns:
    df[col] = df[col].astype(str).str.strip()

# 2. Identify the Target (Disease) and the Features (Symptoms)
# The Kaggle dataset usually has 'Disease' as the first column
if 'Disease' in df.columns:
    target_col = 'Disease'
else:
    target_col = df.columns[0] 

y = df[target_col]

# 3. Find all unique symptoms in the dataset
symptom_columns = [col for col in df.columns if col != target_col]
all_symptoms = set()

for col in symptom_columns:
    unique_vals = df[col].unique()
    for val in unique_vals:
        if val != '' and str(val).lower() != 'nan':
            # Clean up the symptom string to ensure it matches perfectly later
            clean_val = str(val).replace("_", " ").lower().strip()
            if clean_val:
                all_symptoms.add(clean_val)

feature_list = sorted(list(all_symptoms))
print(f"Found {len(feature_list)} unique symptoms. Converting to mathematical matrix...")

# Save the exact list of symptoms so our API knows what to look for later
joblib.dump(feature_list, 'models/features.pkl')

# 4. Create a binary matrix (0s and 1s) for the AI model
X = pd.DataFrame(0, index=np.arange(len(df)), columns=feature_list)

# Fill the matrix: mark '1' if the symptom exists in that row
for index, row in df.iterrows():
    for col in symptom_columns:
        symptom = str(row[col]).replace("_", " ").lower().strip()
        if symptom in feature_list:
            X.loc[index, symptom] = 1

# 5. Split data: 80% for training, 20% for testing
print("Step 2: Training the Custom ML Model (this might take a few seconds)...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Using Random Forest - excellent for medical symptom decision trees
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 6. Check accuracy and save
accuracy = model.score(X_test, y_test)
print(f"Model Training Complete! Test Accuracy: {accuracy * 100:.2f}%")

joblib.dump(model, 'models/disease_model.pkl')
print("Model saved successfully as models/disease_model.pkl!")