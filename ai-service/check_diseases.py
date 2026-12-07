import pickle

# Load your custom ML model
model = pickle.load(open('disease_model.pkl', 'rb'))

# Print the exact spelling of every disease it can predict
print("\n=== DISEASES MY MODEL CAN PREDICT ===")
diseases = list(model.classes_)
for i, disease in enumerate(diseases):
    print(f"{i+1}. '{disease}'")
print("=====================================\n")