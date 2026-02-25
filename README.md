# Psychotherapy Clinic Manager

A private clinic management system built with Flask.

## Features

- **Patient Management**: Add and view patient details.
- **Session Tracking**: Log therapy sessions with date, duration, notes, and fee.
- **Debt Calculation**: Automatically tracks patient debt based on sessions and payments.
- **Payment Records**: Log payments and download PDF receipts.

## Installation

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Database Setup

Initialize the database before running the application:

```bash
python3 init_db.py
```

This will create a `clinic.db` file in the `instance/` directory.

## Running the Application

Start the Flask development server:

```bash
export FLASK_APP=clinic_app/app.py
flask run
```

Access the application at `http://127.0.0.1:5000/`.

## Testing

Run the tests:

```bash
python3 -m unittest discover tests
```
