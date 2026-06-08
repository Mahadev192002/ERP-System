# 🏢 Enterprise ERP System — Full Stack

A **production-grade ERP (Enterprise Resource Planning)** system built with:
- **Backend**: Python FastAPI + PostgreSQL + SQLAlchemy
- **Frontend**: React 18 + Recharts
- **DevOps**: Docker + Docker Compose

---

## 📁 Project Structure

```
erp_system/
├── app/                        ← FastAPI Backend
│   ├── api/v1/endpoints/       ← HTTP Route handlers
│   │   ├── auth.py             ← Login, register, JWT
│   │   ├── users.py            ← User management
│   │   ├── inventory.py        ← Products, stock, warehouses
│   │   ├── hr.py               ← Employees, attendance, leaves, payroll
│   │   ├── finance.py          ← Expenses, invoices, revenue
│   │   ├── orders.py           ← Orders, customers, payments
│   │   └── dashboard.py        ← KPIs and analytics
│   ├── core/
│   │   ├── config.py           ← App settings from .env
│   │   ├── security.py         ← JWT + password hashing
│   │   └── dependencies.py     ← Auth guards (Depends)
│   ├── models/                 ← SQLAlchemy DB tables
│   ├── schemas/                ← Pydantic request/response shapes
│   ├── services/               ← Business logic layer
│   ├── db/database.py          ← DB connection + session
│   ├── middleware/             ← Request logging
│   └── main.py                 ← App entry point
│
├── frontend/                   ← React Frontend
│   ├── src/
│   │   ├── pages/              ← Full page components
│   │   ├── components/         ← Reusable UI components
│   │   ├── services/api.js     ← All API calls (axios)
│   │   └── store/AuthContext.js← Global auth state
│   ├── public/index.html
│   └── Dockerfile
│
├── alembic/                    ← Database migrations
├── docker-compose.yml          ← Full stack Docker setup
├── Dockerfile                  ← Backend Docker image
├── requirements.txt
└── .env.example
```

---

## 🚀 METHOD 1: Run with Docker (EASIEST — Recommended)

### Prerequisites
- Install **Docker Desktop**: https://www.docker.com/products/docker-desktop/
- Install **VS Code**: https://code.visualstudio.com/

### Steps

**Step 1 — Open project in VS Code**
```bash
# Open VS Code, then File → Open Folder → select "erp_system"
# OR from terminal:
code erp_system
```

