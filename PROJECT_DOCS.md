
# InventoryManager — Project Documentation

A full-stack **Inventory Management** application with a **Python FastAPI** backend and a **React (Vite)** frontend.  
Users can sign up, sign in, and perform CRUD operations on inventory items — all backed by **MongoDB**.

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Backend (FastAPI)](#backend-fastapi)
  - [Entry Point — main.py](#entry-point--mainpy)
  - [Config — settings.py](#config--settingspy)
  - [Database — mongodb.py](#database--mongodbpy)
  - [Models](#models)
  - [Services](#services)
  - [Routes (API Endpoints)](#routes-api-endpoints)
  - [Middleware](#middleware)
- [Frontend (React + Vite)](#frontend-react--vite)
  - [Entry Point — index.jsx](#entry-point--indexjsx)
  - [App.jsx — Main Application Shell](#appjsx--main-application-shell)
  - [Pages](#pages)
  - [Components](#components)
  - [Contexts](#contexts)
  - [Config — config.js](#config--configjs)
- [How Everything Connects](#how-everything-connects)
- [How to Run](#how-to-run)
- [Environment Variables](#environment-variables)
- [API Reference](#api-reference)

---

## Architecture Overview

```
┌──────────────────────────────┐       HTTP (REST)        ┌──────────────────────────────┐
│                              │ ◄──────────────────────► │                              │
│     React Frontend           │    localhost:5173         │     FastAPI Backend           │
│     (Vite + TailwindCSS)     │    ──────────►           │     localhost:8001            │
│                              │    /items, /auth/*        │                              │
└──────────────────────────────┘                          └────────────┬─────────────────┘
                                                                      │
                                                                      │ Motor (async)
                                                                      ▼
                                                          ┌──────────────────────────────┐
                                                          │       MongoDB                │
                                                          │    localhost:27017            │
                                                          │  DB: app_db                  │
                                                          │  Collections: items, users   │
                                                          └──────────────────────────────┘
```

---

## Project Structure

```
test ai/
├── .env                       # Environment variables (not committed)
├── .env.example               # Template for .env
├── .gitignore
├── package.json               # Root — runs both servers via "concurrently"
├── requirements.txt           # Python dependencies
│
├── src/                       # ── BACKEND (Python / FastAPI) ──
│   ├── main.py                # App factory, startup/shutdown hooks, router discovery
│   ├── config/
│   │   └── settings.py        # Pydantic Settings (loaded from .env)
│   ├── database/
│   │   └── mongodb.py         # Motor async MongoDB wrapper + CRUD helpers
│   ├── models/
│   │   ├── item.py            # Item Pydantic schemas (Item, ItemCreate, ItemUpdate)
│   │   └── user.py            # User Pydantic schemas (User, UserCreate, UserLogin)
│   ├── services/
│   │   ├── item_service.py    # Business logic for items
│   │   └── user_service.py    # Business logic for users (password hashing, JWT)
│   ├── routes/
│   │   ├── items.py           # /items CRUD endpoints
│   │   ├── auth.py            # /auth/signup, /auth/signin, /auth/me
│   │   └── system.py          # / (welcome) and /health
│   └── middleware/
│       ├── cors.py            # CORS configuration
│       └── error_handler.py   # Global exception handlers
│
├── my-react-app/              # ── FRONTEND (React / Vite) ──
│   ├── index.html             # HTML shell, loads /src/index.jsx
│   ├── package.json           # Frontend dependencies & scripts
│   ├── vite.config.js         # Vite + React plugin config
│   ├── tailwind.config.js     # TailwindCSS config
│   ├── postcss.config.js      # PostCSS (Tailwind integration)
│   └── src/
│       ├── index.jsx          # ReactDOM root, wraps App with AuthProvider
│       ├── index.css          # Global styles (Tailwind imports)
│       ├── config.js          # API_URL and AUTH_API_URL constants
│       ├── App.jsx            # Router, Nav bar, all route definitions
│       ├── List.jsx           # Item list page (grid of inventory cards)
│       ├── Details.jsx        # Single item detail page + delete
│       ├── contexts/
│       │   └── AuthContext.jsx # Auth state (user, login, logout, token)
│       ├── components/
│       │   └── ProtectedRoute.jsx  # Redirects to /landing if not authenticated
│       └── pages/
│           ├── Landing.jsx    # Marketing / hero landing page
│           ├── SignIn.jsx     # Username + password sign in form
│           ├── SignUp.jsx     # Username + email + password sign up form
│           └── UserProfile.jsx # Displays current user's info
│
└── tests/                     # Backend tests (pytest)
```

---

## Backend (FastAPI)

### Entry Point — `main.py`

| File | `src/main.py` |
|------|---------------|
| **What it does** | Creates and configures the FastAPI application via a `create_app()` factory function. |

Key responsibilities:

1. **Startup hook** — Connects to MongoDB via `db.connect()`. If MongoDB is unavailable, it logs a warning instead of crashing.
2. **Shutdown hook** — Closes the MongoDB connection.
3. **Middleware** — Attaches CORS and global error handlers.
4. **Auto-discovers routers** — Scans `src/routes/` at import time using `pkgutil.walk_packages()`. Any module that exposes a `router` variable (an `APIRouter` instance) is automatically registered. This means you can add new route files without touching `main.py`.

```python
app = create_app()   # module-level so Uvicorn can find it as src.main:app
```

---

### Config — `settings.py`

| File | `src/config/settings.py` |
|------|--------------------------|
| **What it does** | Centralised app configuration using `pydantic-settings`. Reads from `.env` file. |

Key settings:

| Setting | Default | Purpose |
|---------|---------|---------|
| `APP_NAME` | `"FastAPI Application"` | Used in welcome route |
| `MONGODB_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `MONGODB_DB` | `app_db` | Database name |
| `MONGODB_COLLECTION` | `items` | Collection for items |
| `SECRET_KEY` | `supersecretkey` | JWT signing key |
| `CORS_ORIGINS` | `["*"]` | Allowed origins |
| `HOST` / `PORT` | `0.0.0.0` / `8000` | Server bind (overridden by CLI to `8001`) |

---

### Database — `mongodb.py`

| File | `src/database/mongodb.py` |
|------|---------------------------|
| **What it does** | Async MongoDB client using **Motor** (async wrapper for PyMongo). Provides all CRUD operations. |

The `Database` class:

- **`connect()`** — Creates `AsyncIOMotorClient`, selects DB and collection, seeds sample data if empty.
- **`close()`** — Closes the client.
- **`_seed_sample_data()`** — Inserts 3 sample items (Laptop, Mouse, Keyboard) into an empty collection.
- **`_normalize_id()`** — Converts string IDs to `ObjectId` for MongoDB queries.
- **`_serialize_document()`** — Converts `_id` (ObjectId) → `id` (string) for JSON-friendly output.
- **Item CRUD** — `create_item`, `get_item`, `get_items`, `update_item`, `delete_item`
- **User CRUD** — `get_user_by_username`, `get_user_by_email`, `get_user_by_id`, `create_user`

A singleton `db = Database()` is imported by routes and services.

---

### Models

#### `item.py` — Item Schemas

| Schema | Purpose |
|--------|---------|
| `ItemBase` | Common fields: `name`, `description`, `price`, `quantity` |
| `ItemCreate` | Extends `ItemBase` — used for creation requests |
| `ItemUpdate` | All fields optional — used for PATCH requests |
| `Item` | Extends `ItemBase` + adds `id`. Has a `model_validator` to normalize `_id` → `id` |

#### `user.py` — User Schemas

| Schema | Purpose |
|--------|---------|
| `UserBase` | `username`, `email` |
| `UserCreate` | Extends `UserBase` + `password` (plaintext, hashed before storage) |
| `UserLogin` | `username` + `password` |
| `User` | Extends `UserBase` + `id` + `hashed_password` |

---

### Services

Services encapsulate **business logic** and sit between routes and the database.

#### `item_service.py`

Thin wrapper around `Database` item methods — `create`, `get_by_id`, `get_all`, `update`, `delete`.

#### `user_service.py`

Handles authentication logic:

| Method | What it does |
|--------|--------------|
| `_hash_password()` | Hashes with **bcrypt** |
| `_verify_password()` | Compares plaintext vs bcrypt hash |
| `create_access_token()` | Creates a JWT (HS256) with 24-hour expiry using **python-jose** |
| `_decode_token()` | Decodes and verifies JWT |
| `create_user()` | Hashes password, stores user in DB |
| `authenticate_user()` | Looks up user by username, verifies password |

---

### Routes (API Endpoints)

All routers are auto-discovered and registered by `main.py`.

#### `/items` — `routes/items.py`

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/items` | Create a new item |
| `GET` | `/items` | List all items (supports `skip` & `limit` query params) |
| `GET` | `/items/{item_id}` | Get item by ID |
| `PATCH` | `/items/{item_id}` | Update item fields |
| `DELETE` | `/items/{item_id}` | Delete item |

#### `/auth` — `routes/auth.py`

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/auth/signup` | Register new user → returns JWT + user info |
| `POST` | `/auth/signin` | Login → returns JWT + user info |
| `GET` | `/auth/me` | Get current user (requires `Authorization: Bearer <token>` header) |

#### System — `routes/system.py`

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Welcome message with app name and version |
| `GET` | `/health` | Health check (`{"status": "healthy"}`) |

---

### Middleware

#### `cors.py`

Adds `CORSMiddleware` to allow cross-origin requests from the React dev server. Origins, methods, headers, and credentials are all configured via `settings.py`.

#### `error_handler.py`

Registers two global exception handlers:

1. **HTTP exceptions** — Returns structured JSON `{ "detail": ..., "status_code": ... }`
2. **Unhandled exceptions** — Catches everything else and returns a generic 500 error.

---

## Frontend (React + Vite)

Built with **React 19**, **Vite 6**, **React Router 6**, and **TailwindCSS 4**.

### Entry Point — `index.jsx`

Renders `<App />` wrapped in `<AuthProvider>` (which provides auth state to the entire app) inside `<React.StrictMode>`.

### `App.jsx` — Main Application Shell

This is the heart of the frontend. It contains:

1. **`App` component** — Wraps everything in `<BrowserRouter>`.
2. **`AppContent` component** — The actual layout:
   - **Navbar** — Shows "InventoryManager" branding. If logged in: shows a user avatar button with a dropdown (profile link + logout). If not: shows Sign In / Sign Up links. Hidden on landing/auth pages.
   - **Routes** — Defines all page routes (see table below).
   - **Items state** — Fetches all items from `GET /items` on mount and stores them in state. Provides a `refreshItems` function passed to child components.
3. **`CreateItemPage` component** — Inline form to create new items via `POST /items`.

| Route | Component | Protected? |
|-------|-----------|------------|
| `/landing` | `Landing` | No |
| `/signin` | `SignIn` | No |
| `/signup` | `SignUp` | No |
| `/` | `List` (if logged in) or redirect to `/landing` | Conditional |
| `/create` | `CreateItemPage` | Yes |
| `/details/:id` | `Details` | Yes |
| `/profile` | `UserProfile` | Yes |

### Pages

| Page | File | What it does |
|------|------|--------------|
| **Landing** | `pages/Landing.jsx` | Hero section with "Get Started" and "Sign In" buttons. Three feature cards (Easy Tracking, Price Management, Secure & Reliable). Shown to unauthenticated users. |
| **SignIn** | `pages/SignIn.jsx` | Username + password form. On success, calls `login()` from `AuthContext` and navigates to `/`. |
| **SignUp** | `pages/SignUp.jsx` | Username + email + password form. On success, auto-logs in with the returned JWT and navigates to `/`. |
| **UserProfile** | `pages/UserProfile.jsx` | Fetches user data via `GET /auth/me` and displays username + email. |

### Components

| Component | File | What it does |
|-----------|------|--------------|
| **ProtectedRoute** | `components/ProtectedRoute.jsx` | Wraps child routes. If auth is loading, shows a spinner. If no user, redirects to `/landing`. Otherwise renders children. |

### Contexts

#### `AuthContext.jsx`

React Context that provides authentication state to the entire app.

| Export | Type | Description |
|--------|------|-------------|
| `AuthProvider` | Component | Wraps children with context. On mount, checks `localStorage` for a token and validates it via `GET /auth/me`. |
| `useAuth()` | Hook | Returns `{ user, login, logout, loading }` |

- **`login(token, userData)`** — Saves token to `localStorage`, sets user state.
- **`logout()`** — Removes token from `localStorage`, clears user state.

### Other Key Files

#### `List.jsx`

Displays all items as a responsive card grid (1-3 columns). Each card shows name, description, price, and "On Sale" badge. Has "Refresh Data" and "+ New Item" buttons.

#### `Details.jsx`

Shows a single item's full details (name, price, description, product ID, sale status). Includes a **delete button** with a confirmation modal.

#### `config.js`

```js
const BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001').replace(/\/+$/, '');
export const API_URL = `${BASE_URL}/items`;
export const AUTH_API_URL = `${BASE_URL}/auth`;
```

All API calls across the app import from this file. In production, set the `VITE_API_URL` env variable.

---

## How Everything Connects

```mermaid
graph TD
    subgraph Frontend ["React Frontend (my-react-app)"]
        IDX[index.jsx] --> AP[AuthProvider]
        AP --> APP[App.jsx / Router]
        APP --> LAND[Landing Page]
        APP --> SI[SignIn Page]
        APP --> SU[SignUp Page]
        APP --> LIST[List Page]
        APP --> DET[Details Page]
        APP --> CRT[Create Item Page]
        APP --> PROF[UserProfile Page]
        APP --> PR[ProtectedRoute]
        PR --> LIST
        PR --> DET
        PR --> CRT
        PR --> PROF
    end

    subgraph Backend ["FastAPI Backend (src/)"]
        MAIN[main.py] --> CORS[CORS Middleware]
        MAIN --> ERR[Error Handler]
        MAIN --> RTR_SYS[system routes]
        MAIN --> RTR_ITEMS[items routes]
        MAIN --> RTR_AUTH[auth routes]
        RTR_ITEMS --> ISVC[ItemService]
        RTR_AUTH --> USVC[UserService]
        ISVC --> DB[Database / mongodb.py]
        USVC --> DB
    end

    subgraph Storage ["MongoDB"]
        DB --> ITEMS_COL[(items collection)]
        DB --> USERS_COL[(users collection)]
    end

    SI -- "POST /auth/signin" --> RTR_AUTH
    SU -- "POST /auth/signup" --> RTR_AUTH
    PROF -- "GET /auth/me" --> RTR_AUTH
    LIST -- "GET /items" --> RTR_ITEMS
    DET -- "GET /items/:id" --> RTR_ITEMS
    DET -- "DELETE /items/:id" --> RTR_ITEMS
    CRT -- "POST /items" --> RTR_ITEMS
```

**Data flow for a typical user session:**

1. User visits the app → `AuthContext` checks `localStorage` for a saved JWT token.
2. If no token → redirect to `/landing` → user clicks "Sign Up" → fills form → `POST /auth/signup` → backend hashes password, stores user in `users` collection, returns JWT.
3. Frontend saves JWT to `localStorage`, sets `user` state → app redirects to `/` → `GET /items` loads the inventory list.
4. User clicks an item → navigates to `/details/:id` → `GET /items/:id` fetches item details.
5. User creates new item via `/create` → `POST /items` → item saved to `items` collection → list refreshes.
6. User deletes item → `DELETE /items/:id` → item removed from `items` collection → redirects to list.
7. Logout → token removed from `localStorage`, user state cleared → redirect to `/landing`.

---

## How to Run

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm**
- **MongoDB** running on `localhost:27017` (or set `MONGODB_URI` in `.env`)

### Step-by-Step

#### 1. Clone and set up environment variables

```bash
# Copy the example env file
cp .env.example .env

# Edit .env if needed (MongoDB URI, secret key, etc.)
```

#### 2. Install backend dependencies

```bash
# From the project root (test ai/)
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

#### 3. Install frontend dependencies

```bash
cd my-react-app
npm install
cd ..
```

#### 4. Run both servers

**Option A — Using the root `package.json` (runs both simultaneously):**

```bash
# From the project root
npm install       # installs "concurrently"
npm start         # starts backend on :8001 and frontend on :5173
```

**Option B — Run them separately in two terminals:**

```bash
# Terminal 1 — Backend
python -m uvicorn src.main:app --host 127.0.0.1 --port 8001

# Terminal 2 — Frontend
cd my-react-app
npm start
```

#### 5. Open in browser

- **Frontend:** [http://localhost:5173](http://localhost:5173)
- **Backend API docs (Swagger):** [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)
- **Health check:** [http://127.0.0.1:8001/health](http://127.0.0.1:8001/health)

---

## Environment Variables

Defined in `.env` at the project root (see `.env.example` for the template):

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | `FastAPI Application` | Application name |
| `APP_VERSION` | `1.0.0` | Version string |
| `DEBUG` | `True` | Enables hot-reload for Uvicorn |
| `HOST` | `0.0.0.0` | Server bind host |
| `PORT` | `8000` | Server bind port (CLI overrides to 8001) |
| `MONGODB_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `MONGODB_DB` | `app_db` | Database name |
| `MONGODB_COLLECTION` | `items` | Items collection name |
| `SECRET_KEY` | `supersecretkey` | JWT signing secret (**change in production!**) |
| `CORS_ORIGINS` | `["*"]` | Allowed CORS origins |
| `VITE_API_URL` | `http://127.0.0.1:8001` | Frontend env var for API base URL |

---

## API Reference

### System

```
GET  /          → { "message": "Welcome to FastAPI Application!", "version": "1.0.0" }
GET  /health    → { "status": "healthy" }
```

### Items

```
POST   /items                → Create item     Body: { name, description, price, quantity }
GET    /items?skip=0&limit=100 → List items
GET    /items/{item_id}      → Get one item
PATCH  /items/{item_id}      → Update item     Body: { name?, description?, price?, quantity? }
DELETE /items/{item_id}      → Delete item      (204 No Content)
```

### Auth

```
POST  /auth/signup   → Register       Body: { username, email, password }
                       Response: { access_token, token_type, user: { id, username, email } }

POST  /auth/signin   → Login          Body: { username, password }
                       Response: { access_token, token_type, user: { id, username, email } }

GET   /auth/me       → Current user   Header: Authorization: Bearer <token>
                       Response: { id, username, email }
```
