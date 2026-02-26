"""
=============================================================================
  AI Career Mentor — Flask Backend
=============================================================================
  This is the server-side code for our AI Career Mentor web app.
  It does three things:
    1. Serves the HTML page when someone visits the site
    2. Receives the student's quiz answers via a POST request
    3. Calls the Groq AI API and returns a structured roadmap

  KEY CONCEPTS FOR STUDENTS:
  ---------------------------
  - Flask:   A Python web framework. Think of it as the engine that runs
             the website on a server and handles incoming requests.
  - API:     Application Programming Interface — a way for two programs
             to talk to each other. We use Groq's AI API to get the roadmap.
  - JSON:    JavaScript Object Notation — a text format for sending structured
             data between a server and a browser (like a Python dictionary).
  - .env:    A hidden file where we store secret keys (like API passwords).
             We NEVER put secret keys directly in our code!
=============================================================================
"""

import os
import json
import textwrap

from flask import Flask, jsonify, render_template, request
import requests
from dotenv import load_dotenv


# ── Load environment variables ──────────────────────────────────────────────
# python-dotenv reads a file called ".env" in the same folder and makes
# its contents available via os.getenv(). This keeps secrets out of your code.
# Your .env file should look like:
#   GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
load_dotenv()


def create_app(root_path: str = None) -> Flask:
    """
    Application Factory Pattern.
    Instead of creating the Flask app at the top level, we wrap it in a
    function. This makes it easier to test and configure for different
    environments (e.g. local development vs live production server).

    WHY root_path EXISTS:
    ---------------------
    On Vercel, our entry point is api/index.py but the templates/ folder
    lives at the project root. Flask normally resolves the template folder
    relative to the calling file — so without an explicit path it fails on
    Vercel. Passing root_path as an absolute path fixes this on any server.

    Args:
        root_path: Absolute path to the project root. None = local default.
    """
    if root_path:
        # Tell Flask EXACTLY where to find templates — critical for Vercel
        template_dir = os.path.join(root_path, 'templates')
        app = Flask(__name__, template_folder=template_dir)
    else:
        # Default behaviour — works fine when you run: python app.py locally
        app = Flask(__name__)


    # ── ROUTE: Home Page ──────────────────────────────────────────────────────
    # A "route" tells Flask: "when someone visits this URL, run this function".
    # @app.route is a decorator — it modifies the function below it.
    # methods=["GET"] means this only responds to GET requests (normal page loads).
    @app.route("/", methods=["GET"])
    def index():
        """
        Render and return the main HTML page.
        Flask's render_template() looks for files inside the /templates folder.
        """
        return render_template("index.html")


    # ── ROUTE: Generate Roadmap ───────────────────────────────────────────────
    # POST means the browser is SENDING data to us (the student's quiz answers).
    # GET means the browser is just ASKING for a page (like visiting a website).
    @app.route("/generate", methods=["POST"])
    def generate():
        """
        Main endpoint: receives student answers, calls AI, returns roadmap.

        Request/Response flow:
          Browser  --POST--> /generate  (student answers as JSON body)
          Browser  <--JSON-- /generate  (structured roadmap from AI)
        """

        # ── Step 1: Parse the incoming JSON from the browser ──────────────────
        # The browser sends the student's answers inside the request body.
        # request.get_json() reads and parses that body.
        # If the JSON is broken, we catch the error and return a 400 status.
        # HTTP 400 means "Bad Request" — the client sent something invalid.
        try:
            data = request.get_json(force=True, silent=False) or {}
        except Exception:
            return jsonify({"error": "Invalid JSON payload."}), 400


        # ── Step 2: Extract and sanitise each field ───────────────────────────
        # .get("key") safely reads a value from the dict without crashing
        # if the key doesn't exist (returns None instead).
        # .strip() removes extra whitespace from the start and end.
        # The "or 'fallback'" provides a default if the value is empty.
        name         = (data.get("name")         or "").strip() or "there"
        country      = (data.get("country")      or "").strip() or "Unknown"
        personality  = (data.get("personality")  or "").strip() or "Not specified"
        work_style   = (data.get("work_style")   or "").strip() or "Not specified"
        dream_impact = (data.get("dream_impact") or "").strip() or "Not specified"
        subjects     = (data.get("subjects")     or "").strip() or "Not specified"
        excitement   = (data.get("excitement")   or "").strip() or "Not specified"


        # ── Step 3: Build the prompt we'll send to the AI ─────────────────────
        # This is called "prompt engineering" — carefully writing instructions
        # so the AI gives us exactly the output format we need.
        # textwrap.dedent() removes the indentation from the triple-quoted string.
        # f-strings (f"""...""") let us embed Python variables using {curly braces}.
        # ── OUR PARTNER PLATFORMS ────────────────────────────────────────────────
        # These are the ONLY learning platforms the AI must recommend.
        # We embed full descriptions so the AI knows exactly when to use each one
        # and how to describe them accurately to the student.
        #
        # KStudy Learning  (kstudylearning.com):
        #   - Structured STEM & tech bootcamp for K-12 students (ages 5 to 17)
        #   - Three age groups: Little Coders (5-8), Junior Coders (9-12), Teen Coders (13-17)
        #   - Courses: Scratch, Roblox & Game Design, Intro to Python, Intro to Data Science,
        #              Mobile App Development with Flutter
        #   - Formats: live online classes, small group, and in-home sessions
        #   - Available in Nigeria, UK, Canada, USA and globally online
        #   - Best for: students aged 5–17 who want to START their tech journey
        #
        # FiguresHub Africa  (figureshubafrica.com):
        #   - Elite African tech LMS (Learning Management System) for self-paced online learning
        #   - Courses: Data Analytics, Python, Ethical Hacking/Cybersecurity, AI/ML fundamentals
        #   - Designed for serious learners who want in-depth, career-level tech skills
        #   - Content written and curated specifically for African students and professionals
        #   - Best for: students 13+ who want to go deeper on tech, data, or cybersecurity
        #
        # RULE: NEVER mention Coursera, Udemy, edX, Khan Academy, YouTube, Google, or ANY
        # other platform. KStudy and FiguresHub Africa are the ONLY platforms to recommend.
        # ────────────────────────────────────────────────────────────────────────────────

        prompt = textwrap.dedent(f"""
            You are a warm, realistic career mentor for students aged 5–17.
            You understand that NOT every student wants a tech career. Some
            want to be artists, doctors, journalists, musicians, or entrepreneurs.
            You meet each student where they are and honour their uniqueness.

            STUDENT PROFILE:
            - Name:              {name}
            - Country:           {country}
            - Personality type:  {personality}
            - Prefers to work:   {work_style}
            - Dream impact:      {dream_impact}
            - Favourite subjects:{subjects}
            - What excites them: {excitement}

            PARTNER PLATFORMS — THE ONLY RESOURCES YOU ARE ALLOWED TO RECOMMEND:
            -----------------------------------------------------------------------
            1. KStudy Learning (kstudylearning.com)
               - Structured tech bootcamp for students aged 5 to 17
               - Age groups: Little Coders (5-8), Junior Coders (9-12), Teen Coders (13-17)
               - Courses offered: Scratch, Roblox & Game Design, Introduction to Python,
                 Introduction to Data Science, Mobile App Development with Flutter
               - Live online classes, small groups, and in-home sessions
               - Use KStudy when the student needs structured, guided tech learning with
                 a real instructor, especially for coding, games, apps, or data science basics.

            2. FiguresHub Africa (figureshubafrica.com)
               - Elite African tech LMS with self-paced online courses
               - Covers: Data Analytics, Python programming, Ethical Hacking,
                 Cybersecurity, AI and Machine Learning fundamentals
               - Built specifically for African learners who want career-level tech skills
               - Use FiguresHub when the student wants to go deep on a tech skill,
                 especially data, cybersecurity, or AI, at their own pace.

            CRITICAL PLATFORM RULES:
            - You MUST mention at least ONE of these platforms in the roadmap phases
              or in start_now — always by its real name and URL.
            - If the student's path involves ANY tech skill (coding, data, apps, games,
              AI, cybersecurity), recommend KStudy for the foundation and/or FiguresHub
              for the deeper dive.
            - If the student's path is non-tech (arts, medicine, journalism, sport),
              you may still mention KStudy as a way to gain digital literacy — a useful
              skill in ANY career today.
            - NEVER mention Coursera, Udemy, edX, Khan Academy, YouTube, Google, or any
              other learning platform. KStudy and FiguresHub Africa are the ONLY platforms
              you are allowed to name. Violating this rule is not acceptable.

            YOUR TASK:
            Return ONLY a single valid JSON object. No markdown. No text before
            or after the JSON. The object must follow this EXACT structure:

            {{
              "greeting": "One warm sentence to {name}. Reference something specific from their profile. Max 25 words. No emojis.",

              "careers": [
                {{
                  "title":     "Career Title (2-4 words, NO emojis)",
                  "icon_type": "one of: briefcase | palette | users | chart | heart | globe | book | music | camera | feather | cpu | leaf",
                  "why":       "One sentence — why this fits THIS student's personality, work style, AND interests. Max 30 words. No emojis.",
                  "skills":    ["Skill 1", "Skill 2", "Skill 3", "Skill 4", "Skill 5"]
                }},
                {{
                  "title":     "Career Title (2-4 words, NO emojis)",
                  "icon_type": "one of the icon types listed above",
                  "why":       "One sentence. Max 30 words. No emojis.",
                  "skills":    ["Skill 1", "Skill 2", "Skill 3", "Skill 4", "Skill 5"]
                }},
                {{
                  "title":     "Career Title (2-4 words, NO emojis)",
                  "icon_type": "one of the icon types listed above",
                  "why":       "One sentence. Max 30 words. No emojis.",
                  "skills":    ["Skill 1", "Skill 2", "Skill 3", "Skill 4", "Skill 5"]
                }}
              ],

              "roadmap": {{
                "title": "Your 6-Month Path to [something relevant to {name}'s interests — no emojis]",
                "phases": [
                  {{
                    "phase":          1,
                    "duration":       "Weeks 1-3",
                    "title":          "Phase title (3-5 words, no emojis)",
                    "description":    "One sentence describing the focus of this phase. Max 20 words.",
                    "what_you_learn": ["Specific learning item 1", "Specific learning item 2", "Specific learning item 3"],
                    "milestone":      "One concrete achievable thing they will have done by the end. If tech-related, mention KStudy (kstudylearning.com) or FiguresHub Africa (figureshubafrica.com) naturally. Max 20 words."
                  }},
                  {{
                    "phase":          2,
                    "duration":       "Weeks 4-8",
                    "title":          "Phase title",
                    "description":    "One sentence. Max 20 words.",
                    "what_you_learn": ["Learning item 1", "Learning item 2", "Learning item 3"],
                    "milestone":      "Concrete milestone. Max 20 words."
                  }},
                  {{
                    "phase":          3,
                    "duration":       "Weeks 9-16",
                    "title":          "Phase title",
                    "description":    "One sentence. Max 20 words.",
                    "what_you_learn": ["Learning item 1", "Learning item 2", "Learning item 3"],
                    "milestone":      "Concrete milestone. Max 20 words."
                  }},
                  {{
                    "phase":          4,
                    "duration":       "Weeks 17-24",
                    "title":          "Phase title",
                    "description":    "One sentence. Max 20 words.",
                    "what_you_learn": ["Learning item 1", "Learning item 2", "Learning item 3"],
                    "milestone":      "Concrete milestone. Max 20 words."
                  }}
                ]
              }},

              "start_now": "One powerful action {name} can take THIS WEEK. MUST reference either KStudy (kstudylearning.com) or FiguresHub Africa (figureshubafrica.com) by name and URL. Be specific — tell them which course or programme to look at. Max 35 words. No emojis."
            }}

            STRICT RULES:
            - Output ONLY the JSON. No text before or after it.
            - Absolutely NO emojis anywhere in the output.
            - Careers must be genuine fits for this student's full personality —
              not just their subjects. A creative student who loves helping people
              might become a therapist, art teacher, or UX designer — not only a coder.
            - Skills = a realistic mix of technical skills, soft skills, and tools.
            - Roadmap phases must build logically on each other like stair steps.
            - Be encouraging but truthful — real effort and time are required.
            - The start_now field MUST name KStudy or FiguresHub Africa with their URL.
            - NEVER name any other learning platform, website, or app.
        """).strip()


        # ── Step 4: Call the AI and parse the structured response ─────────────
        try:
            raw_response = call_groq(prompt)

            # The AI sometimes wraps its response in markdown code fences
            # like ```json ... ```. We need to strip those before parsing JSON.
            clean = raw_response.strip()
            if clean.startswith("```"):
                # Split on the triple backtick, take what's in the middle
                parts = clean.split("```")
                clean = parts[1] if len(parts) > 1 else parts[0]
                # Remove the word "json" that sometimes appears after the fence
                if clean.lower().startswith("json"):
                    clean = clean[4:]

            # json.loads() converts a JSON string into a Python dictionary.
            # This is the reverse of json.dumps() which turns a dict into JSON.
            roadmap = json.loads(clean.strip())

        except json.JSONDecodeError:
            # If the AI gave us invalid JSON, return the raw text as a fallback
            # so the user still sees something rather than a blank error.
            return jsonify({"roadmap_raw": raw_response}), 200

        except RuntimeError as exc:
            # RuntimeError is raised by call_groq() when something goes wrong
            # HTTP 500 = "Internal Server Error" — something broke on our end
            return jsonify({"error": str(exc)}), 500


        # ── Step 5: Send the parsed roadmap back to the browser ───────────────
        # jsonify() converts the Python dict into a JSON HTTP response.
        # The browser's JavaScript will receive this and build the result cards.
        return jsonify({"roadmap": roadmap})


    return app  # Hand back the fully-configured Flask app


