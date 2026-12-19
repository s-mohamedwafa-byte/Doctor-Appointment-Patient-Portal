# MediPortal – Doctor Appointment & Patient Portal

## 1. Project Overview

MediPortal is a web-based medical appointment and patient management system developed using Python Flask and SQLite.

The system connects patients, doctors, and administrators through a centralized platform. Patients can browse doctors and book appointments, doctors can manage their availability and prescriptions, and administrators can manage system accounts.

## 2. Technologies Used

- Python 3.12
- Flask
- SQLite
- HTML5
- CSS3
- Docker
- Docker Compose
- Pytest
- GitHub Actions

## 3. Main Features

### Patient
- Register and log in.
- Browse and search doctors.
- View doctor details.
- Book appointments.
- View and manage appointments.
- View medical history.
- View prescriptions.
- Update profile information.

### Doctor
- Log in to the doctor dashboard.
- Manage availability slots.
- View patient appointments.
- Update appointment statuses.
- Create prescriptions.

### Administrator
- Access the admin dashboard.
- View registered users.
- Search user accounts.
- Edit user accounts.
- Activate and deactivate accounts.
- View system user information.

## 4. Project Structure

```text
Doctor-Appointment-Patient-Portal/
│
├── src/
│   ├── controllers/
│   ├── models/
│   ├── database/
│   ├── views/
│   │   ├── templates/
│   │   └── static/
│   │       └── css/
│   └── app.py
│
├── tests/
│   ├── conftest.py
│   ├── test_registration.py
│   ├── test_login.py
│   ├── test_logout.py
│   └── test_patient_profile.py
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── .dockerignore
├── .gitignore
└── README.md
```

## 5. Installation and Setup

### Requirements

- Python 3.12
- Docker Desktop
- Git

### Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Doctor-Appointment-Patient-Portal
```

### Configure Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
SESSION_COOKIE_SECURE=false
```

Do not upload `.env` to GitHub.

### Run Using Docker

Build and start the application:

```bash
docker compose up -d --build
```

Open the application:

```text
http://localhost:5000
```

### Stop the Application

```bash
docker compose down
```

## 6. Database

MediPortal uses SQLite for storing application data.

The database includes tables for:

- Users
- Patient Profiles
- Doctor Profiles
- Availability Slots
- Appointments
- Medical History
- Prescriptions
- Medication Items

Docker uses a named volume to preserve database information between container restarts.

## 7. Running Automated Tests

Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

Run the tests:

```bash
python -m pytest -v
```

## 8. Continuous Integration

GitHub Actions is configured to automatically:

1. Check out the repository.
2. Set up Python 3.12.
3. Install project dependencies.
4. Run automated tests.
5. Build the Docker image.

The workflow runs on pushes and pull requests.

## 9. User Roles

| Role | Main Responsibilities |
|---|---|
| Patient | Book appointments and manage personal medical information |
| Doctor | Manage availability, appointments, and prescriptions |
| Admin | Manage user accounts and monitor system information |

## 10. Security

The application includes:

- Password hashing.
- Session-based authentication.
- Role-based access control.
- Account activation and deactivation.
- Protected administrative routes.
- Environment-based secret configuration.

## 11. Running the Application

After starting Docker, visit:

```text
http://localhost:5000
```

Register a patient or doctor account, or log in using an existing administrator account.

---

**Project:** MediPortal – Doctor Appointment & Patient Portal  
**Framework:** Flask  
**Database:** SQLite  
**Containerization:** Docker