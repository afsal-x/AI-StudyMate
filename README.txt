AI StudyMate — Final Demo Build

This folder contains the complete Flask/MySQL project and the corrected AI assistant template.

BEFORE RUNNING
1. Keep your existing MySQL database `ai_studymate` and import `ai_studymate_schema.sql` only if the tables do not already exist. Do not drop your current database.
2. Install requirements:  python -m pip install -r requirements.txt
3. Copy `.env.example` to `.env`, then replace PASTE_YOUR_OWN_KEY_HERE with your own Gemini API key. Do not share the key or upload `.env`.
4. The app's database connection currently uses the local MySQL settings already present in app.py. If your local MySQL credentials differ, update get_db_connection() to match your own setup.
5. Run from this folder:  python app.py
6. Open http://127.0.0.1:5000

AI ASSISTANT NOTES
- GEMINI_MODEL can be changed in .env. The default is gemini-3.7-flash, which produced responses during the user's testing. API availability and quotas can still vary.
- The assistant prompt requests headings/lists on separate lines and plain-text formulas. The HTML template renders Markdown, converts common LaTeX fragments to readable text, and escapes raw HTML.
- HTTP 503 means the remote Gemini service is temporarily unavailable/busy; it is not a template formatting error. Retry after a short wait.

DEMO CHECKLIST
- Register/login
- Dashboard
- Subjects
- Study planner
- Daily tasks
- AI study assistant (simple explanation, quiz, summary)

Do not share your `.env` or API key.
