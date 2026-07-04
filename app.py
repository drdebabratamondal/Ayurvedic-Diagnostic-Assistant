import streamlit.components.v1 as components
import streamlit as st
import google.generativeai as genai
import os
import json
import re
from dotenv import load_dotenv
from fpdf import FPDF
import datetime

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

model = genai.GenerativeModel('models/gemini-2.5-flash')

few_shot_examples = """
Example 1:
Patient Symptoms: "I've been experiencing joint pain that worsens in cold weather, cracking sounds in my knees, constipation, and anxiety. I have trouble sleeping and my skin is very dry."
Ayurvedic Analysis:
{
  "dominant_dosha": "Vata",
  "imbalances": ["Vata excess in joints (Sandhi Vata)", "Vata affecting colon (Kostha Vata)", "Vata affecting nervous system (Majja Dhatu)"],
  "diagnosis": "Sandhigata Vata (Osteoarthritis with Vata predominance) with associated Anidra (Insomnia) and Kostha Baddhata (Constipation)",
  "supporting_evidence": {
    "symptoms_matching_vata": ["joint pain worse in cold", "cracking sounds (Vata in joints)", "constipation", "anxiety", "insomnia", "dry skin"],
    "pulse_indication": "Likely irregular, thready, feeble (Vata pulse)",
    "tongue_indication": "Likely dry, rough, possibly cracked, maybe a brownish coating"
  },
  "recommended_treatments": {
    "dietary": ["Warm, cooked, unctuous foods", "Favor sweet, sour, and salty tastes", "Include ghee and healthy oils", "Avoid cold, dry, light foods", "Warm water/herbal teas"],
    "herbs": ["Ashwagandha (Withania somnifera)", "Guggulu (Commiphora wightii)", "Shallaki (Boswellia serrata)", "Haritaki (Terminalia chebula)"],
    "ayurvedic_medicines": ["Yogaraj Guggulu or Mahayogaraj Guggulu", "Mahanarayan Oil", "Ashwagandharishta", "Castor oil (Eranda Taila)"],
    "therapies": ["Abhyanga (regular warm oil massage)", "Swedana (steam therapy, especially Nadi Sweda for joints)", "Basti (medicated enema, particularly Anuvasana or Matra Basti with appropriate oils)"],
    "lifestyle": ["Maintain regular daily routine (Dinacharya)", "Keep warm, avoid cold drafts", "Gentle, grounding yoga and stretching", "Pranayama (e.g., Nadi Shodhana)", "Meditation for anxiety"]
  }
}
"""

def generate_ayurvedic_diagnosis(patient_symptoms):
    prompt = f'''You are an expert Ayurvedic physician with decades of experience.
Analyze the patient's symptoms based on Ayurvedic principles (Tridosha theory).

Here are examples of how to structure your analysis in JSON format:
{few_shot_examples}

Now, analyze the following patient symptoms and provide a structured Ayurvedic diagnosis in the exact same JSON format as the examples.

Patient Symptoms: "{patient_symptoms}"

Ayurvedic Analysis (JSON Output Only):
```json
'''
    try:
        response = model.generate_content(
            prompt,
            generation_config={"temperature": 0.2, "response_mime_type": "application/json"}
        )
        try:
            return json.loads(response.text)
        except (json.JSONDecodeError, TypeError):
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', response.text, re.DOTALL | re.IGNORECASE)
            if not json_match:
                json_match = re.search(r'(\{.*\})', response.text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))
            else:
                return {"error": "No JSON found in the response", "raw_response": response.text}
    except Exception as e:
        return {"error": f"Failed to generate response from AI model: {str(e)}", "raw_response": ""}