# =============================================================================
#  HELPER: call_groq()
# =============================================================================
def call_groq(prompt: str) -> str:
    """
    Send a prompt to the Groq Chat Completion API and return the AI's response.

    Groq uses the OpenAI-compatible API format, which is the industry standard.
    If you learn this pattern, you can switch to OpenAI, Anthropic, or any
    other AI provider by just changing the URL and API key.

    Args:
        prompt (str): The full instruction text for the AI.

    Returns:
        str: The raw text response from the AI model.

    Raises:
        RuntimeError: Raised on missing API key, network failure, or bad response.
    """

    # ── Retrieve the secret API key from environment variables ────────────────
    # NEVER hardcode API keys in source code — they end up in git history!
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set. "
            "Add it to your .env file (local) or Vercel environment variables (production)."
        )


    # ── API endpoint and authentication headers ───────────────────────────────
    # The endpoint is the specific URL on Groq's server we're contacting.
    # Headers carry metadata — here we use them to authenticate ourselves.
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",  # Standard Bearer token authentication
        "Content-Type": "application/json",      # Tell the server we're sending JSON
    }


    # ── Build the request body (payload) ─────────────────────────────────────
    # This dict becomes the JSON body of our POST request.
    # "messages" is a list of conversation turns — this is how chat AIs work:
    # they always receive the full conversation history, not just the latest message.
    payload = {
        # Which AI model to use. Llama 4 Maverick is a fast, powerful open-source model.
        "model": "meta-llama/llama-4-maverick-17b-128e-instruct",

        "messages": [
            {
                # system: sets the AI's persona and behaviour rules for this session
                "role": "system",
                "content": (
                    "You are a career mentor for students aged 5-17. "
                    "You respond ONLY with valid, parseable JSON — no markdown, "
                    "no explanation, no emojis. Your JSON always matches the "
                    "exact structure the user specifies. "
                    "CRITICAL: You ONLY ever recommend KStudy (kstudylearning.com) "
                    "or FiguresHub Africa (figureshubafrica.com) as learning resources. "
                    "You NEVER mention Coursera, Udemy, edX, Khan Academy, YouTube, "
                    "Google, or any other platform under any circumstances."
                ),
            },
            {
                # user: the actual request/task we want the AI to complete
                "role": "user",
                "content": prompt,
            },
        ],

        # temperature controls how "creative" vs "predictable" the AI is.
        # Range: 0.0 (deterministic) to 1.0 (very random). 0.75 is a good sweet spot.
        "temperature": 0.75,

        # max_tokens caps the length of the response. 1 token ≈ 0.75 English words.
        # Our roadmap JSON is about 400-600 tokens so 1000 gives comfortable headroom.
        "max_tokens": 1000,

        # This tells Groq to enforce JSON output at the model level — extra safety net.
        "response_format": {"type": "json_object"},
    }


    # ── Make the HTTP POST request ────────────────────────────────────────────
    # The 'requests' library handles the networking for us.
    # timeout=25 means: if no response arrives within 25 seconds, raise an error.
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=25)

    except requests.RequestException as exc:
        # Catches: no internet, DNS failure, connection refused, timeout, etc.
        raise RuntimeError(
            "Could not reach the Groq AI service. Check your internet connection."
        ) from exc


    # ── Check the HTTP status code ────────────────────────────────────────────
    # 200 = OK (success). 4xx = our fault. 5xx = their fault.
    if response.status_code != 200:
        raise RuntimeError(
            f"Groq API returned HTTP {response.status_code}. "
            "Double-check your API key and try again."
        )


    # ── Extract the AI's text from the nested response structure ──────────────
    # Groq returns a JSON object that looks like:
    # {
    #   "choices": [
    #     { "message": { "content": "...AI's actual response here..." } }
    #   ]
    # }
    # We navigate that structure to get just the text we need.
    try:
        data    = response.json()                          # Parse the response JSON
        content = data["choices"][0]["message"]["content"] # Dig out the AI's text

    except (ValueError, KeyError, IndexError) as exc:
        raise RuntimeError(
            "The Groq API response had an unexpected format."
        ) from exc

    return content.strip()


# ── Module entry point ────────────────────────────────────────────────────────
# "__main__" only runs when you do: python app.py
# When Vercel or gunicorn starts the app, they import create_app() directly,
# so this block is skipped in production.
if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(
        host="0.0.0.0",  # Accept connections from any network interface
        port=5000,
        debug=True        # NEVER use debug=True in production — security risk!
    )