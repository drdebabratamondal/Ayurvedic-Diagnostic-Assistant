# Ayurvedic Diagnostic Assistant

## Description
This web application analyzes patient symptoms using Ayurvedic principles. It utilizes Google Generative AI to evaluate the Tridosha system (Vata, Pitta, Kapha) based on clinical presentations. The application generates structured reports with specific dietary, herbal, and lifestyle recommendations. Users can view the analysis directly in the browser or download a formatted PDF document.

## Features
* Accepts natural language input for patient symptoms.
* Uses the Gemini model for accurate symptom analysis.
* Displays results in a clean and organized web interface.
* Generates downloadable PDF reports using the fpdf2 library.
* Runs on a lightweight Streamlit backend.

## Prerequisites
* Python 3.8 or higher
* A Google Gemini API key

## Installation
1. Clone the repository to your local machine.
2. Create a virtual environment and activate it.
3. Install the required dependencies.
   ```
   pip install streamlit google-generativeai python-dotenv fpdf2
   ```
4. Create a .env file in the root directory.

5. Add your API key to the file.

   ```GOOGLE_API_KEY="your_api_key_here"
   ```

## Usage
1. Open your terminal or run your startup script.
2. Launch the Streamlit application.
   ```
   streamlit run app.py
   ```
3. Enter patient symptoms in the provided text box.
4. Click the Generate Diagnosis button to view the results.
5. Click the Download Report as PDF button to save a local copy.

## Author
Dr. Debabrata Mondal