def format_html_report(diagnosis):
    current_date = datetime.date.today().strftime("%B %d, %Y")
    
    html = f"""
    <div style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; max-width: 800px; margin: 10px auto; padding: 25px; border: 1px solid #ccc; border-radius: 10px; background-color: #fdfdfd; box-shadow: 0 5px 15px rgba(0,0,0,0.08);">
        <h2 style="color: #3a5a40; border-bottom: 2px solid #588157; padding-bottom: 10px; text-align: center; margin-bottom: 25px;">🩺 Ayurvedic Diagnosis Report 🩺</h2>

        <div style="margin-bottom: 25px; background-color: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); border-left: 5px solid #588157;">
            <h3 style="color: #4a6b51; margin-top: 0; margin-bottom: 15px;">⚖️ Primary Assessment</h3>
            <p style="margin-bottom: 8px;"><strong>👤 Dominant Dosha:</strong> <span style="font-size: 1.1em; font-weight: bold; color: #3a5a40;">{diagnosis.get('dominant_dosha', 'N/A')}</span></p>
            <p style="margin-bottom: 15px;"><strong>📋 Provisional Diagnosis:</strong> <span style="font-size: 1.1em;">{diagnosis.get('diagnosis', 'N/A')}</span></p>

            <h4 style="color: #4a6b51; margin-bottom: 10px;">⚠️ Identified Imbalances:</h4>
            <ul style="list-style: none; padding-left: 5px;">
    """
    for imbalance in diagnosis.get('imbalances', []):
        html += f"<li style='margin-bottom: 6px; padding-left: 25px; position: relative;'><span style='position: absolute; left: 0; color: #e67e22;'>➡</span>{imbalance}</li>"
        
    html += """
            </ul>
        </div>
        
        <div style="margin-bottom: 25px; background-color: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); border-left: 5px solid #81c784;">
            <h3 style="color: #3a5a40; margin-top: 0; margin-bottom: 15px;">🌱 Recommended Treatments</h3>
    """
    
    treatment_categories = {
        'dietary': {'emoji': '🍴', 'list_style': '🥗', 'title': 'Dietary Recommendations'},
        'herbs': {'emoji': '🌿', 'list_style': '🌿', 'title': 'Herbal Suggestions (Single Herbs)'},
        'ayurvedic_medicines': {'emoji': '💊', 'list_style': '💊', 'title': 'Ayurvedic Medicines/Formulations'},
        'therapies': {'emoji': '👐', 'list_style': '✨', 'title': 'Recommended Therapies'},
        'lifestyle': {'emoji': '❤️', 'list_style': '🚶', 'title': 'Lifestyle Adjustments'}
    }
    
    treatments = diagnosis.get('recommended_treatments', {})
    for key in ['dietary', 'herbs', 'ayurvedic_medicines', 'therapies', 'lifestyle']:
        if key in treatments and treatments[key]:
            config = treatment_categories[key]
            html += f"<h4 style='color: #4a6b51; margin-bottom: 10px;'>{config['emoji']} {config['title']}:</h4>"
            html += "<ul style='list-style: none; padding-left: 5px; margin-bottom: 15px;'>"
            for rec in treatments[key]:
                html += f"<li style='margin-bottom: 6px; padding-left: 25px; position: relative;'><span style='position: absolute; left: 0; color: #4caf50;'>{config['list_style']}</span>{rec}</li>"
            html += "</ul>"

    html += f"""
        </div>
        <div style="text-align: center; margin-top: 30px; font-size: 0.9em; color: #888; border-top: 1px solid #eee; padding-top: 15px;">
            <p style="margin-bottom: 5px;">🤖 Generated by Ayurvedic Diagnostic Assistant</p>
            <p style="margin-bottom: 5px;">Made by Dr. Debabrata Mondal with ❤️ in India 🇮🇳</p>
            <p>📅 Date: {current_date}</p>
            <p style="margin-top: 10px; font-size: 0.85em; font-style: italic;">Reminder: This is an AI-generated analysis for informational purposes. Always consult a qualified Ayurvedic practitioner for professional medical advice.</p>
        </div>
    </div>
    """
    return html

def create_pdf(diagnosis):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", size=12)
    
    pdf.set_font("helvetica", style="B", size=16)
    pdf.cell(0, 10, "Ayurvedic Diagnosis Report", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    pdf.set_font("helvetica", style="B", size=12)
    pdf.cell(0, 10, "Primary Assessment", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", size=12)
    pdf.cell(0, 8, f"Dominant Dosha: {diagnosis.get('dominant_dosha', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
    
    # Added positioning arguments here
    pdf.multi_cell(0, 8, f"Provisional Diagnosis: {diagnosis.get('diagnosis', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    pdf.set_font("helvetica", style="B", size=12)
    pdf.cell(0, 10, "Identified Imbalances:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", size=12)
    
    for imbalance in diagnosis.get('imbalances', []):
        # Added positioning arguments here
        pdf.multi_cell(0, 8, f"* {imbalance}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    pdf.set_font("helvetica", style="B", size=14)
    pdf.cell(0, 10, "Recommended Treatments", new_x="LMARGIN", new_y="NEXT")
    
    treatments = diagnosis.get('recommended_treatments', {})
    for category, items in treatments.items():
        pdf.set_font("helvetica", style="B", size=12)
        pdf.cell(0, 10, f"{category.replace('_', ' ').title()}:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", size=12)
        for item in items:
            clean_item = item.encode('latin-1', 'replace').decode('latin-1')
            # Added positioning arguments here
            pdf.multi_cell(0, 8, f"* {clean_item}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        
    return bytes(pdf.output())

st.set_page_config(page_title="Ayurvedic Diagnostic Assistant", layout="wide")
st.markdown("<h1 style='text-align:center; color:#3a5a40;'>🕉️ Ayurvedic Diagnostic Assistant ✨</h1>", unsafe_allow_html=True)
st.markdown("<div style='text-align:center; margin-bottom:20px; font-size: 1.1em;'>🌿 Combining Ancient Wisdom with Modern AI 🤖<br><br>Enter the patient's symptoms in detail for a comprehensive Ayurvedic analysis.</div>", unsafe_allow_html=True)

symptoms = st.text_area("Patient Symptoms", height=150)

if st.button("Generate Diagnosis"):
    if not symptoms.strip():
        st.warning("Please enter patient symptoms before generating a diagnosis.")
    else:
        with st.spinner("Analyzing symptoms..."):
            diagnosis = generate_ayurvedic_diagnosis(symptoms)
            
            if "error" in diagnosis:
                st.error(diagnosis["error"])
            else:
                # Render the HTML properly using components.html
                html_output = format_html_report(diagnosis)
                components.html(html_output, height=600, scrolling=True)
                
                # Generate and provide PDF download
                pdf_bytes = create_pdf(diagnosis)
                st.download_button(
                    label="Download Report as PDF",
                    data=pdf_bytes,
                    file_name="Ayurvedic_Diagnosis_Report.pdf",
                    mime="application/pdf"
                )