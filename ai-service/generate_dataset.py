import pandas as pd
import json
import random
import os

print("🚀 Starting CareMind Dataset Generator...")

# 1. Load your existing dataset
try:
    df = pd.read_csv('dataset.csv')
    print("✅ Loaded dataset.csv successfully!")
except FileNotFoundError:
    print("❌ Error: dataset.csv not found! Make sure you are running this in the folder where your dataset lives.")
    exit()

# Identify the disease column (Target)
target_col = 'Disease' if 'Disease' in df.columns else df.columns[0]
symptom_columns = [col for col in df.columns if col != target_col]

conversations = []

# 2. Conversational Templates
# These ensure the AI learns different ways patients might talk, and different ways it should respond!
user_templates = [
    "I've been experiencing {symptoms} for the past few days.",
    "Can you help me? I have {symptoms}.",
    "I am feeling really unwell. My symptoms are {symptoms}.",
    "I have {symptoms}. What could this condition be?",
    "Lately I have noticed {symptoms}. Should I be worried?"
]

assistant_templates = [
    "I'm sorry you are feeling unwell. Based on your symptoms ({symptoms}), this could indicate **{disease}**. However, I am an AI, not a doctor. Please consult a medical professional for an official diagnosis.",
    "Based on what you've described ({symptoms}), a possible condition is **{disease}**. Please make sure to rest and see a certified doctor to confirm this.",
    "The symptoms you mentioned ({symptoms}) closely match **{disease}**. I strongly advise visiting a healthcare provider for proper medical advice and treatment."
]

print("🧠 Generating unique conversations from your medical data...")

# 3. Process every row in your dataset
for index, row in df.iterrows():
    disease = str(row[target_col]).strip()
    if not disease or disease.lower() == 'nan':
        continue
        
    # Extract symptoms for this specific disease
    row_symptoms = []
    for col in symptom_columns:
        val = str(row[col]).strip()
        # Ensure it's an actual symptom and not a blank or a '0'
        if val and val.lower() != 'nan' and val != '0': 
            clean_symptom = val.replace("_", " ").lower()
            row_symptoms.append(clean_symptom)
            
    if not row_symptoms:
        continue
        
    # Pick a random subset of symptoms to make it realistic 
    # (Real patients rarely list all 15 symptoms at once, they usually say 2 or 3)
    num_symptoms_to_pick = random.randint(1, min(4, len(row_symptoms)))
    picked_symptoms = random.sample(row_symptoms, num_symptoms_to_pick)
    symptoms_text = ", ".join(picked_symptoms)
    
    # Fill the templates with our real data
    user_msg = random.choice(user_templates).format(symptoms=symptoms_text)
    ai_msg = random.choice(assistant_templates).format(symptoms=symptoms_text, disease=disease)
    
    # Create the ChatML JSON structure required for LLM Training
    conversation = {
        "messages": [
            {"role": "system", "content": "You are CareMind AI, a helpful and empathetic medical diagnostic assistant. Always provide a disclaimer that you are not a real doctor."},
            {"role": "user", "content": user_msg},
            {"role": "assistant", "content": ai_msg}
        ]
    }
    conversations.append(conversation)

# 4. Save to JSONL Format
output_file = "training_data.jsonl"
with open(output_file, 'w', encoding='utf-8') as f:
    for conv in conversations:
        f.write(json.dumps(conv) + "\n")

print(f"✅ Success! Generated {len(conversations)} AI training conversations.")
print(f"💾 Saved as: {output_file}")
print("🎯 Next Step: We will upload this file to Google Colab for Fine-Tuning!")