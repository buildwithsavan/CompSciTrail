# CompSciTrail

A clean, modular web platform built with **Django**, **Django REST Framework**, **JWT authentication**, and **Vanilla ES Modules**.

## Project Structure

```text
CompSciTrail/
├── backend/
│   ├── manage.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   ├── asgi.py
│   │   └── settings/
│   │       ├── __init__.py
│   │       ├── base.py
│   │       ├── local.py
│   │       └── production.py
│   └── apps/
│       ├── __init__.py
│       ├── public_site/
│       └── curriculum/
├── frontend/
│   ├── components/
│   ├── pages/
│   ├── layouts/
│   ├── services/
│   ├── assets/
│   └── styles/
├── static/
├── media/
├── templates/
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

1. Activate the virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
2. Copy `.env.example` to `.env` and adjust values as needed.
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run database migrations and start the development server:
   ```powershell
   python backend/manage.py migrate
   python backend/manage.py runserver
   ```
