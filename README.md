# PhishGuard AI

## Project Overview
PhishGuard AI is an AI multi-agent project designed for phishing and cybersecurity analysis. It analyzes inputs such as suspicious URLs, emails, or messages to detect potential threats.

## Installation Steps
1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Install the requirements: `pip install -r requirements.txt`

## How to Configure .env
Add the following keys to your `.env` file:
```
OPENAI_API_KEY=your_key_here
VIRUSTOTAL_API_KEY=your_key_here
GOOGLE_SAFE_BROWSING_KEY=your_key_here
```

## How to Run Streamlit App
Execute the following command in your terminal:
```bash
streamlit run app.py
```
## Project Deployment

PhishGuard AI is being prepared for automated deployment using Docker,
Jenkins, GitHub Actions, and Microsoft Azure.

The project uses CI/CD pipelines to automate application testing,
container image creation, and deployment.