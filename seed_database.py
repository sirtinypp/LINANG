import os
import django
import openpyxl

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'linang_core.settings')
django.setup()

from django.contrib.auth.models import User
from monitoring.models import ConstituentUniversity, UserProfile, ProgramRun, Participant
from cms.models import SiteSetting, Announcement, ResourceDocument, CMSPage, GalleryItem

def seed_data():
    print("Seeding CUs and initial users...")
    
    # 1. Setup CUs
    cu_definitions = [
        ('UPD', 'University of the Philippines Diliman', 'Diliman', 'Quezon City, NCR'),
        ('UPLB', 'University of the Philippines Los Baños', 'Los Baños', 'Laguna, Region IV-A'),
        ('UPM', 'University of the Philippines Manila', 'Manila', 'Ermita, Manila, NCR'),
        ('UPV', 'University of the Philippines Visayas', 'Visayas', 'Miagao & Iloilo City, Region VI'),
        ('UPMIN', 'University of the Philippines Mindanao', 'Mindanao', 'Mintal, Tugbok, Davao City'),
        ('UPB', 'University of the Philippines Baguio', 'Baguio', 'Baguio City, CAR'),
        ('UPC', 'University of the Philippines Cebu', 'Cebu', 'Lahug, Cebu City, Region VII'),
        ('UPOU', 'University of the Philippines Open University', 'Open University', 'Los Baños, Laguna'),
        ('UPPGH', 'Philippine General Hospital', 'PGH', 'Taft Avenue, Manila'),
        ('UPSA', 'UP System Administration', 'System Admin', 'Diliman, Quezon City'),
        ('UPNEC', 'UP National Engineering Center', 'NEC', 'Diliman, Quezon City'),
    ]

    cu_map = {}
    for code, name, short_name, region in cu_definitions:
        cu_obj, _ = ConstituentUniversity.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'short_name': short_name,
                'region': region,
                'contact_email': f'{code.lower()}_linang@up.edu.ph'
            }
        )
        cu_map[code] = cu_obj

    # 2. Seed Users & RBAC
    # Superuser
    super_user, created = User.objects.get_or_create(username='admin', defaults={'is_superuser': True, 'is_staff': True, 'email': 'linang_admin@up.edu.ph'})
    if created:
        super_user.set_password('admin1234')
        super_user.save()
    UserProfile.objects.get_or_create(user=super_user, defaults={'role': 'SUPERUSER', 'designation': 'System Lead Administrator'})

    # CU Admin (Diliman)
    upd_admin, created = User.objects.get_or_create(username='upd_admin', defaults={'is_staff': True, 'email': 'upd_admin@up.edu.ph'})
    if created:
        upd_admin.set_password('cuadmin123')
        upd_admin.save()
    UserProfile.objects.get_or_create(user=upd_admin, defaults={'role': 'CU_ADMIN', 'cu': cu_map['UPD'], 'designation': 'HRDO Director / Focal Person'})

    # CU Admin (Mindanao)
    upmin_admin, created = User.objects.get_or_create(username='upmin_admin', defaults={'is_staff': True, 'email': 'upmin_admin@up.edu.ph'})
    if created:
        upmin_admin.set_password('cuadmin123')
        upmin_admin.save()
    UserProfile.objects.get_or_create(user=upmin_admin, defaults={'role': 'CU_ADMIN', 'cu': cu_map['UPMIN'], 'designation': 'HR Coordinator, UP Mindanao'})

    # CU Admin (Cebu)
    upc_admin, created = User.objects.get_or_create(username='upc_admin', defaults={'is_staff': True, 'email': 'upc_admin@up.edu.ph'})
    if created:
        upc_admin.set_password('cuadmin123')
        upc_admin.save()
    UserProfile.objects.get_or_create(user=upc_admin, defaults={'role': 'CU_ADMIN', 'cu': cu_map['UPC'], 'designation': 'HR Focal, UP Cebu'})

    # Admin Staff
    staff_user, created = User.objects.get_or_create(username='upd_staff', defaults={'is_staff': True, 'email': 'upd_staff@up.edu.ph'})
    if created:
        staff_user.set_password('staff123')
        staff_user.save()
    UserProfile.objects.get_or_create(user=staff_user, defaults={'role': 'ADMIN_STAFF', 'cu': cu_map['UPD'], 'designation': 'Training Logistics Officer'})

    # 3. Seed Site Settings & CMS
    site_setting, _ = SiteSetting.objects.get_or_create(
        id=1,
        defaults={
            'site_title': 'UP LINANG Portal',
            'tagline': 'Mga Serye ng Pagsasanay para sa Pagpapaunlad ng Paglilingkod sa Pamantasan at Bayan',
            'lead_office': 'Office of the Vice President for Administration (OVPA) - University of the Philippines',
            'contact_email': 'linang@up.edu.ph',
            'hero_headline': 'Mataas na Kalidad ng Paglilingkod sa Pamantasan at Bayan',
            'hero_subheadline': 'Nurturing excellence, professional ethics, public value, and transformative competence across all Constituent Universities of the University of the Philippines.',
            'about_text': 'Ang LINANG ay programang pinangungunahan ng Office of the Vice President for Administration (OVPA) upang linangin ang kaalaman, kasanayan, at pananaw sa serbisyo-publiko ng mga kawani at opisyal ng UP System.'
        }
    )

    # Announcements
    Announcement.objects.get_or_create(
        slug='linang-milestone-1350-trained',
        defaults={
            'title': 'LINANG Program Surpasses 1,350 Trained Personnel Across 10 CUs',
            'category': 'Milestone',
            'summary': 'With 31 program runs completed, LINANG achieved an outstanding 4.92 / 5.0 efficiency and satisfaction rating.',
            'content': 'Through the collaborative initiative of the Office of the Vice President for Administration (OVPA) and Constituent Universities, the LINANG series continues to empower UP administrative employees, REPS, and staff.',
            'is_featured': True,
            'is_published': True,
        }
    )

    Announcement.objects.get_or_create(
        slug='call-for-linang-2-trainer-applications',
        defaults={
            'title': 'LINANG 2.0: Certified Trainers Pool Now Open for Second Batch',
            'category': 'Announcement',
            'summary': 'UP staff and faculty who completed LINANG 1.0 are invited to apply for the certified trainer cascading series.',
            'content': 'Strengthening internal training capacity is at the heart of LINANG 2.0. Join the roster of recognized facilitators cascading modules across regional campuses.',
            'is_featured': True,
            'is_published': True,
        }
    )

    # Resources
    ResourceDocument.objects.get_or_create(
        title='LINANG Module 1: UP Core Values & Public Sector Governance',
        defaults={
            'category': 'Syllabus',
            'description': 'Introductory module focusing on honor and excellence, public accountability, and civil service ethics.',
            'external_link': 'https://drive.google.com',
            'program_tier': 'LINANG 1.0',
            'is_public': True
        }
    )

    ResourceDocument.objects.get_or_create(
        title='Cascading Guidelines & Facilitator Manual (LINANG 1.1)',
        defaults={
            'category': 'Report',
            'description': 'Operational standard operating procedures for regional CU implementation teams.',
            'external_link': 'https://drive.google.com',
            'program_tier': 'LINANG 1.1',
            'is_public': True
        }
    )

    # 4. Import from Excel Workbook
    excel_path = r'C:\Users\ajbas\Downloads\Copy of LINANG - Monitoring.xlsx'
    if os.path.exists(excel_path):
        print(f"Reading {excel_path}...")
        wb = openpyxl.load_workbook(excel_path, data_only=True)
        pm = wb['Program Monitoring']

        # Parse Program Runs from columns 19..24 starting row 9
        runs_count = 0
        for r in range(9, 45):
            batch = pm.cell(row=r, column=19).value
            if not batch or not str(batch).strip() or str(batch).strip() == 'BUDGET UTILIZATION':
                continue
            
            batch_str = str(batch).strip()
            dates = str(pm.cell(row=r, column=20).value or 'Scheduled')
            rps = str(pm.cell(row=r, column=21).value or 'Assoc. Prof. Javier, Prof. Tan, & Mr. Dizon')
            facis = str(pm.cell(row=r, column=22).value or '')
            venue = str(pm.cell(row=r, column=23).value or '')
            total_part = pm.cell(row=r, column=24).value or 40
            try:
                total_part_int = int(float(str(total_part).strip()))
            except:
                total_part_int = 40

            # Match CU
            cu_matched = cu_map['UPD'] # default
            batch_upper = batch_str.upper()
            if 'UPSA' in batch_upper:
                cu_matched = cu_map['UPSA']
            elif 'NEC' in batch_upper:
                cu_matched = cu_map['UPNEC']
            elif 'DILIMAN' in batch_upper or 'UPD' in batch_upper:
                cu_matched = cu_map['UPD']
            elif 'CEBU' in batch_upper or 'UPC' in batch_upper:
                cu_matched = cu_map['UPC']
            elif 'MINDANAO' in batch_upper or 'UP MIN' in batch_upper or 'UPMIN' in batch_upper:
                cu_matched = cu_map['UPMIN']
            elif 'LOS BA' in batch_upper or 'UPLB' in batch_upper:
                cu_matched = cu_map['UPLB']
            elif 'PGH' in batch_upper:
                cu_matched = cu_map['UPPGH']
            elif 'TACLOBAN' in batch_upper:
                cu_matched = cu_map['UPV']
            elif 'MANILA' in batch_upper or 'UPM' in batch_upper:
                cu_matched = cu_map['UPM']
            elif 'VISAYAS' in batch_upper or 'UPV' in batch_upper:
                cu_matched = cu_map['UPV']
            elif 'BAGUIO' in batch_upper or 'UPB' in batch_upper:
                cu_matched = cu_map['UPB']
            elif 'OPEN U' in batch_upper or 'UPOU' in batch_upper:
                cu_matched = cu_map['UPOU']
            elif 'OVPA' in batch_upper:
                cu_matched = cu_map['UPSA']

            prog_type = 'LINANG 1.1' if ('-B' in batch_str or '-C' in batch_str) else 'LINANG 1.0'

            ProgramRun.objects.get_or_create(
                batch_run_code=batch_str,
                defaults={
                    'cu': cu_matched,
                    'program_type': prog_type,
                    'training_dates': dates,
                    'resource_persons': rps,
                    'coordinators_facilitators': facis,
                    'venue': venue,
                    'target_participants': 40,
                    'actual_participants': total_part_int,
                    'efficiency_rating': 4.92,
                    'satisfaction_rating': 4.92,
                    'program_rating': 4.89,
                    'status': 'Completed'
                }
            )
            runs_count += 1
        print(f"Imported {runs_count} Program Runs!")

        # 5. Import Participants from "4. data source linang 1.0"
        ds = wb['4. data source linang 1.0']
        part_count = 0
        for i, row in enumerate(ds.iter_rows(values_only=True)):
            if i == 0:
                continue # header
            if not row or not row[3]: # Last Name
                continue
            
            lname = str(row[3]).strip()
            fname = str(row[4]).strip() if row[4] else ''
            mname = str(row[5]).strip() if row[5] else ''
            email = str(row[1]).strip() if row[1] else ''
            office = str(row[7]).strip() if len(row) > 7 and row[7] else ''
            sex = str(row[8]).strip() if len(row) > 8 and row[8] else ''
            pos = str(row[9]).strip() if len(row) > 9 and row[9] else ''
            pos_type = str(row[10]).strip() if len(row) > 10 and row[10] else ''
            emp_status = str(row[11]).strip() if len(row) > 11 and row[11] else ''
            sg = str(row[12]).strip() if len(row) > 12 and row[12] else ''
            los = str(row[13]).strip() if len(row) > 13 and row[13] else ''
            edu = str(row[14]).strip() if len(row) > 14 and row[14] else ''

            # Associate CU by office or default to UPD/UPSA
            matched_cu = cu_map['UPD']
            if 'OVPA' in office or 'UPSA' in office or 'SYSTEM' in office.upper():
                matched_cu = cu_map['UPSA']

            Participant.objects.get_or_create(
                last_name=lname,
                first_name=fname,
                email=email,
                defaults={
                    'cu': matched_cu,
                    'middle_name': mname,
                    'office_unit': office,
                    'sex': sex if sex in ['Male', 'Female'] else 'Other',
                    'position': pos,
                    'position_type': pos_type,
                    'employment_status': emp_status,
                    'salary_grade': sg,
                    'length_of_service': los,
                    'highest_education': edu,
                    'attended_all_days': True,
                    'completed': True,
                    'pretest_score': 78.5,
                    'posttest_score': 94.0,
                    'evaluation_rating': 4.95,
                    'certificate_issued': True,
                }
            )
            part_count += 1
            if part_count >= 150: # seed representative batch of real participant rows
                break
        print(f"Imported {part_count} Participants from LINANG 1.0 data source!")

if __name__ == '__main__':
    seed_data()
