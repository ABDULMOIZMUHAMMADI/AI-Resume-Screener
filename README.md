# AI-Resume-Screener

A premium, enterprise-grade Applicant Tracking System (ATS) and Resume Checking dashboard designed to aggressively read, structure, and evaluate your CV exactly like industry platforms such as Enhancv.

![AI Resume Screener UI Placeholder](https://via.placeholder.com/1000x500.png?text=AI+Resume+Screener+Dashboard)

## 🌟 Core Features

- **Deep AI Category Extraction**: Leverages Google Gemini Flash to actively evaluate and structure resumes across distinct categories: Technical Impact, Parse Rate, ATS Essentials, HR Red Flags, Seniority, and Discrimination Metrics.
- **Deterministic Math Scoring**: Relies on rigourous backend Python calculation logic that deducts exactly `15%` per identified technical flaw, effectively eliminating AI arithmetic hallucination entirely.
- **Sleek Modern Dashboard**: A highly responsive dark-mode workspace equipped with a sticky sidebar, dynamically rendered error blocks, extracted "Offending Bullets", and smooth animated percentage counters.
- **Real-time Processing**: Uploads execute securely and instantly in-memory using `PyPDF2`.

## ⚙️ Installation & Usage

1. **Clone the Source**:
   ```bash
   git clone https://github.com/ABDULMOIZMUHAMMADI/AI-Resume-Screener.git
   cd AI-Resume-Screener
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the Environment**:
   Duplicate or rename `.env.example` to `.env` and configure your API key.
   ```bash
   GEMINI_API_KEY=your_google_ai_studio_key_here
   ```

4. **Launch the Server**:
   Execute the background FastAPI server without cache-locks:
   ```bash
   python -m uvicorn api.index:app 
   ```

5. **Interact**:
   Open a browser and navigate to **[http://localhost:8000](http://localhost:8000)**. Upload any standard PDF resume to test the ATS!

## 🛠️ Stack

- **Frontend**: Clean Vanilla JavaScript, Modular HTML5, CSS Variables, and Glassmorphism Layout
- **Backend Architecture**: FastAPI, Python 3.10+
- **PDF Extraction Core**: PyPDF2
- **Artificial Intelligence Engine**: Google `gemini-1.5-flash`

---
*Created dynamically for powerful, private applicant evaluation.*
