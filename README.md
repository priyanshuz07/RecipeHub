# RecipeHub — Standalone Food Magazine Recipe Sharing Platform

RecipeHub is a beginner-friendly, standalone recipe-sharing web application built with **Python**, **Django**, **SQLite**, **HTML**, **CSS**, **JavaScript**, and **Pillow**. Designed in an editorial food-magazine style with cream backgrounds, olive green accents, and responsive grid layouts, RecipeHub lets home cooks publish recipes, upload dish photographs, search by name or category, and bookmark favourites.

---

## Features

- **User Accounts:** Register, log in, and log out securely using Django's built-in authentication.
- **Publish & Manage Recipes:** Add, edit, and delete personal recipes with recipe name, category, cooking time, ingredients, preparation steps, and a photograph.
- **Image Upload Validation:** Validates image extensions (`.jpg`, `.jpeg`, `.png`, `.webp`), maximum file size (5 MB), and image integrity via Pillow.
- **Categories:** Browse and filter across `Breakfast`, `Lunch`, `Dinner`, `Snacks`, and `Desserts`.
- **Search & Discovery:** Search recipes by name or category directly from the homepage.
- **Recipe Details:** Magazine-style detail view featuring large dish photography, interactive ingredient checklists, and numbered preparation steps.
- **Favourites & Personal Cookbook:** Save favourite recipes to a dedicated list and manage personal uploads in **My Recipes**.
- **Strict Ownership Enforcement:** Users can only edit or delete recipes they authored (unauthorized attempts return HTTP `403 Forbidden`).
- **10 Sample Recipes Included:** Ready-to-browse seeded recipes across all five categories.

---

## Strict Project Isolation

- **Folder:** Standalone `RecipeHub` directory with its own virtual environment (`venv`) and local SQLite database (`db.sqlite3`).
- **Django Project & App:** `recipe_config` project and `recipes` app.
- **Cookies:** Uses `SESSION_COOKIE_NAME = "recipehub_session"` and `CSRF_COOKIE_NAME = "recipehub_csrf"` with cookie domains intentionally unset.
- **Port:** Configured to run on port `8015`.

---

## Windows Setup Instructions

1. **Open PowerShell** and navigate to the `RecipeHub` folder:
   ```powershell
   cd C:\Users\Priyanshu\.gemini\antigravity\scratch\RecipeHub
   ```

2. **Create and activate a virtual environment** (if setting up from scratch):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   *(If PowerShell blocks script execution, run `.\venv\Scripts\python.exe` directly or run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.)*

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Apply database migrations:**
   ```powershell
   python manage.py migrate
   ```

5. **Seed the 10 sample recipes:**
   ```powershell
   python manage.py seed_recipes
   ```
   This creates 10 recipes and two demo chef accounts:
   - `chef_clara` / `recipehub123`
   - `chef_marco` / `recipehub123`

6. **Run the development server on port 8015:**
   ```powershell
   python manage.py runserver 8015
   ```

7. **Open in your browser:**
   Visit `http://127.0.0.1:8015/` or `http://localhost:8015/`.

---

## Running Automated Tests

Run the full Django test suite (covering registration/login/logout, recipe creation, image validation, search/category filtering, favourites, cookie isolation, and ownership permissions):

```powershell
.\venv\Scripts\python.exe manage.py test -v 2
```

---

## Project Structure

```text
RecipeHub/
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3
├── recipe_config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── recipes/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── management/commands/seed_recipes.py
│   └── migrations/
├── static/
│   ├── css/style.css
│   └── js/main.js
├── media/
│   └── recipes/
└── templates/
    ├── base.html
    └── recipes/
```
