import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'linang_core.settings')
django.setup()

from cms.models import SiteSetting, EditorialArticle, PageComponent

def run_seed():
    setting, _ = SiteSetting.objects.get_or_create(id=1)
    setting.site_title = 'THE LINANG PORTAL'
    setting.tagline = 'Mga Serye ng Pagsasanay para sa Pagpapaunlad ng Paglilingkod sa Pamantasan at Bayan'
    setting.lead_office = 'University of the Philippines - Office of the Vice President for Administration (OVPA)'
    setting.contact_phone = '(+632) 8981-8500 local 2525 or 2526'
    setting.contact_email = 'linang.ovpa@up.edu.ph or ovpa@up.edu.ph'
    setting.save()

    EditorialArticle.objects.update_or_create(
        order=1,
        defaults={
            'title': 'UP LINANG: Shaping Competence and Promoting Honor and Excellence for the Nation',
            'subtitle': 'Transforming dynamic relationships, work values, and Completed Staff Work across constituent universities',
            'kicker': 'FEATURE REPORT • 2024 PROGRAM RUNS',
            'section_category': 'FEATURE',
            'image_url': '/static/img/pdf/page_2__X67.png',
            'figure_label': 'Figure 1',
            'image_caption': 'VP Augustus Resurreccion & VP Leo Cubillan during the UPSA run, HR Director Arthur Gonzales III and Chancellor Edgardo Vistan II during the UP Diliman run, and VC Hazel Trapero in UP Cebu. Photo by the UP LINANG Team, UP OVPA.',
            'lead_paragraph': 'Guided by the university motto "Honor and Excellence in the Service of the Nation", and aligned with the strategic plans and Quality Management System (QMS) initiatives of UP President Angelo A. Jimenez, the UP LINANG was established to advance these aspirations. This program aims to cultivate dynamic relationships, social responsibility, appropriate behavior, and a commitment to the quality of work within the university.',
            'body_content': """In his inaugural message, President Jimenez highlighted the critical impact of inefficiency on public service, arguing that countless opportunities to serve the Filipino people are squandered due to sluggish operations and ineffective systems. He called on all UP employees to critically assess work processes, emphasizing responsiveness to students, faculty, REPS, administrative staff, and the general public.

The program encompasses a comprehensive series of training sessions aimed at enhancing core human resource competencies:

1. UNANG SERYE: RELASYON AT OPERASYON — Relationship Operations and Sensitivity Enhancement Seminar (ROSES), spearheaded by Professor Richard S. Javier, UP OVPA Assistant Vice President. Focuses on the pivotal role of self-awareness, emotional intelligence, positive strokes, and group cohesion.

2. IKALAWANG SERYE: ASAL SA PAGGAWA — Work Attitude and Value Enhancement Seminar (WAVES), led by Dr. Tiffany Adelaine G. Tan, UP OVPA Assistant Vice President. Highlights how belief systems shape behavior. Echoes Prof. Emeritus Solita Monsod's call for 'honor before excellence', asserting that if 20% of staff embody these values, they transform the entire institutional culture.

3. IKATLONG SERYE: KALIDAD NG TRABAHO — Completed Staff Work (CSW), headed by Mr. Pepito T. Dizon, UP OVPA Program Development Associate. Instills CSW as a personal habit and organizational culture. Guides personnel to systematically identify problems and analyze decision-ready alternatives.""",
            'sidebar_title': '2024 Initial Rollouts',
            'sidebar_content': """• UP OVPA Pilot Run: 28-29 Feb & 1 Mar 2024 (NEC, Diliman - 41 Pax)
• UP System Administration: 14-27 Aug 2024 (Univ. Hotel - 32 Pax)
• UP Diliman: 5-26 Nov 2024 (SOLAIR Auditorium - 39 Pax)
• UP Cebu: 18-22 Nov 2024 (Performance Art Hall - 36 Pax)""",
            'is_published': True
        }
    )

    EditorialArticle.objects.update_or_create(
        order=2,
        defaults={
            'title': 'LINANG Strengthens Character and Competence in Public Service Across the UP System',
            'subtitle': 'Regional Constituent Universities mobilize local facilitators following completion of foundational programs',
            'kicker': 'PROGRAM EXPANSION • 2025 CASCADING',
            'section_category': 'EXPANSION',
            'image_url': '/static/img/pdf/page_23__X1227.png',
            'figure_label': 'Figure 2',
            'image_caption': 'Regional cascading sessions bringing together administrative employees, REPS, and staff across Luzon, Visayas, and Mindanao. Photo by the UP LINANG Team, UP OVPA.',
            'lead_paragraph': 'Building on the success of LINANG 1.0 and the LINANG 2.0 Trainers Certification Program, the University of the Philippines Office of the Vice President for Administration (UP OVPA) continues to reinforce character and competence across the UP System through its cascading implementation of the LINANG Program.',
            'body_content': """While LINANG 1.0 and LINANG 2.0 are still being rolled out to other UP constituent universities, several CUs that have completed the program and produced certified trainers have already begun facilitating their own cascading sessions. In October 2025, the UP System Administration, UP Diliman, and UP Los Baños successfully conducted their respective cascading programs.

Cascading schedules carried into 2026 across UP Mindanao, UP Visayas, UP Baguio, UP Open University, UP PGH, and specialized units including the UP Diliman College of Engineering.""",
            'sidebar_title': 'Key Cascading Batches',
            'sidebar_content': """• UP Mindanao B1: 26-27 Nov & 3 Dec 2025
• UP Mindanao B2: 30 Jan & 2-3 Feb 2026
• UP Visayas: 19, 20, 21, 22, 23 Jan 2026
• UP Diliman B2: 14-27 Apr 2026
• UPD College of Engg: 13-14 Jul 2026 (148 Pax)
• UP Open University: 7, 8, 9 Jul 2026""",
            'is_published': True
        }
    )

    EditorialArticle.objects.update_or_create(
        order=3,
        defaults={
            'title': 'UP OVPA Launches LINANG 2.0 Trainers Certification Program',
            'subtitle': 'Expanding the University pool of certified facilitators to reach over 14,500 personnel nationwide',
            'kicker': 'SUSTAINABILITY • TRAINING OF TRAINERS (TOT)',
            'section_category': 'TRAINERS',
            'image_url': '/static/img/pdf/page_36__X1935.png',
            'figure_label': 'Figure 3',
            'image_caption': 'Batch 1 and Batch 2 Certified Trainers convened at the Institute for Small-Scale Industries (ISSI), UP Diliman. Photo by the UP LINANG Team, UP OVPA.',
            'lead_paragraph': 'The University of the Philippines (UP) Office of the Vice President for Administration successfully conducted the LINANG 2.0 Trainers Certification Program at the Institute for Small-Scale Industries in UP Diliman. This marked a major step toward reaching and training over 14,500 employees across the UP System on dynamic relationships, social responsibility, appropriate behaviors, and quality of work.',
            'body_content': """With the strong support of UP President Angelo Jimenez and Vice President for Administration Augustus Resurreccion, Batch 1 certified 63 trainers, followed by a second cohort of 74 newly-minted trainers in April 2026.

In 2.0, graduates of LINANG 1.0 zero in on a specific module they intend to facilitate. Once certified, they take ownership of conducting new batches within their respective campuses, securing the long-term institutional continuity of the LINANG philosophy.""",
            'sidebar_title': 'Capacity Milestones',
            'sidebar_content': """• Total Certified Trainers: 136 Trainers
• Target Reach by 2029: 20% of UP Personnel
• Lead System Office: UP OVPA & System HRDO""",
            'is_published': True
        }
    )

    PageComponent.objects.update_or_create(
        order=1,
        defaults={
            'title': 'Administrative Notice',
            'component_type': 'ANNOUNCEMENT_STRIP',
            'subtitle': 'LINANG 1.0 Program Concludes in March 2026 with UP Open University as Final CU Participant.',
            'meta_info': 'Official Memorandum from UP OVPA',
            'is_active': True
        }
    )

    PageComponent.objects.update_or_create(
        order=2,
        defaults={
            'title': 'Honor Before Excellence Principle',
            'component_type': 'QUOTE_CALLOUT',
            'content': 'If just 20% of UP employees—those who influence 80% of transactions—practice honor before excellence, the entire institution will embody this principle in its service to the nation.',
            'meta_info': 'Dr. Tiffany Adelaine G. Tan, Assistant Vice President for Administration',
            'is_active': True
        }
    )
    print("Seed complete!")

if __name__ == '__main__':
    run_seed()
