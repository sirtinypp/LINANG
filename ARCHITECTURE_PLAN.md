# LINANG Portal & Program Monitoring Architecture Plan

## 1. Executive Overview
The **UP LINANG Portal** (Mga Serye ng Pagsasanay para sa Pagpapaunlad ng Paglilingkod sa Pamantasan at Bayan) is a full-featured web platform and management control center built with **Python & Django**.

It serves three distinct core functions:
1. **Public Portal & Information Center**: Modern UP-branded landing site matching and improving upon the Google Sites beta portal (About LINANG, Training Series 1.0, 1.1 Cascading, 2.0 Certified Trainers, Resource Persons, News & Announcements, Photo Gallery, FAQs).
2. **Dedicated CMS (Content Management System)**: A dedicated portal allowing **Superusers** to manage public-facing content (announcements, articles, gallery items, resources, pages, downloadables) without touching operational data.
3. **Admin Control Center & Multi-Tier Monitoring Dashboard**:
   - Role-Based Access Control (RBAC):
     - **Superuser / System Admin**: Unrestricted view across all Constituent Universities (CUs), financial allocations, system settings, user management, and global metrics.
     - **CU Admin (Constituent University Admin)**: Filtered/scoped view strictly restricted to their designated CU (e.g., UP Diliman, UP Los Baños, UP Manila, UP Visayas, UP Mindanao, UP Baguio, UP Cebu, UP Open University, UP PGH, UPSA). Can only view/edit/import their CU's participants, attendance, runs, and local evaluations.
     - **Admin Staff**: Filtered view allowing them to input and edit their designated tasks, attendance logs, and participant verification records.
   - **Executive Monitoring Dashboard**: Real-time KPI cards, Charts, and Data tables based on `Copy of LINANG - Monitoring.xlsx`:
     - Efficiency (4.92 / 5.0) & Satisfaction (4.92 / 5.0) ratings.
     - Program Runs & Cascade Progress tracking (LINANG 1.0, 1.1 Cascading, 2.0).
     - Trained UP Personnel metrics vs target (1,350+ out of 14,500 target employees).
     - Financial / Budget Utilization tracking per CU and phase.
     - Excel import/export capability for batch updating from existing spreadsheets.

---

## 2. Technology Stack
- **Backend**: Python 3.14 + Django 6.1
- **Database**: SQLite (default zero-config development) with scalable architecture for PostgreSQL/MySQL
- **Frontend / UI**: UP Maroons & Forest Green palette (`#7B1113`, `#014421`, `#F8F9FA`, `#D9A74A` gold accent) using Tailwind CSS / Bootstrap 5 + Alpine.js / Chart.js for data visualizations and responsive dashboards.
- **Data Integration**: `openpyxl` & `pandas` engine for importing and exporting monitoring workbook data.

---

## 3. Data Models & Entity Relationship
1. **User & Profile (`CustomUser`)**:
   - Roles: `SUPERUSER`, `CU_ADMIN`, `ADMIN_STAFF`, `VIEWER`
   - Assigned CU: ForeignKey to `ConstituentUniversity` (null for Superusers who oversee all CUs)
2. **ConstituentUniversity (CU)**:
   - Code: `UPD`, `UPLB`, `UPM`, `UPV`, `UPMIN`, `UPB`, `UPC`, `UPOU`, `UPPGH`, `UPSA`, `UPNEC`
   - Name, Region, Focal Person, Contact Details
3. **Program & Training Runs (`ProgramRun`)**:
   - Program Phase: `LINANG 1.0`, `LINANG 1.1 Cascading`, `LINANG 2.0`
   - Batch / Run Code (e.g., `UPSA-B1-C2`, `UPD-B1-C3`)
   - Assigned CU
   - Start Date, End Date, Venue
   - Resource Persons (Trainers / Facilitators)
   - Target vs Actual Participants
   - Efficiency Rating, Satisfaction Rating, Program Rating
   - Budget Allocated, Budget Utilized
4. **Participant / Demographic Record (`Participant`)**:
   - Linked to CU and ProgramRun
   - Full Name, Email, Office/Unit, Sex, Position/Designation
   - Employment Status (Permanent, Coterminous, UP Contractual, COS/JO)
   - Salary Grade, Length of Service, Highest Educational Attainment
   - Pre-Test Score, Post-Test Score, Evaluation Score, Attendance status, Certificate issued
5. **CMS Models (`SiteContent`, `Announcement`, `ResourceDocument`, `GalleryItem`)**:
   - Superuser editable content for public site pages.
