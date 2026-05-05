# ArogyaVani (आरोग्यवाणी) - Smart AI Doctor Recommender 🩺

ArogyaVani is a modern, AI-powered health assistant and doctor recommendation web application built with **Streamlit**. It allows users to input their medical symptoms in plain English, automatically deduces the required medical specialty using NLP/ML triage, and recommends the highest-rated, currently open doctors in their city.

## 🎥 Project Demo

![ArogyaVani Demo Video](assets/demo.webp)
*(The system automatically triages the problem and maps it to the correct specialist, rendering results on an interactive Folium map).*

---

## ✨ Key Features
- **Intelligent Triage:** Parses plain English symptoms (e.g., *"My baby has a high fever"*) and maps them to clinical specialties (e.g., *Pediatrician*).
- **Smart Filtering:** Sorts doctors by **Open Status** first, then by **Highest Rating**.
- **Distance Navigation:** Calculates the shortest distance between the user and doctors using the Haversine formula (no paid API keys required).
- **Interactive Mapping:** Automatically plots recommended doctors on an interactive map using `Folium` and `OpenStreetMap`.
- **Premium UI:** Features a custom CSS "white-card" design for a clean, professional, and accessible user experience.

---

## 📊 Dataset & Preprocessing
This project utilizes a real-world, localized dataset of medical professionals: **The Agartala Doctors Dataset**.

**Data Cleaning Pipeline (`clean_dataset.py`):**
The raw CSV was highly unstructured, containing broken quotes, trailing commas, and duplicate entries. We built a robust ETL (Extract, Transform, Load) pipeline that:
1. **Parses Malformed Rows:** Extracts fields dynamically using `StringIO` and `csv` modules.
2. **Deduplication:** Merges and drops duplicate doctor entries to prevent UI clutter.
3. **Data Normalization:** Converts "Yes/No" to boolean flags for `IsOpen`, standardizes text to lowercase for case-insensitive searching, and extracts float values from string-based ratings (e.g., "4.8 (112)" ➡️ `4.8`).
4. **Geospatial Mapping:** Generates and attaches precise Latitude and Longitude coordinates to each doctor for map plotting.

The final cleaned dataset (`dataset/doctors.csv`) contains **295 unique doctors** spanning over 20+ specialties.

---

## 🧠 ML & Architecture
ArogyaVani is designed with a hybrid AI architecture for maximum reliability:

1. **Primary NLP/LLM Engine (`src/triage.py`):** 
   Utilizes the **NVIDIA LLaMA API** (or compatible OpenAI endpoints) to perform clinical Named Entity Recognition (NER). It extracts the core medical issue and outputs a structured JSON response predicting the exact `specialty_needed`.
2. **Rule-Based Fallback System (`src/webapp.py`):**
   To ensure 100% uptime and speed, if the LLM is unreachable, the system gracefully falls back to a highly optimized keyword extraction map. It scans the input for anatomical and symptom-based keywords (e.g., *chest, fever, stomach, nerve*) and accurately maps them to dataset-specific clinical fields (*Cardiologist, General Physician, Gastroenterologist, Neurologist*).

---

## 💻 Installation & Setup

Follow these steps to run the application on your local machine:

**1. Clone the repository and navigate to the project directory**
```bash
cd "ArogyaVani (आरोग्यवाणी)"
```

**2. Activate the Virtual Environment**
*(If you are using Windows PowerShell)*
```powershell
.\.venv\Scripts\Activate
```

**3. Install Dependencies**
Ensure you have all the required Python libraries installed:
```bash
pip install streamlit pandas folium openai
```

**4. Run the Application**
Start the local Streamlit web server:
```bash
streamlit run src/webapp.py
```
*The app will automatically open in your default browser at `http://localhost:8501`.*

---

## 🧪 How to Test
Once the app is running in your browser:
1. Ensure **Agartala** is selected in the city dropdown.
2. Try pasting one of the following sample problems into the text area to test the AI triage:
   - *"My 2-year-old baby has a very high fever and won't stop crying."* **(Expected: Pediatrician)**
   - *"I have developed a strange red rash all over my skin that is extremely itchy."* **(Expected: Dermatologist)**
   - *"I am experiencing severe chest pain and finding it difficult to breathe."* **(Expected: Cardiologist)**
3. Click **Find Best Doctors**.
4. Observe the results table and the interactive map displaying the top-rated specialists!

---

*Built with ❤️ for better healthcare accessibility.*
