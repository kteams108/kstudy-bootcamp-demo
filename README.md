# AI-Powered Student Roadmap Demo

Minimal Flask web app where teenagers can enter their interests and get an AI-generated, personalized career and tech roadmap.

## Quick start

1. **Create and activate a virtual environment (recommended)**

```bash
cd "C:\Users\divze\OneDrive\Documents\web projects\demo-class"
python -m venv venv
venv\Scripts\activate
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure your OpenRouter API key**

Create a file named `.env` next to `app.py`:

```bash
type NUL > .env
```

Then open `.env` and add:

```bash
OPENROUTER_API_KEY=your_real_api_key_here
```

Alternatively, you can set `OPENROUTER_API_KEY` as a normal environment variable in your shell or system settings.

4. **Run the app**

```bash
python app.py
```

Then visit `http://localhost:5000` in your browser.

## Notes

- Uses **Flask** on the backend, **Tailwind CSS (CDN)** on the frontend, and **OpenRouter** for AI completions.
- Model used: `openai/gpt-4o-mini` (cost-effective and fast for demos).
- Response is kept under ~250 words and formatted as simple bullet points for easy reading in classroom demos.

