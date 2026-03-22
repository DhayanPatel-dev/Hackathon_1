# MedBuddy

MedBuddy is a Streamlit app that helps patients understand prescriptions by turning uploaded PDFs, images, or pasted text into a simpler medicine summary, schedule, checklist, side effects, and safety alerts.

## Run locally

1. Install Python 3.10+.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Set your Groq API key:

```powershell
$env:GROQ_API_KEY="your_groq_api_key"
```

4. Start the app:

```powershell
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and push this project.
2. Go to [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Click `Create app`.
4. Choose your GitHub repository, branch, and set the main file path to `app.py`.
5. Open `Advanced settings` and pick your Python version before deploying if needed.
6. In the app settings or secrets manager, add:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

7. Click `Deploy`.

## Notes

- `requirements.txt` installs Python packages.
- `packages.txt` installs the system OCR package `tesseract-ocr` for image uploads.
- `.streamlit/secrets.toml.example` shows the secret format expected by the app.
