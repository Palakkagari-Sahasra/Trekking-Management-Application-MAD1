# Trekking Management Application

## Project Overview

The Trekking Management Application is a web-based application developed using Flask that enables administrators, trek staff, and trekkers to efficiently manage trekking activities.

The system provides role-based access for Admin, Trek Staff, and Users, allowing management of treks, bookings, staff assignments, and user profiles through an easy-to-use interface.

---

## Features

### Admin
- Login securely
- Approve or reject trek staff registrations
- Blacklist users and staff
- Create, edit, and delete treks
- Assign staff to treks
- Manage trek status

### Trek Staff
- Login securely
- View assigned treks
- Manage trek status (Approved → Open → Closed → Completed)
- View trek participants
- Update profile

### User (Trekker)
- Register and login
- View available treks
- Search and filter treks by location and difficulty
- Book treks
- Cancel bookings (when allowed)
- View booking history
- Update profile

---

## Technologies Used

- Flask
- SQLAlchemy
- SQLite
- Jinja2
- HTML5
- Bootstrap 5
- CSS

---

## Project Structure

```
Trekking-Management-Application-MAD1/
│
├── app.py
├── models/
├── routes/
├── templates/
├── static/
├── instance/
├── requirements.txt
└── README.md
```

---

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
```

### 2. Navigate to the project folder

```bash
cd Trekking-Management-Application-MAD1
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows

```bash
.venv\Scripts\activate
```

Linux / macOS

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

---

## Default Roles

The application supports three roles:

- Admin
- Trek Staff
- User (Trekker)

---

## Database

SQLite is used as the backend database.

Main tables include:

- Users
- Treks
- Bookings
- Trek Staff Assignments

---

## Security Features

- Password hashing
- Session-based authentication
- Role-based authorization
- Duplicate booking prevention
- Trek slot validation

---

## Author

**Name:** Palakkagari Sahasra

**Roll Number:** 24F2005076

**Course:** Modern Application Development I
