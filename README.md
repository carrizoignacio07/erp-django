# ERP System — Django

An ERP system under development, built with Django. The current implementation includes user authentication and a dashboard with role-based access to modules.

> **Development status:** The application is incomplete and its functionality may change.

## Technologies

- Python 3.14
- Django 6.1
- SQLite (development database)
- Tailwind CSS (via CDN in templates)

## Project structure

```text
erp-django/
├── erp_django/       # Project configuration (settings, URLs, WSGI/ASGI)
├── users/            # Users, roles, login, and logout
├── core/             # Dashboard and main views
├── manage.py
└── db.sqlite3
```

## Planned modules

The dashboard includes the following planned modules, with access controlled by user roles:

- Customers
- Suppliers
- Materials
- Purchasing
- Sales
- Inventory
- Accounting
- Reports

Each module has three permission levels: `0` no access, `1` read-only, and `2` create and update.

## Getting started

1. Clone the repository and navigate to the project directory.
2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   # source venv/bin/activate # Linux / macOS
   ```

3. Install Django:

   ```bash
   pip install django
   ```

4. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

5. Create an administrator account:

   ```bash
   python manage.py createsuperuser
   ```

6. Start the development server:

   ```bash
   python manage.py runserver
   ```

The application will be available at http://127.0.0.1:8000/.

## Main routes

| Route | Description |
|---|---|
| `/login/` | Sign in |
| `/logout/` | Sign out |
| `/dashboard/` | Main dashboard (login required) |
| `/admin/` | Django administration |

## Current status

- [x] Custom user model
- [x] Roles and module permissions
- [x] Login and logout
- [x] Dashboard modules displayed according to permissions
- [ ] Functional business modules (customers, purchasing, sales, etc.)
- [ ] User registration
- [ ] Permission validation in each module's views