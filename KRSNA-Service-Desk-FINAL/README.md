# KRSNA Service Desk

A role-based IT support ticket management web app built with **Python + Streamlit + SQL (SQLite/MySQL)**.

## Features
- **3 roles:** Admin, Employee (support staff), Customer.
- **Admin:** assigns tickets to employees, tracks progress, manages users/categories, and views analytics.
- **Employee:** sees assigned tickets, updates status (In Progress / Resolved / Closed), and chats with the customer.
- **Customer:** creates an account, raises tickets, tracks status, and chats with the assigned employee.
- **Private ticket chat:** one-to-one chat between the assigned employee and the customer who raised that ticket (admins can view for oversight).
- **Notifications:** ticket creation, assignment, status updates, and new chat messages.
- **Analytics:** ticket volume, priority mix, employee workload, and resolution time + CSV export.

## Demo logins
- **Admin:** `admin@krsna.com` / `Admin@12345`
- **Employees (1-10):** `employee01@krsna.com` to `employee10@krsna.com` / `Employee@123`
- **Customers:** sign up with your own email/password from the login page.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this repo to GitHub (files at repo root, `app.py` at root).
2. On Streamlit Cloud: **New app** → select the repo → **Main file path:** `app.py`.
3. **Advanced settings → Python version:** `3.11` → **Deploy**.

No secrets required (uses SQLite by default). Optional `DATABASE_URL` can be set for MySQL.
