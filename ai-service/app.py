from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pickle
import pandas as pd
import uvicorn
import warnings

import base64
import io
from PIL import Image
import pytesseract

# This line connects Python to the software you just installed!
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Suppress scikit-learn version warnings
warnings.filterwarnings("ignore")

app = FastAPI()

print("🚀 Booting up CareMind Diagnostic Engine...")

# 1. Load the Model and Dataset structure
try:
    model = pickle.load(open('disease_model.pkl', 'rb'))
    # We read the CSV just to know the exact symptom columns the model expects
    df = pd.read_csv('clean_dataset.csv')
    symptom_columns = [col for col in df.columns if col != 'Disease']
    print("✅ Model and symptom vocabulary loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    symptom_columns = []

# --- THE CLINICAL MAPPING DICTIONARY ---
# This maps the exact (sometimes messy) outputs from the ML model to precise medical treatments
CLINICAL_TREATMENTS = {
    '(vertigo) Paroymsal  Positional Vertigo': 'Meclizine (Antivert) or Epley Maneuver therapy',
    'AIDS': 'Antiretroviral therapy (ART) - requires immediate specialist consultation',
    'Acne': 'Topical Benzoyl Peroxide or Salicylic Acid',
    'Alcoholic hepatitis': 'Corticosteroids and Pentoxifylline',
    'Allergy': 'Cetirizine (Zyrtec) or Loratadine (Claritin)',
    'Arthritis': 'Diclofenac Gel or Oral NSAIDs (Ibuprofen/Naproxen)',
    'Bronchial Asthma': 'Albuterol inhaler (Bronchodilator)',
    'Cervical spondylosis': 'Muscle relaxants (Cyclobenzaprine) and physical therapy',
    'Chicken pox': 'Calamine lotion and Acetaminophen (Tylenol)',
    'Chronic cholestasis': 'Ursodeoxycholic acid (Ursodiol)',
    'Common Cold': 'Guaifenesin (Mucinex) and Dextromethorphan',
    'Dengue': 'Acetaminophen (Tylenol) for fever - STRICTLY AVOID NSAIDs',
    'Diabetes ': 'Metformin (Glucophage) and insulin management',
    'Dimorphic hemmorhoids(piles)': 'Topical Hydrocortisone cream and stool softeners',
    'Drug Reaction': 'Diphenhydramine (Benadryl) and discontinue offending drug',
    'Fungal infection': 'Topical Clotrimazole or Terbinafine cream',
    'GERD': 'Omeprazole (Prilosec) or Famotidine (Pepcid)',
    'Gastroenteritis': 'Oral Rehydration Salts (ORS) and Loperamide (Imodium)',
    'Heart attack': 'Aspirin 325mg and Nitroglycerin - CALL EMERGENCY SERVICES',
    'Hepatitis B': 'Antiviral medications (Entecavir or Tenofovir)',
    'Hepatitis C': 'Direct-acting antivirals (DAAs) like Epclusa',
    'Hepatitis D': 'Pegylated interferon alpha',
    'Hepatitis E': 'Ribavirin (for severe cases) and supportive hydration',
    'Hypertension ': 'Amlodipine or Lisinopril (Anti-hypertensives)',
    'Hyperthyroidism': 'Methimazole or Propylthiouracil (PTU)',
    'Hypoglycemia': 'Fast-acting glucose tablets or 15g simple carbohydrates',
    'Hypothyroidism': 'Levothyroxine (Synthroid)',
    'Impetigo': 'Topical Mupirocin ointment or oral antibiotics',
    'Jaundice': 'Supportive care and treatment of underlying liver condition',
    'Malaria': 'Artemisinin-based combination therapies (ACTs) or Chloroquine',
    'Migraine': 'Sumatriptan (Imitrex) or Naproxen',
    'Osteoarthristis': 'Acetaminophen or Meloxicam',
    'Paralysis (brain hemorrhage)': 'Intravenous blood pressure lowering agents - MEDICAL EMERGENCY',
    'Peptic ulcer diseae': 'Pantoprazole (Protonix) and Amoxicillin/Clarithromycin',
    'Pneumonia': 'Amoxicillin or Azithromycin (Antibiotics)',
    'Psoriasis': 'Topical Corticosteroids or Salicylic acid ointment',
    'Tuberculosis': 'Isoniazid, Rifampin, Ethambutol, and Pyrazinamide',
    'Typhoid': 'Ciprofloxacin or Azithromycin',
    'Urinary tract infection': 'Nitrofurantoin (Macrobid) or Trimethoprim/Sulfamethoxazole',
    'Varicose veins': 'Diosmin/Hesperidin supplements and compression stockings',
    'hepatitis A': 'Supportive care, rest, and fluid replacement'
}

class UserInput(BaseModel):
    text: str

@app.post("/predict")
async def predict_disease(data: UserInput):
    if not symptom_columns:
        raise HTTPException(status_code=500, detail="Diagnostic engine offline.")
    
    # Direct text processing without translation API rate limits
    user_text = data.text.lower()
    print(f"📥 Received text for processing: {user_text}")

    input_features = [0] * len(symptom_columns)
    symptoms_found = False
    
    # 2. Keyword Matching: Check if user text contains any of our dataset symptoms
    for i, symptom in enumerate(symptom_columns):
        clean_symptom = symptom.replace("_", " ")
        if clean_symptom in user_text:
            input_features[i] = 1
            symptoms_found = True
            
    if not symptoms_found:
        # If they just say "Hi", we return empty, letting Phi-3 handle the chat alone
        return {"predictions": []} 
        
    # 3. The Magic: Calculate probabilities for all diseases!
    probabilities = model.predict_proba([input_features])[0]
    classes = model.classes_
    
    # Pair the diseases with their probability scores and sort them highest to lowest
    results = list(zip(classes, probabilities))
    results.sort(key=lambda x: x[1], reverse=True)
    
    # 4. Grab the Top 3 most likely diagnoses
    top_3 = results[:3]
    formatted_predictions = []
    
    for d, p in top_3:
        if p > 0.0:
            # Look up the exact medicine from our flawless mapping dictionary
            suggested_medicine = CLINICAL_TREATMENTS.get(
                d, 
                "Standard symptom relief. Consult a healthcare provider for specific medications."
            )
            
            formatted_predictions.append({
                "disease": d, 
                "probability": float(p),
                "medicine": suggested_medicine
            })
    
    return {"predictions": formatted_predictions}


# --- FASTAPI OCR ROUTE ---
class ImageData(BaseModel):
    image: str

@app.post('/ocr')
async def process_report(data: ImageData):
    try:
        print("📸 Python received image for OCR processing...")
        image_data = data.image
        if ',' in image_data:
            image_data = image_data.split(',')[1]
            
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        extracted_text = pytesseract.image_to_string(image)
        print(f"✅ OCR extracted {len(extracted_text)} characters.")
        
        return {"text": extracted_text}
    except Exception as e:
        print(f"❌ OCR Error in Python: {e}")
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)