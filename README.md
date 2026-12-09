# 💰 Expense Tracker – Full Stack Application

A full-stack expense management application that allows users to securely register, log in, and manage their daily expenses. Users can track their spending, organize expenses by category, filter transactions, and view monthly spending summaries through an interactive dashboard.

**Key Principle:** Every user can securely manage and access only their own expense records.

## 🚀 Features

### 🔐 Authentication & Security
- User registration and login.
- Password hashing using bcrypt.
- JWT-based authentication.
- Protected API endpoints.
- User-specific expense access and ownership validation.

### 💸 Expense Management
- Add, view, update, and delete expenses.
- Store expense title, amount, category, date, and optional note.
- Organize expenses using default categories.
- Add custom expense categories.

### 📊 Dashboard & Reports
- View total spending for the current month.
- View category-wise spending totals.
- Filter expenses by category.
- Filter expenses by date range.
- Visualize category-wise spending using a bar chart.
- Export expense records as a CSV file.

### 📚 API Documentation
- RESTful APIs built using FastAPI.
- Interactive Swagger documentation.
- JWT-protected endpoints.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | Backend framework and REST APIs |
| PostgreSQL | Relational database |
| SQLAlchemy | ORM and database operations |
| Pydantic | Data validation and schemas |
| JWT | Authentication and authorization |
| bcrypt | Password hashing |
| React.js | Frontend development |
| Vite | Frontend development server |
| React Router | Client-side routing |
| Axios | API integration |
| CSS | User interface styling |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
expense-tracker/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── security.py
│   │   │   └── deps.py
│   │   │
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── main.jsx
│   │   ├── styles.css
│   │   └── utils.js
│   │
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or later
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/TANIYADHIMAN008/expense-tracker.git
cd expense-tracker
```

### 2. Create the Database

Open PostgreSQL or pgAdmin and execute:

```sql
CREATE DATABASE expense_tracker;
```

### 3. Backend Setup

Navigate to the backend directory:

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Configure the environment variables in `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@127.0.0.1:5432/expense_tracker
SECRET_KEY=YOUR_SECRET_KEY
```

Replace the placeholders with your own PostgreSQL password and a securely generated secret key.

Start the backend server:

```powershell
uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

Swagger API documentation: http://127.0.0.1:8000/docs

### 4. Frontend Setup

Open a new terminal from the project root and navigate to the frontend directory:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the frontend development server:

```powershell
npm run dev
```

Frontend URL: http://localhost:5173

## 🔗 API Endpoints

All expense and category endpoints require JWT authentication.

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/api/auth/register` | Register a new user | No |
| POST | `/api/auth/login` | User login and JWT generation | No |
| GET | `/api/categories` | Get available categories | Yes |
| POST | `/api/categories` | Create a category | Yes |
| POST | `/api/expenses` | Create an expense | Yes |
| GET | `/api/expenses` | Retrieve user expenses | Yes |
| PUT | `/api/expenses/{id}` | Update an expense | Yes |
| DELETE | `/api/expenses/{id}` | Delete an expense | Yes |
| GET | `/api/expenses/summary` | Monthly spending summary | Yes |
| GET | `/api/expenses/export` | Export expenses as CSV | Yes |

### Authentication

After login, include the returned JWT token in the request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### Expense Filtering

The expense listing endpoint supports:

- `category_id` – Filter by expense category.
- `from` – Filter from a start date.
- `to` – Filter up to an end date.

Example:

```http
GET /api/expenses?category_id=1&from=2026-12-01&to=2026-12-31
```

## 🧪 Testing

The following application workflows have been tested:

- User registration and login.
- Password-based authentication.
- Protected API access.
- Expense creation, retrieval, updating, and deletion.
- Category-based filtering.
- Date-range filtering.
- Monthly and category-wise spending summaries.
- CSV export.
- User data isolation between different accounts.
- Frontend and backend integration.

## 📄 Application Screenshots & Testing Evidence

A detailed PDF containing screenshots of the application and its tested features, including authentication, expense management, filtering, dashboard summaries, user data isolation, and CSV export.

**[📎 View Complete Application Screenshots & Testing Evidence (PDF)](https://drive.google.com/file/d/1DG36lTM1MrtdEMVFehbdKTIW2Dzn7M9U/view?usp=sharing)**

## 🔒 Security Considerations

- Passwords are stored as bcrypt hashes.
- JWT authentication protects private endpoints.
- Expense operations validate user ownership.
- Database credentials and secret keys are stored in environment variables.
- Environment files are excluded from version control using `.gitignore`.

**Important:** Never upload actual `.env` files, database passwords, JWT tokens, or secret keys to GitHub.

## 👩‍💻 Author

**Taniya Dhiman**

- GitHub Profile: [TANIYADHIMAN008](https://github.com/TANIYADHIMAN008)
- Project Repository: [Expense Tracker](https://github.com/TANIYADHIMAN008/expense-tracker)

---

*Developed as a full-stack project to demonstrate practical skills in backend development, REST API design, database management, authentication, and frontend development.*
