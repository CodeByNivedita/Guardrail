# Deployment Guide — Docker + AWS EC2 (free tier) + GitHub Actions

## What this sets up

- `backend.Dockerfile` — containerizes the FastAPI backend.
- `frontend.Dockerfile` — multi-stage build: builds the Vite app, serves it via nginx.
- `nginx/nginx.conf` — serves the frontend and reverse-proxies `/api/*` to the backend container, so the browser only ever talks to one origin (no CORS to configure in production).
- `docker-compose.yml` — runs both containers together.
- `.github/workflows/ci.yml` — runs the pytest suite + frontend build on every push/PR.
- `.github/workflows/deploy.yml` — SSHes into your EC2 instance and redeploys after CI passes on `main`.

## File placement

Copy these into your project root (same level as `backend/` and `frontend/`):

```
SecurityGuardrail/
├── backend/
├── frontend/
├── backend.Dockerfile
├── frontend.Dockerfile
├── docker-compose.yml
├── .env.example
├── nginx/
│   └── nginx.conf
└── .github/
    └── workflows/
        ├── ci.yml
        └── deploy.yml
```

## 1. Test locally with Docker first

```bash
cp .env.example .env
# edit .env — fill in GEMINI_API_KEY and (optionally) GATEWAY_API_KEY

docker compose up --build
```

Open `http://localhost` — the frontend is served by nginx, which proxies `/api/*` to the backend container. `docker compose down` to stop.

## 2. Launch the EC2 instance

1. AWS Console → EC2 → **Launch instance**.
2. AMI: **Ubuntu 24.04 LTS**. Instance type: **t2.micro** (free tier eligible).
3. Create/select a key pair — download the `.pem` file, you'll need it for SSH and for the GitHub secret.
4. **Security group** — allow inbound:
   - SSH (22) from your IP
   - HTTP (80) from anywhere (0.0.0.0/0)
5. Launch, note the instance's **public IP**.

## 3. Install Docker on the instance

SSH in and run:

```bash
ssh -i your-key.pem ubuntu@<EC2_PUBLIC_IP>

sudo apt update
sudo apt install -y docker.io docker-compose-plugin git
sudo usermod -aG docker $USER
newgrp docker
```

## 4. Clone your repo and do a first manual deploy

```bash
git clone https://github.com/<your-username>/<your-repo>.git ~/SecurityGuardrail
cd ~/SecurityGuardrail

cp .env.example .env
nano .env   # fill in GEMINI_API_KEY, GATEWAY_API_KEY

docker compose up -d --build
```

Visit `http://<EC2_PUBLIC_IP>` — the console should load and show "backend online".

## 5. Wire up GitHub Actions auto-deploy

In your GitHub repo → **Settings → Secrets and variables → Actions**, add:

| Secret | Value |
|---|---|
| `EC2_HOST` | your EC2 public IP |
| `EC2_USERNAME` | `ubuntu` |
| `EC2_SSH_KEY` | contents of your `.pem` file (paste the whole thing) |

Push to `main` — `ci.yml` runs the test suite, and if it passes, `deploy.yml` SSHes in, pulls the latest code, and rebuilds the containers.

## API authentication — what `GATEWAY_API_KEY` does and doesn't protect against

Setting `GATEWAY_API_KEY` requires the `X-API-Key` header on `/api/chat`. The frontend is built with the same key baked in, so the console keeps working. Be clear-eyed about what this buys you: **since this is a browser-rendered SPA calling the API directly, that key is visible to anyone who opens dev tools** — it stops casual/automated bots from hitting your endpoint directly and burning your Gemini quota, but it is not a substitute for real per-user auth. The rate limiter (20 req/60s per IP) is your main defense against sustained abuse. If you want real protection later, that means user accounts + server-side session tokens — a bigger addition, not a quick config change.

## Costs to be aware of

- **EC2 t2.micro**: free for 750 hrs/month for the first 12 months on a new AWS account; after that, a few dollars/month.
- **Gemini API**: check your current quota/pricing tier — this is the main variable cost if the deployed URL gets real traffic.
- Nothing here provisions HTTPS. For a portfolio demo over HTTP this is usually fine; adding a domain + Let's Encrypt (via certbot or Caddy) is a reasonable next step if you want `https://`.
