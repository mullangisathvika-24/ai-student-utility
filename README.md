# AI Student Study Workspace

An AI-powered study application built with Python, Streamlit, and the Google Gemini API. It helps students understand and revise study material through four simple utilities.

## Features

### 1. Summarise
- Generate brief or detailed summaries from study notes.
- Download the generated summary.

### 2. Generate Quiz
- Create quizzes from supplied study material.
- Choose the number and difficulty of questions.
- Answer questions and review explanations and results.

### 3. Improve Answer
- Submit a question and your original answer.
- Get an improved answer with corrections and missing points highlighted.

### 4. Explain Concept
- Enter a topic or concept.
- Receive a structured explanation based on your selected learning level.

## Technology Used

- Python
- Streamlit
- Google Gemini API
- python-dotenv

## Project Structure

```text
student-workspace/
├── app.py
├── requirements.txt
├── README.md
└── .env
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/mullangisathvika-24/ai-student-utility.git
cd ai-student-utility
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project folder and add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own API key.

**Important:** Do not upload your `.env` file or expose your API key publicly.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## How It Works

The user selects a study utility, enters the required text or topic, and submits it. The application validates the input, sends a structured prompt to the Gemini API, and displays the generated response in the Streamlit interface. Error handling provides feedback when an API request fails.

## Purpose

This project demonstrates how a large language model API can be integrated into a simple Python application to support everyday student learning and revision.

## Author

Sathvika

## Internship Project

Beginner-level AI Student Utility Project — ShadowFox AI Engineer Internship.