**Step 2 — Open the integrated terminal in VS Code**
```
Menu: View → Terminal   (or press Ctrl+` )
```

**Step 3 — Start everything with one command**
```bash
docker-compose up --build
```

This will:
- Download PostgreSQL and Redis images
- Build the Python backend image
- Build the React frontend image  
- Start all 4 services

**Step 4 — Open the app**

| Service | URL |
|---|---|
| 🎨 Frontend (React) | http://localhost:3000 |
| ⚡ Backend API | http://localhost:8000 |
| 📖 Swagger API Docs | http://localhost:8000/docs |
| 🔄 ReDoc API Docs | http://localhost:8000/redoc |
| ❤️ Health Check | http://localhost:8000/health |

**Default Login:**
- Email: `admin@company.com`
- Password: `Admin@123!`

---

## 💻 METHOD 2: Run Locally in VS Code (Without Docker)

### Prerequisites — Install These First

**1. Install Python 3.11+**
- Windows: https://www.python.org/downloads/ → Check "Add to PATH"
- Verify: open terminal, type `python --version`

**2. Install Node.js 18+**
- https://nodejs.org/ → Download LTS version
- Verify: `node --version` and `npm --version`

**3. Install PostgreSQL**
- https://www.postgresql.org/download/
- Remember the password you set during install!
- Default port: 5432

**4. Install VS Code Extensions** (open VS Code → Extensions panel on left sidebar)
- Python (by Microsoft) — must have
- Pylance — Python intellisense
- ES7+ React/Redux/React-Native snippets
- Thunder Client — test APIs inside VS Code (like Postman)
- GitLens — see git history

---

### Backend Setup (FastAPI)

**Step 1 — Open project folder in VS Code**
```
File → Open Folder → select "erp_system"
```

**Step 2 — Open terminal in VS Code**
```
View → Terminal  (Ctrl + `)
```

**Step 3 — Create Python virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```
✅ You should see `(venv)` at the start of your terminal prompt.

**Step 4 — Install Python packages**
```bash
pip install -r requirements.txt
```
⏳ This takes 2-3 minutes. It downloads all libraries.

**Step 5 — Setup the database**

First, create the database in PostgreSQL:
```bash
# Connect to PostgreSQL (use your password when prompted)
psql -U postgres -c "CREATE USER erp_user WITH PASSWORD 'erp_password';"
psql -U postgres -c "CREATE DATABASE erp_db OWNER erp_user;"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE erp_db TO erp_user;"
```

**Step 6 — Setup environment file**
```bash
# Copy the example file
cp .env.example .env
```
Open `.env` in VS Code and update:
```env
DATABASE_URL=postgresql+asyncpg://erp_user:erp_password@localhost:5432/erp_db
DATABASE_URL_SYNC=postgresql://erp_user:erp_password@localhost:5432/erp_db
```

**Step 7 — Run database migrations**
```bash
# Create the migration
alembic revision --autogenerate -m "initial_schema"

# Apply it to the database
alembic upgrade head
```

**Step 8 — Start the FastAPI server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

✅ You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     ✅ ERP System is ready! API docs at /docs
```

Open http://localhost:8000/docs to see the Swagger API documentation.

---

### Frontend Setup (React)

**Step 1 — Open a NEW terminal in VS Code**
```
Terminal → New Terminal  (or click the + button in terminal panel)
```

**Step 2 — Go to frontend folder**
```bash
cd frontend
```

**Step 3 — Install Node packages**
```bash
npm install
```
⏳ This takes 1-2 minutes.

**Step 4 — Start React development server**
```bash
npm start
```

✅ Browser opens automatically at http://localhost:3000

---

## 🔑 How to Login

1. Go to http://localhost:3000
2. Email: `admin@company.com`
3. Password: `Admin@123!`

---

## 📖 How to Use the API (Swagger UI)

1. Go to http://localhost:8000/docs
2. Find the **POST /api/v1/auth/login** endpoint
3. Click "Try it out"
4. Enter:
   ```json
   {
     "email": "admin@company.com",
     "password": "Admin@123!"
   }
   ```
5. Click "Execute" — you'll get back an `access_token`
6. Click the 🔒 **Authorize** button at the top
7. Enter: `Bearer YOUR_ACCESS_TOKEN_HERE`
8. Now all endpoints work!

---

## 🗄️ Database Migrations (Alembic)

When you change a model (add a column, etc.):

```bash
# Step 1: Auto-generate migration from your model changes
alembic revision --autogenerate -m "describe_what_changed"

# Step 2: Apply the migration to the database
alembic upgrade head

# Other useful commands:
alembic downgrade -1          # Undo last migration
alembic history               # Show all migrations
alembic current               # Show current DB version
```

---

## 🧪 Testing the API with Thunder Client (VS Code)

Thunder Client is a built-in Postman alternative for VS Code:

1. Install Thunder Client extension in VS Code
2. Click the thunder bolt icon in the left sidebar
3. Create a new request:
   - URL: `http://localhost:8000/api/v1/auth/login`
   - Method: POST
   - Body (JSON):
     ```json
     {"email": "admin@company.com", "password": "Admin@123!"}
     ```
4. Copy the `access_token` from the response
5. For protected endpoints, add Header:
   - Key: `Authorization`
   - Value: `Bearer <paste_your_token>`

---

## 🏗️ Architecture Explained (For Interviews)

### Backend Clean Architecture Layers

```
HTTP Request
    ↓
[API Route]         ← Handles HTTP, validates input, calls service
    ↓
[Service Layer]     ← Business logic (auth, calculations, validations)
    ↓
[Database Session]  ← SQLAlchemy ORM executes SQL
    ↓
[PostgreSQL DB]
```

### JWT Authentication Flow
```
1. User sends: POST /login {email, password}
2. Server: verifies password with bcrypt
3. Server: creates JWT token signed with SECRET_KEY
4. Client: stores token in localStorage
5. Client: sends token in every request header: Authorization: Bearer <token>
6. Server: verifies token signature on each request
7. Server: extracts user_id from token, loads user from DB
```

### RBAC (Role-Based Access Control)
```
super_admin → full access to everything
admin       → manage users, all modules
manager     → manage inventory, orders, view HR
hr          → manage employees, attendance, leaves, payroll
accountant  → manage finance, invoices, expenses
employee    → view own data, submit leaves and expenses
viewer      → read-only access
```

---

## 🛑 Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` with venv activated |
| `Connection refused 5432` | PostgreSQL is not running. Start it from Services |
| `CORS error` in browser | Backend not running. Start uvicorn first |
| `401 Unauthorized` | Token expired. Login again to get a new token |
| `Port 3000 in use` | Another app is using port 3000. Kill it or change React port |
| `npm install fails` | Try `npm install --legacy-peer-deps` |
| Docker `port in use` | Run `docker-compose down` first, then `up` again |

---

## ☁️ AWS Deployment Guide

```bash
# 1. Push to ECR (Elastic Container Registry)
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com

# 2. Build and tag images
docker build -t erp-backend .
docker tag erp-backend:latest <account>.dkr.ecr.<region>.amazonaws.com/erp-backend:latest

# 3. Push
docker push <account>.dkr.ecr.<region>.amazonaws.com/erp-backend:latest

# 4. Use RDS for PostgreSQL (not the Docker container)
# Update DATABASE_URL in your ECS task definition

# 5. Use ElastiCache for Redis
# Update REDIS_URL in your ECS task definition
```

---

## 📊 ERP Modules Summary

| Module | Features | Tables |
|--------|----------|--------|
| Auth | Login, JWT, RBAC, password reset | users, roles |
| Inventory | Products, stock, warehouses, suppliers | products, categories, suppliers, warehouses, stock_transactions |
| HR | Employees, attendance, leaves, payroll | employees, departments, attendance, leave_requests, payroll |
| Finance | Expenses, invoices, revenue tracking | expenses, invoices, revenues, finance_transactions |
| Orders | Orders, customers, payments | orders, order_items, customers, payments |
| Dashboard | KPIs, charts, analytics | (reads from all tables) |
| Audit | Activity tracking | audit_logs |

---

## 👨‍💻 Tech Stack Summary (For Resume/Interview)

- **FastAPI** — Modern Python web framework with automatic OpenAPI docs
- **PostgreSQL** — Relational database with full ACID compliance
- **SQLAlchemy** — ORM for database operations in Python
- **Alembic** — Database schema version control
- **Pydantic** — Data validation and serialization
- **JWT** — Stateless authentication tokens
- **bcrypt** — Industry-standard password hashing
- **React 18** — Component-based UI framework
- **React Router** — Client-side navigation
- **Recharts** — Data visualization charts
- **Axios** — HTTP client with interceptors
- **Docker** — Containerization for consistent deployments
- **Docker Compose** — Multi-container orchestration

---

*Built as an enterprise-grade portfolio project demonstrating full-stack development, clean architecture, and production best practices.*
