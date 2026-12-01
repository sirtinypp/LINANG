# UP LINANG Portal & Program Monitoring System

A Django web platform designed for the **UP LINANG** program (*Mga Serye ng Pagsasanay para sa Pagpapaunlad ng Paglilingkod sa Pamantasan at Bayan*) under the **Office of the Vice President for Administration (OVPA), University of the Philippines System**.

---

## 🌟 Key Features

### 1. Modern UP-Branded Public Portal
- Replaces and elevates the Google Sites beta portal (`https://sites.google.com/up.edu.ph/linangportal/home`).
- Features official UP Maroons (`#7B1113`), Forest Green (`#014421`), and Gold (`#F1B82D`) theme.
- Interactive sections for **About LINANG**, **Training Programs (1.0, 1.1 Cascading, 2.0 Trainers)**, **Announcements**, and **Downloadable Resources**.

### 2. Multi-Tier Admin Control Center & Dashboard
- Directly models the live Excel data from `Copy of LINANG - Monitoring.xlsx`:
  - **Overall Efficiency (4.92 / 5.0)** and **Satisfaction (4.92 / 5.0)** metrics.
  - **Trained UP Personnel Tracking**: Real-time progress against the 14,500 target employees.
  - **31+ Program Runs**: Automated tracking across UP Diliman, UP Los Baños, UP Manila, UP Visayas, UP Mindanao, UP Baguio, UP Cebu, UP Open University, UP PGH, and UP System Administration.
- **Role-Based Access Control (RBAC)**:
  - **Superusers**: System-wide oversight, cross-campus analytics, CU dropdown filtering, and full control.
  - **CU Admins**: Strict campus data isolation. A UP Diliman admin sees only UPD data; a UP Mindanao admin sees only UPMIN data.
  - **Admin Staff**: Filtered editing access for recording attendance, participants, and batch logs.

### 3. Dedicated Content Management System (CMS)
- Completely isolated from operational CU monitoring data.
- Reserved exclusively for **Superusers**.
- Live control over:
  - Site identity, headlines, and lead office copy.
  - News & official announcements.
  - Syllabus modules, presentations, and evaluation templates.

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.14 + Django 6.1)

### 2. Run the Development Server
```powershell
python manage.py runserver
```
Then visit:
- **Public Portal**: `http://127.0.0.1:8000/`
- **Admin Control Center**: `http://127.0.0.1:8000/control-center/dashboard/`
- **Dedicated CMS**: `http://127.0.0.1:8000/cms/`
- **Django Core Admin**: `http://127.0.0.1:8000/admin/`

---

## 🔐 Pre-Configured Test Accounts

| Role | Username | Password | Access Scope |
| :--- | :--- | :--- | :--- |
| **Superuser / System Admin** | `admin` | `admin1234` | Full access to all CUs, Monitoring Dashboard & Dedicated CMS |
| **CU Admin (UP Diliman)** | `upd_admin` | `cuadmin123` | Scoped strictly to UP Diliman data; CMS restricted |
| **CU Admin (UP Mindanao)**| `upmin_admin` | `cuadmin123` | Scoped strictly to UP Mindanao data; CMS restricted |
| **Admin Staff (Diliman)** | `upd_staff` | `staff123` | Can record and manage Diliman participant logs |
