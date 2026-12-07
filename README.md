# CareMind AI — Intelligent Health Companion

A full-stack, privacy-first clinical AI diagnostic and medical report analysis assistant built with **Node.js**, **Express**, **MongoDB Atlas**, **Python FastAPI**, **Tesseract OCR**, and a locally hosted **Ollama (Phi-3)** language model.

---

## Key Features

* **AI Symptom Analysis & Medication Guidance:** Generates structured clinical assessments, home relief steps, and medication recommendations tailored to each patient's age, gender, and pre-existing conditions.
* **Interactive Anatomical Body Map:** Supports gender-specific male and female interactive body maps where users can pinpoint exact pain locations, set pain intensity (1–10), and specify pain type (Sharp, Dull, Throbbing, Burning).
* **Instant OCR Medical Report Scanner:** Extracts text from uploaded lab reports or prescription images using Tesseract OCR and summarizes abnormal findings.
* **Secure Authentication & Profile Management:** Features 6-digit email OTP verification for signup and password resets via Nodemailer, persistent consultation history, and Light/Dark UI themes.
* **Admin Audit Dashboard:** Provides real-time health status checks for MongoDB Atlas, Python FastAPI, and Ollama, alongside user directory management, consultation inspection, and admin activity logs.

---

## Tech Stack

* **Frontend:** HTML5, Tailwind CSS, Phosphor Icons, Vanilla JavaScript
* **Backend:** Node.js, Express.js, Mongoose, Nodemailer
* **Database:** MongoDB Atlas
* **AI & OCR Microservice:** Python, FastAPI, Uvicorn, Tesseract OCR (`pytesseract`), Scikit-learn / Pandas
* **Local LLM Engine:** Ollama (`phi3`)

---

## Project Structure

```text
caremind/
├── ai-service/               # Python FastAPI service (ML disease prediction + Tesseract OCR)
├── backend/                  # Node.js + Express + MongoDB Atlas REST API
│   ├── .env                  # Confidential environment variables (ignored by Git)
│   ├── .env.example          # Environment variable template
│   └── server.js             # Main backend server & AI orchestration
├── frontend/                 # Client web pages & anatomical body map assets
│   ├── landing.html          # Landing page
│   ├── auth.html             # Split-screen Login, OTP Signup & Password Reset
│   ├── index.html            # Patient AI chat, Body Map & Report Scanner
│   ├── admin-login.html      # Dedicated Admin login view
│   └── admin.html            # Admin dashboard & audit logs
├── .gitignore                # Excludes secrets, node_modules, and cache files
├── README.md                 # Project documentation
└── package.json