# 🚍 BusEase — Smart Bus Reservation System

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.1.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![SQLite](https://img.shields.io/badge/SQLite3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

A full-stack, responsive Bus Reservation System built using **Python (Django)**, **HTML5/CSS3/JavaScript**, and **Bootstrap 5**. Designed to streamline the intercity bus ticketing process with real-time seat availability, digital e-tickets, an interactive 2D seat map, a custom administrative dashboard with visual analytics, and an integrated **24/7 rule-based AI chatbot ("BusBot")**.

---

## 👨‍💻 Project Details
- **Author:** Pratham Singh Jaswal (Roll No: `2310993906`)
- **Department:** BE-CSE (Artificial Intelligence)
- **Institution:** Chitkara University Institute of Engineering & Technology (CUIET), Chitkara University, Punjab
- **Project Guide:** Dr. Swati Malik

---

## 🌟 Key Features

- **🔍 Smart Bus Search Engine:** Search across 44+ stations with autocomplete datalists, city swap button, and bus type filters (*AC, Non-AC, Sleeper, Semi-Sleeper, Luxury*).
- **💺 Interactive 2D Seat Map:** Real-time 2+Aisle+2 visual grid allowing passengers to pick their exact seat with color-coded states (Available / Selected / Booked).
- **🎫 Instant E-Ticket Generation:** Automatically produces formatted digital tickets with reference ID (`BRS-YYYY-XXXXXX`) and a print-optimized layout.
- **🤖 24/7 AI Chatbot (BusBot):** Floating widget assisting users with bookings, routes, bus types, amenities, cancellation, and live reservation checks.
- **❌ 1-Click Cancellation:** Instant cancellation from "My Bookings" with automatic seat count replenishment back into the schedule.
- **⭐ Rating & Reviews:** 1–5 star rating system for passengers to review completed journeys.
- **📊 Admin Analytics Dashboard:** Custom staff portal at `/busease-admin/` with Chart.js monthly trends and full CRUD control over buses, routes, and timetables.
- **🔒 Secure Authentication:** Session-based authentication with case-insensitive username or email login.

---

## 🚀 Quick Start Guide

### 1. Clone the Repository
```bash
git clone https://github.com/Pratham-Singh2005/BusEase.git
cd BusEase
```

### 2. Install Dependencies
```bash
pip install django pillow
```

### 3. Run Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Seed Sample Routes & Schedules (Includes 44+ Cities)
```bash
python manage.py seed_data
```

### 5. Start the Development Server
```bash
python manage.py runserver
```
Visit **http://127.0.0.1:8000/** in your browser.

---

## 🔑 Default Accounts

| Role | Username | Password |
|---|---|---|
| **Superuser / Admin** | `pratham` | `pratham123` |
| **Alternative Admin** | `admin` | `admin123` |
| **Demo Passenger** | `demo` | `demo123` |

- **User Portal:** `http://127.0.0.1:8000/`
- **Admin Dashboard:** `http://127.0.0.1:8000/busease-admin/`
- **Django Standard Admin:** `http://127.0.0.1:8000/admin/`

---

## 🧪 Automated Testing
Run Django's test suite to verify all modules:
```bash
python manage.py test
```
All 8 test suites cover authentication, search filtering, chatbot API, seat allocation, cancellation, and role authorization.

---

## 📜 License
Developed for academic coursework at **Chitkara University (CUIET)**.
