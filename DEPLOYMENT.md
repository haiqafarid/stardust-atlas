# Deployment Guide — Stardust Atlas (Streamlit on Render)

This guide deploys the Stardust Atlas dashboard to **Render**, one of the three platforms in the course's *Deploying Projects to the Cloud* guide. Render is the right choice here because the guide describes it as *"ideal when you need a persistent backend server"* — and Streamlit is exactly that: a long-running Python server, not a static site.

> **Why not Vercel?** Vercel (also in the guide) is built for static sites and short-lived serverless functions. Streamlit holds a live WebSocket connection open for the whole session, which Vercel's serverless model can't sustain. Use Render or Railway for Streamlit.

---

## 1. Prerequisites (per the guide's §2)

- [x] Project pushed to a GitHub repository.
- [x] `requirements.txt` committed (Streamlit, Pandas, NumPy, Matplotlib, Seaborn).
- [x] `app.py` runs locally with `streamlit run app.py`.
- [x] A free Render account (sign in with GitHub for the fastest setup).

The repo already includes two files that make deployment one click:
- `.streamlit/config.toml` — server settings so Streamlit behaves behind Render's proxy.
- `render.yaml` — infrastructure-as-code so Render auto-configures the service.

---

## 2. Deploy on Render — step by step (mirrors the guide's §4.2)

### Step 1 — Push to GitHub
```bash
git add .
git commit -m "Stardust Atlas — Streamlit dashboard"
git push origin main
```

### Step 2 — Create the service
Go to <https://render.com> → sign in with GitHub → **New + → Web Service** → select your `stardust-atlas` repo.

### Step 3 — Configure (or let render.yaml do it)
If Render detects `render.yaml`, it fills these in automatically. Otherwise set them by hand:

| Field | Value |
| --- | --- |
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0` |
| Plan | Free |

The `$PORT` variable is injected by Render — never hard-code a port (this is exactly the "PORT not bound" pitfall called out in the guide's troubleshooting section).

### Step 4 — Create the service
Click **Create Web Service**. Render installs dependencies and boots the app; watch the live logs. On success you get a URL like:

```
https://stardust-atlas.onrender.com
```

### Step 5 — Verify
Open the URL and confirm:
- KPI cards render at the top.
- Every sidebar filter updates all charts simultaneously.
- All 10 charts (+ bonus) display correctly.

### Step 6 — Custom domain (optional)
Settings → **Custom Domains** → add your domain. TLS is issued automatically via Let's Encrypt.

> **Note on the free tier (from the guide's troubleshooting):** Render free web services sleep after ~15 minutes of inactivity, so the first visit after a nap takes ~30 seconds to wake. That's fine for a class demo; upgrade or add an uptime pinger if you need it always-warm.

---

## 3. Alternative — Railway (also in the guide)

1. <https://railway.app> → **New Project → Deploy from GitHub repo** → select the repo.
2. Nixpacks auto-detects Python from `requirements.txt`.
3. Settings → Deploy → **Start Command**:
   ```
   streamlit run app.py --server.port $PORT --server.address 0.0.0.0
   ```
4. Settings → Networking → **Generate Domain** → you get `https://stardust-atlas.up.railway.app`.

---

## 4. Simplest path — Streamlit Community Cloud

Not in the course guide, but it's the purpose-built host for Streamlit and the least friction:

1. <https://share.streamlit.io> → sign in with GitHub.
2. **New app** → pick the repo, branch `main`, main file `app.py`.
3. **Deploy** → you get `https://stardust-atlas.streamlit.app`.

It reads `requirements.txt` automatically and redeploys on every push.

---

## 5. Pre-launch checklist (per the guide's §8)

- [ ] Code pushed to `main`.
- [ ] `requirements.txt` lists every import.
- [ ] App boots locally with `streamlit run app.py`.
- [ ] Start command binds to `$PORT` (not a hard-coded port).
- [ ] Production URL added to `README.md`.
- [ ] All filters + charts verified on the live URL.

---

## 6. Reference

- Render docs: <https://render.com/docs>
- Railway docs: <https://docs.railway.app>
- Streamlit deployment docs: <https://docs.streamlit.io/deploy>
