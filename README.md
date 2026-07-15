# ChurnScope — Deploy on Render

## What's in here
```
churnscope_render_deploy/
├── app.py             # Flask app (reads PORT from env, gunicorn-ready)
├── model/              # pickled sklearn pipeline
├── templates/           # dashboard HTML
├── static/              # CSS + JS
├── requirements.txt      # pinned deps incl. gunicorn
├── Procfile              # tells Render how to start the app
├── render.yaml            # optional one-click Blueprint config
├── runtime.txt             # pins Python version
└── .gitignore
```

## Deploy steps

1. **Push this folder to a GitHub repo** (Render deploys from Git).
   ```bash
   cd churnscope_render_deploy
   git init
   git add .
   git commit -m "ChurnScope dashboard"
   git branch -M main
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

2. **On [render.com](https://render.com):**
   - New → Web Service → connect your repo
   - Render should auto-detect `render.yaml` and fill in the settings. If not, set manually:
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`
     - **Runtime:** Python 3
   - Plan: Free tier works fine for a demo (spins down when idle — first request after idle takes ~30s to wake up)

3. Click **Create Web Service**. Render builds and gives you a URL like `https://churnscope.onrender.com`.

## Notes
- The model was pickled with scikit-learn 1.6.1 — `requirements.txt` pins that exact version so it unpickles without warnings.
- `app.py` loads the model using a path relative to the script's own location, so it works no matter what directory Render runs it from.
- No environment variables are required — Render sets `PORT` automatically and the app reads it.
- Free-tier Render services sleep after 15 minutes of inactivity; upgrade to a paid instance if you need it always warm.
