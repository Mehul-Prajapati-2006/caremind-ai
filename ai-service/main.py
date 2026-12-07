from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
import pandas as pd
from deep_translator import GoogleTranslator

app = FastAPI(title="CareMind AI Service - Full Profile")

# Load model and features
model = joblib.load("models/disease_model.pkl")
feature_list = joblib.load("models/features.pkl")

# Load your new support data
desc_df = pd.read_csv('symptom_Description.csv')
prec_df = pd.read_csv('symptom_precaution.csv')

class SymptomInput(BaseModel):
    symptoms_text: str
    language: str = "en"

@app.post("/predict")
def predict_disease(user_input: SymptomInput):
    text = user_input.symptoms_text
    lang = user_input.language.lower()
    
    # 1. Translation
    if lang in ["hi", "hinglish"]:
        try:
            english_text = GoogleTranslator(source='auto', target='en').translate(text)
        except:
            english_text = text
    else:
        english_text = text
    
    # 2. Symptom Matching
    input_vector = np.zeros(len(feature_list))
    matched_symptoms = []
    
    for i, symptom in enumerate(feature_list):
        clean_symptom = str(symptom).replace("_", " ").lower().strip()
        if clean_symptom and clean_symptom in english_text.lower():
            input_vector[i] = 1
            matched_symptoms.append(clean_symptom)
            
    if sum(input_vector) == 0:
        return {"error": "Could not recognize any specific medical symptoms in your text. Could you describe them differently?"}
            
    # 3. Prediction & Confidence Calculation
    prediction = model.predict([input_vector])[0]
    probabilities = model.predict_proba([input_vector])[0]
    confidence = round(max(probabilities) * 100, 2)
    
    # ==========================================
    # 🛑 SMART AI INTERCEPTION 🛑
    # If confidence is too low, or only 1 symptom is found, ask for more!
    # ==========================================
    if confidence < 35 or len(matched_symptoms) == 1:
         return {
            "error": f"You mentioned experiencing **{matched_symptoms[0]}**. This is a very common symptom shared by many different conditions. To give you an accurate prediction, could you please tell me 1 or 2 more symptoms you are feeling? (e.g., Do you have a fever, nausea, or a rash?)"
        }

    # 4. Fetch Details from CSVs
    description = desc_df[desc_df['Disease'] == prediction]['Description'].values[0] if prediction in desc_df['Disease'].values else "No description available."
    precautions = prec_df[prec_df['Disease'] == prediction].iloc[0, 1:].tolist() if prediction in prec_df['Disease'].values else []

    # 5. Translate results if Hindi requested
    if lang == "hi":
        try:
            prediction = GoogleTranslator(source='en', target='hi').translate(prediction)
            description = GoogleTranslator(source='en', target='hi').translate(description)
            precautions = [GoogleTranslator(source='en', target='hi').translate(str(p)) for p in precautions if not pd.isna(p)]
        except:
            pass

    # 6. Prepare Final Response
    return {
        "disease": prediction,
        "confidence_score": confidence,
        "matched_symptoms": matched_symptoms,
        "description": description,
        "precautions": [p for p in precautions if not pd.isna(p)]
    }