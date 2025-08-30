# Ruth Miskin Portal

A Django web application for managing user accounts and school information with CSV data import capabilities.

## Overview

This project is a Django 5.2.5 web application built with Python 3.12+ that provides a portal for Ruth Miskin users. It allows users to register with their personal information and associate with schools, and includes functionality to import school data from CSV files.

## Features

- **User Registration**: Custom registration form with fields for name, surname, email, school selection, and date of birth
- **School Management**: Dropdown list populated with open schools from imported data
- **AJAX-Powered School Search**: Dynamic school search with debouncing (250ms delay), pagination (10 items per page), and case-insensitive filtering for enhanced user experience
- **Authentication**: Standard Django authentication with custom user model
- **Data Import**: Bulk import school data from CSV files using pandas
- **Welcome Page**: Login-required welcome page after successful registration and login

## Requirements

- Python 3.12+
- uv (Python package manager)
- Django 5.2.5+
- pandas 2.3.2+
- jQuery 3.6.0+ (for AJAX functionality)
- Select2 4.1.0+ (for enhanced dropdown with AJAX search)

## Installation

1. **Install uv**
   - [install guide](https://docs.astral.sh/uv/getting-started/installation/#__tabbed_1_1)

2. **Install dependencies using uv**:
   ```bash
   uv sync
   ```

3. **Set up the database**:
   ```bash
   uv run manage.py makemigrations
   uv run manage.py migrate
   ```

## Usage

### Importing School Data

Import school data from an CSV file:
```bash
uv run manage.py import_schools <path_to_csv_file>
```

Example:
```bash
uv run manage.py import_schools schools.csv
```

The import command expects columns such as:
- URN (Unique Reference Number) *
- EstablishmentName *
- EstablishmentStatus *
- OpenDate
- CloseDate
- Town
- Postcode
- SchoolWebsite
- TelephoneNum

### Running the Development Server

Start the Django development server:
```bash
uv run manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`.

### User Registration

1. Navigate to the registration page (typically `/accounts/register/`)
2. Fill in the required fields:
   - Name (required)
   - Surname (required)
   - Email (required)
   - School (required, dropdown from imported schools)
   - Date of Birth (optional)
3. Submit the form to create an account

### User Login

After registration, users can log in and access the welcome page.

## Architecture & Key Components

### Core Apps

- **`accounts/`**: User registration and authentication
  - Custom `Account` model extending Django's `AbstractUser`
  - Registration form with school association
  - AJAX-powered school search with debouncing (250ms delay), pagination (10 items per page), and case-insensitive filtering
  - Fields: name, surname, email, school (FK), date_of_birth
  - Templates: `login.html`, `register.html`
  - Views: `RegistrationView`, `school_search` (AJAX endpoint)

- **`schools/`**: School data management
  - `School` model with UK school data fields (URN, establishment_name, etc.)
  - CSV import via pandas (`import_schools` management command)

- **`home/`**: Landing pages and welcome flow
  - Login-required welcome page
  - Basic authentication flow
  - Templates: `index.html`, `welcome_page.html`

### Data Flow

1. **Registration**: Users register with school association via AJAX-enhanced form
2. **School Data**: Bulk imported from CSV files using pandas
3. **AJAX Search**: Dynamic school search with debouncing, pagination, and filtering for efficient school selection
4. **Authentication**: Standard Django auth with custom user model

## Project Structure

```
ruth_miskin_portal/
├── accounts/              # User management app
│   ├── models.py         # Custom Account model
│   ├── forms.py          # Registration form
│   ├── views.py          # Registration and login views
│   ├── urls.py           # URL patterns
│   ├── admin.py          # Django admin configuration
│   ├── apps.py           # App configuration
│   ├── tests.py          # Unit tests
│   ├── migrations/       # Database migrations
│   └── templates/accounts/
│       ├── login.html
│       └── register.html
├── schools/               # School data management app
│   ├── models.py         # School model
│   ├── views.py          # School-related views
│   ├── urls.py           # URL patterns
│   ├── admin.py          # Django admin configuration
│   ├── apps.py           # App configuration
│   ├── tests.py          # Unit tests
│   ├── migrations/       # Database migrations
│   └── management/commands/
│       └── import_schools.py  # Data import command
├── home/                  # Landing pages app
│   ├── models.py         # Home models
│   ├── views.py          # Welcome page view
│   ├── urls.py           # URL patterns
│   ├── admin.py          # Django admin configuration
│   ├── apps.py           # App configuration
│   ├── tests.py          # Unit tests
│   ├── migrations/       # Database migrations
│   └── templates/home/
│       ├── index.html
│       └── welcome_page.html
├── ruth_miskin_portal/    # Main Django project
│   ├── settings.py       # Django settings
│   ├── urls.py           # Root URL configuration
│   ├── asgi.py           # ASGI configuration
│   ├── wsgi.py           # WSGI configuration
│   └── __init__.py
├── db.sqlite3            # SQLite database
├── manage.py             # Django management script
├── pyproject.toml        # Project dependencies (uv)
├── uv.lock               # Dependency lock file
├── schools.csv           # Sample school data
└── README.md             # This file
```

## Development Workflow

### Environment Setup
```bash
# Install dependencies (uses uv for modern Python packaging)
uv sync

# Run development server
uv run manage.py runserver

# Run Django management commands
uv run manage.py <command>
```

### Key Commands
- **Data Import**: `uv run manage.py import_schools <csv_file_path>`
  - Imports school data from CSV with columns: URN, EstablishmentName, EstablishmentStatus, etc.
  - Uses pandas for CSV parsing and batch database writes
- **Database**: `uv run manage.py makemigrations && uv run manage.py migrate`
- **Admin**: Access Django admin at `/admin/` (requires superuser creation)

## Code Patterns & Conventions

### Model Relationships
- `Account.school` → `School` (ForeignKey with CASCADE delete)
- School URN as unique identifier
- Pandas null value handling: `field if not pd.isna(value) else None`

### URL Structure
- `/` → home app (welcome page)
- `/accounts/register/` → user registration
- `/accounts/login/` → user login
- `/accounts/school-search/` → AJAX school search endpoint
- `/schools/` → school-related endpoints
- `/admin/` → Django admin interface

### Template Patterns
- App-specific templates in `templates/<app_name>/`
- Simple form rendering: `{{ form.as_p }}`
- AJAX integration with Select2 for enhanced school selection UX
- Basic authentication context: `{{ account.name }}`

### AJAX Patterns
- Debouncing with 250ms delay to reduce server load during school search
- Pagination with 10 items per page for efficient data loading
- Case-insensitive filtering using Django's `icontains` for user-friendly matching
- JSON responses for efficient data transfer
- Client-side caching enabled for repeated queries

## Testing

Run the test suite:
```bash
uv run manage.py test
```

## Quality Assurance

- Use `uv run manage.py check` for Django system checks
- Run tests with `uv run manage.py test`
- Validate data imports with sample CSV files
- Check admin interface for data integrity

## Common Development Tasks

### Adding New User Fields
1. Add field to `Account` model in `accounts/models.py`
2. Update `RegistrationForm` in `accounts/forms.py`
3. Run migrations: `uv run manage.py makemigrations && uv run manage.py migrate`
4. Update templates if needed

### Importing New Data Types
1. Create management command in `schools/management/commands/`
2. Use pandas for data parsing (supports CSV)
3. Implement batch database operations with `get_or_create()`
4. Handle pandas null values appropriately

### Adding New Pages
1. Create view in appropriate app's `views.py`
2. Add URL pattern in app's `urls.py`
3. Create template in `templates/<app_name>/`
4. Update navigation if needed

### Implementing AJAX Endpoints
1. Create view function in appropriate app's `views.py`
2. Add URL pattern in app's `urls.py`
3. Implement JSON response handling with pagination and filtering
4. Update frontend JavaScript for AJAX calls with debouncing
5. Add client-side caching and error handling as needed

## Dependencies & Integration Points

### Key Libraries
- **Django 5.2.5**: Web framework with custom user model
- **pandas 2.3.2+**: CSV data import and processing
- **jQuery 3.6.0+**: JavaScript library for DOM manipulation and AJAX
- **Select2 4.1.0+**: Enhanced select box with AJAX search capabilities
- **uv**: Python package management (replaces pip/pipenv)

### External Data Sources
- UK school data from CSV files
- Expected columns: URN, EstablishmentName, EstablishmentStatus, OpenDate, CloseDate, Town, Postcode, SchoolWebsite, TelephoneNum

### Third-Party Integrations
- **Select2**: Provides AJAX-powered search and pagination for school selection during registration
- **jQuery**: Required dependency for Select2 functionality and AJAX requests

## Design Choices

- **Custom User Model**: Extends Django's `AbstractUser` to include additional fields like school association and date of birth
- **Foreign Key Relationships**: Account model links to School model with CASCADE delete
- **Pandas Integration**: Used for efficient CSV data import with proper null value handling
- **Management Commands**: Custom Django management command for bulk data import
- **App Structure**: Modular design with separate apps for accounts, schools, and home pages
- **Template Organization**: App-specific templates for better maintainability
- **AJAX Implementation**: Select2 library chosen for its robust search, pagination, and debouncing features
- **Debouncing Strategy**: 250ms delay balances responsiveness with server load reduction
- **Pagination Design**: 10 items per page provides good UX without overwhelming the interface
- **Filtering Approach**: Case-insensitive search using Django's `icontains` for user-friendly matching

## Database Schema

The application uses the following main models:

- **Account**: Custom user model with fields for name, surname, email, school (FK), date_of_birth
- **School**: Stores school information with URN as unique identifier, including establishment details, location, and contact information

For more details on the database structure, refer to the models in `accounts/models.py` and `schools/models.py`.
