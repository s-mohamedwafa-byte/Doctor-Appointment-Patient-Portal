# Doctor Appointment & Patient Portal

## 1. Project Overview

The **Doctor Appointment & Patient Portal** is a web-based application designed to simplify the process of managing doctor appointments and patient information.

The system allows patients to browse doctors, book appointments, manage their profiles, and access their medical records and prescriptions. Doctors can manage their availability, view appointments, and create prescriptions. Administrators can manage user accounts and monitor system information.

The project follows the **Model-View-Controller (MVC)** architecture using Python Flask.

## 2. Main Features

### Visitor
- Access the home page.
- Browse available doctors.
- Register for a new account.
- Log in to an existing account.

### Patient
- Register and log in.
- Manage personal profile.
- Browse and search for doctors.
- View doctor details and availability.
- Book appointments.
- View, cancel, and reschedule appointments.
- View medical history.
- View prescriptions.

### Doctor
- Log in to the doctor account.
- Manage availability.
- View scheduled appointments.
- Manage appointment statuses.
- Access patient medical history.
- Create prescriptions for patients.

### Administrator
- Manage patient and doctor accounts.
- Edit user information.
- Activate and deactivate accounts.
- View system user information.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML5 | Web page structure |
| CSS3 | Website styling |
| Jinja2 | Dynamic HTML templates |
| Git & GitHub | Version control and teamwork |
| Visual Studio Code | Development environment |

## 4. Project Structure

```text
Doctor-Appointment-Patient-Portal/
│
├── src/
│   ├── app.py
│   │
│   ├── controllers/
│   │   ├── auth_controller.py
│   │   ├── doctor_controller.py
│   │   ├── appointment_controller.py
│   │   ├── medical_history_controller.py
│   │   ├── prescription_controller.py
│   │   ├── patient_prescription_controller.py
│   │   └── admin_controller.py
│   │
│   ├── database/
│   │   ├── db.py
│   │   ├── init_db.py
│   │   └── schema.sql
│   │
│   ├── models/
│   │
│   └── views/
│       ├── templates/
│       └── static/
│           └── css/
│
└── README.md
```

## 5. Installation and Setup

### Prerequisites
- Python installed.
- Visual Studio Code.
- Git.

### Step 1: Clone the Repository

```bash
git clone https://github.com/s-mohamedwafa-byte/Doctor-Appointment-Patient-Portal.git
```

### Step 2: Open the Project

```bash
cd Doctor-Appointment-Patient-Portal
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install Flask
```

If a `requirements.txt` file is provided, use:

```bash
pip install -r requirements.txt
```

## 6. Running the Application

From the main project directory, execute:

```bash
python -m src.app
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

The application should now be running locally.

## 7. Database

The application uses SQLite to store application information, including:

- User accounts.
- Patient profiles.
- Doctor profiles.
- Doctor availability.
- Appointments.
- Medical history.
- Prescriptions.

The database schema is maintained in:

```text
src/database/schema.sql
```

## 8. Architecture

The application follows the MVC architecture:

- **Models:** Handle database operations and application data.
- **Views:** Display the user interface using HTML and CSS templates.
- **Controllers:** Handle incoming requests, validate information, apply application logic, and communicate with models.

This architecture helps organize the application and makes it easier to maintain and extend.

## 9. Security and Access Control

The system uses role-based access control to distinguish between patients, doctors, and administrators.

Users should only be able to access the features and information permitted for their account roles.

## 10. Version Control

The project is managed using Git and GitHub.

Team members work on separate feature branches and submit Pull Requests for review and merging into the main branch.

## 11. Project Objective

The main objective is to provide a centralized platform that improves communication between patients and doctors, simplifies appointment scheduling, and makes patient medical information easier to manage.

---

**Project:** Doctor Appointment & Patient Portal  
**Framework:** Python Flask  
**Architecture:** Model-View-Controller (MVC)