# VoiceReach AI — Deployment & Operations Guide

## 1. Local Development
1. Set `DATABASE_URL` in `.env` with your PostgreSQL credentials.
2. Run database migrations:
   ```powershell
   cd backend
   ..\venv\Scripts\flask.exe --app run.py db upgrade
   ```
3. Start the backend (`..\venv\Scripts\python.exe run.py`) and frontend (`cd frontend; npm run dev`).

## 2. Production Docker Compose
```bash
docker compose up -d --build
```
Nginx listens on port `80` and proxies `/api/` to Gunicorn (`backend:5000`) and `/` to the built React frontend. For HTTPS, terminate TLS with Certbot/Let's Encrypt or a cloud load balancer in front of Nginx.

## 3. PostgreSQL Backup & Restore
**Backup:**
```bash
docker compose exec postgres pg_dump -U postgres voicereach_db > voicereach_backup.sql
```
**Restore:**
```bash
cat voicereach_backup.sql | docker compose exec -T postgres psql -U postgres voicereach_db
```
