# Billing System

A Django-based billing system application for product management, invoice generation, and customer purchase tracking.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

Verify Python installation:
```bash
python --version
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Database

```bash
# Run migrations
python manage.py migrate

# Seed initial data (products and denominations)
python manage.py seed_data

# Create admin user
python manage.py createsuperuser
```

### 3. Start Development Server

```bash
python manage.py runserver 2060
```

### 4. Access Application

- **Main Application**: http://127.0.0.1:2060/
- **Admin Interface**: http://127.0.0.1:2060/admin/

## Features

- **Bill Generation**: Create bills with multiple products, automatic tax calculations, and balance denomination breakdown
- **Invoice Management**: View and search customer purchase history
- **Product Management**: Manage products, stock, pricing, and tax rates via admin interface
- **Purchase Tracking**: Complete purchase history with detailed invoice views
- **Email Integration**: Automated invoice emails (console output in development)

## Project Structure

```
Billing_Project/
├── billing/                    # Django Application
│   ├── models.py              # Database models
│   ├── views.py               # HTTP request handlers
│   ├── admin.py               # Admin interface configuration
│   ├── urls.py                # URL routing
│   ├── utils.py               # Utility functions
│   ├── management/commands/    # Custom management commands
│   ├── migrations/            # Database migrations
│   └── templates/             # HTML templates
├── billing_system/            # Project configuration
│   ├── settings.py           # Project settings
│   └── urls.py               # Root URL configuration
├── manage.py                  # Django management script
└── requirements.txt           # Python dependencies
```

## Key Commands

### Server Management
```bash
python manage.py runserver 2060    # Start server on port 2060
python manage.py runserver          # Start on default port 8000
```

### Database Operations
```bash
python manage.py makemigrations    # Create migrations after model changes
python manage.py migrate           # Apply migrations
python manage.py showmigrations    # Check migration status
```

### Data Management
```bash
python manage.py seed_data         # Seed initial products and denominations
python manage.py createsuperuser   # Create admin user
python manage.py shell             # Django interactive shell
```

### Utilities
```bash
python manage.py check             # Check for common issues
python manage.py collectstatic     # Collect static files (production)
```

## Application URLs

| URL | Description |
|-----|-------------|
| `/` | Home (redirects to create-bill) |
| `/create-bill/` | Bill creation form |
| `/generate-bill/` | Process bill generation (POST) |
| `/invoice/<id>/` | View invoice details |
| `/previous-purchases/` | Search purchases by email |
| `/purchase/<id>/` | View purchase details |
| `/api/product/<product_id>/` | Get product info (JSON) |
| `/admin/` | Django admin interface |

## Troubleshooting

### Port Already in Use
If port 2060 is unavailable, use a different port:
```bash
python manage.py runserver 3000
```

### No Products in Dropdown
Ensure initial data is seeded:
```bash
python manage.py seed_data
```

### Migration Errors
For a fresh start (development only):
```bash
# Delete database
del db.sqlite3  # Windows
rm db.sqlite3   # Linux/Mac

# Recreate
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
```

### Module Not Found
Verify dependencies are installed:
```bash
pip install -r requirements.txt
```

If using a virtual environment, ensure it's activated:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

## Testing

### Quick Test Flow

1. Start server: `python manage.py runserver 2060`
2. Navigate to: http://127.0.0.1:2060/create-bill/
3. Create a test bill:
   - Enter customer email
   - Select a product and quantity
   - Enter paid amount (must be ≥ grand total)
   - Click "Generate Bill"
4. Verify invoice displays correctly
5. Check terminal for email output
6. Test purchase history search at `/previous-purchases/`

### Validation Tests

- **Insufficient Stock**: Verify error when quantity exceeds available stock
- **Insufficient Payment**: Verify error when paid amount is less than grand total
- **Empty Product List**: Verify error when attempting to generate bill without products
- **Invalid Email**: Verify form validation for email format

## Architecture

Built with **Django 5.2.7** following the Model-View-Template (MVT) pattern.

- **Models**: Database structure and business logic (`billing/models.py`)
- **Views**: HTTP request handling (`billing/views.py`)
- **Templates**: User interface (`billing/templates/`)
- **Admin**: Built-in management interface (`billing/admin.py`)

## Production Deployment

Before deploying to production:

- Disable debug mode in `settings.py`
- Configure secure secret key
- Set up proper email backend (SMTP)
- Collect static files: `python manage.py collectstatic`
- Use a production-grade database (PostgreSQL recommended)
- Configure proper security settings
- Set up reverse proxy (nginx, Apache)
- Use WSGI server (gunicorn, uWSGI)

For detailed deployment instructions, refer to [Django deployment documentation](https://docs.djangoproject.com/en/stable/howto/deployment/).

## License

This project is for internal use.
