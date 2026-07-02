# Study Assistant

Study Assistant is a Streamlit web app that helps students study faster using Gemini. It can explain topics, summarize notes, generate quizzes, create flashcards, and build study plans from text, PDFs, or images.

## Features

- Chat-style input at the bottom of the page.
- Chat history keeps every question and answer on screen.
- Student questions use a 🎓 avatar and assistant answers use a 👻 avatar.
- PDF and image upload support.
- Arabic and English response options.
- Student level selection.
- Response speed modes: Fast, Balanced, Detailed.
- Streaming responses so the answer starts appearing while it is being generated.
- File upload cache during the same session to avoid re-uploading the same file.

## Run Locally

1. Install Python 3.10 or newer.

2. Open the project folder:

```bash
cd study-assistant-streamlit
```

3. Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

4. Install the requirements:

```bash
pip install -r requirements.txt
```

5. Create your local secrets file:

```bash
cp .streamlit/secrets.example.toml .streamlit/secrets.toml
```

6. Put your Gemini API key inside `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_REAL_KEY_HERE"
```

7. Start the app:

```bash
streamlit run app.py
```

The app will open on a local link like:

```text
http://localhost:8501
```

## Deploy On Streamlit Community Cloud

1. Upload the project to GitHub.

2. Make sure these files are included:

```text
app.py
requirements.txt
readme.md
.streamlit/secrets.example.toml
تعديلات ال gui.md
```

3. Make sure these files are not uploaded:

```text
venv/
.streamlit/secrets.toml
.DS_Store
```

4. Go to Streamlit Community Cloud and create a new app.

5. Choose the GitHub repository, branch, and set the main file path to:

```text
app.py
```

6. Add this secret in the Streamlit app settings:

```toml
GEMINI_API_KEY = "YOUR_REAL_KEY_HERE"
```

7. Deploy the app and share the public link.

## Important

Never share or upload your real `.streamlit/secrets.toml` file. It contains your private Gemini API key.

Each person running the app locally needs their own Gemini API key, unless the app is deployed online and the key is configured in the hosting platform.

## Project Structure

```text
study-assistant-streamlit/
├── app.py
├── requirements.txt
├── readme.md
├── تعديلات ال gui.md
├── .gitignore
├── .streamlit/
│   ├── secrets.example.toml
│   └── secrets.toml
└── venv/
```
