# Phase 1 – Project Foundation Setup Guide

All commands below run **locally** on your development machine (Windows PowerShell or Linux bash).

## 1. Environment Configuration
Copy `.env.example` to `.env` at the repository root and set secure values for `DJANGO_SECRET_KEY` and `DB_PASSWORD`.

## 2. Start MySQL 8.0 (Local via Docker)
```bash
docker compose up -d mysql
```
Wait until `docker compose ps` reports `kubeops-mysql` as `healthy`.

## 3. Backend Setup (Django + DRF + MySQL)
```powershell
cd backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```
*(In `createsuperuser`, you can promote the user's `role` to `ADMIN` via Django Admin at `http://127.0.0.1:8000/admin/` or `manage.py shell`.)*

## 4. Frontend Setup (React + Axios)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` and sign in with your Django user.
