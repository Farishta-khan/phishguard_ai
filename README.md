# PhishGuard AI

## Project Overview

PhishGuard AI is an AI-powered multi-agent project designed for phishing and cybersecurity analysis. It analyzes inputs such as suspicious URLs, emails, and messages to identify potential security threats.

## Installation Steps

1. Clone the repository.
2. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:

   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Environment Configuration

Create a `.env` file in the project root directory and add the following API keys:

```env
OPENAI_API_KEY=your_key_here
VIRUSTOTAL_API_KEY=your_key_here
GOOGLE_SAFE_BROWSING_KEY=your_key_here
```

Replace the placeholder values with your actual API keys. Never upload real API keys or secrets to GitHub.

## How to Run the Streamlit Application

Execute the following command from the project directory:

```bash
python -m streamlit run app.py
```

## Project Deployment

PhishGuard AI is being prepared for automated deployment using:

- Docker
- Jenkins
- GitHub Actions
- Microsoft Azure

The CI/CD pipelines will automate application validation, Docker image creation, image publishing, and deployment to Azure.