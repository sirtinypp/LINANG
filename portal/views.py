from django.shortcuts import render
from cms.models import SiteSetting, EditorialArticle, PageComponent, ResourceDocument
from monitoring.models import ProgramRun, ConstituentUniversity

def home(request):
    setting = SiteSetting.objects.first()
    if not setting:
        setting = SiteSetting.objects.create()

    articles = EditorialArticle.objects.filter(is_published=True).order_by('order')
    components = PageComponent.objects.filter(is_active=True).order_by('order')
    resources = ResourceDocument.objects.filter(is_public=True).order_by('category')
    
    # Program runs by series for the one-pager schedule section with visual card assets and detailed captions
    runs_1_0_raw = ProgramRun.objects.filter(program_type='LINANG 1.0').select_related('cu').order_by('id')
    runs_1_1_raw = ProgramRun.objects.filter(program_type='LINANG 1.1').select_related('cu').order_by('id')
    runs_2_0_raw = ProgramRun.objects.filter(program_type='LINANG 2.0').select_related('cu').order_by('id')

    # Card metadata mapping (image path, detailed popup write-up, and tags)
    card_metadata = {
        'OVPA': {
            'image': 'img/pdf/page_40__X2153.png',
            'caption': 'The UP Office of the Vice President for Administration (OVPA) successfully conducted its inaugural run of LINANG: Mga Serye ng Pagsasanay para sa Pagpapaunlad ng Paglilingkod sa Pamantasan at Bayan on February 28, 29, and March 1, 2024, at the UP National Engineering Center, UP Diliman. According to UP Vice President for Administration Augustus C. Resurreccion, this foundational series was organized to complement the plans and initiatives of UP President Angelo A. Jimenez and OVPA\'s benchmark research on Employee Engagement, Satisfaction, and Leadership Perception. A total of 41 personnel from the UP OVPA and select Constituent Universities completed the program, officially establishing the foundation of the system-wide LINANG rollout.',
            'badge': 'Pilot Inaugural Run'
        },
        'UPSA': {
            'image': 'img/pdf/page_41__X2208.png',
            'caption': 'The second run of LINANG 1.0 was conducted for the UP System Administration (UPSA) on August 14, 15, 16, 22, and 27, 2024, at the UP University Hotel in Diliman, Quezon City with 32 participants from various UPSA central offices. At the opening ceremonies, UP President Angelo A. Jimenez underscored that inefficiency poses a greater threat to public service than corruption, urging employees to critically assess their workflows and champion the university\'s Quality Management System (QMS) initiatives.',
            'badge': 'UPSA Central'
        },
        'UP Diliman': {
            'image': 'img/pdf/page_36__X1935.png',
            'caption': 'On November 5, 7, 12, 13, and 15, 2024, the UP Diliman LINANG 1.0 Program was conducted at the SOLAIR Auditorium and New Building, UP Diliman. The program was attended by 39 participants comprising both academic and administrative personnel. The rollout received steadfast commitment from Chancellor Edgardo Carlo Vistan II and HR Director Arthur Gonzales III, focusing on cultivating collaborative work culture, professional values, and completed staff work across academic units.',
            'badge': 'Flagship Campus'
        },
        'UP Cebu': {
            'image': 'img/pdf/page_39__X2098.png',
            'caption': 'Conducted on November 18-22, 2024, at the Performing Arts Hall, UP Cebu. 36 participants representing faculty and administrative divisions took part in the five-day intensive seminar. Vice Chancellor Hazel A. Trapero commended LINANG as an empowering and transformative initiative that equips staff with self-awareness, positive reinforcement, and tools to achieve their highest service potential.',
            'badge': 'Visayas Cluster'
        },
        'UP Mindanao': {
            'image': 'img/pdf/page_33__X1770.png',
            'caption': 'Conducted on February 3-7, 2025 at the CHSS Cultural Complex, UP Mindanao. 42 administrative personnel and department heads completed the comprehensive modules in ROSES, WAVES, and Completed Staff Work. The training fostered deepened team synergy and operational resilience in fulfilling UP Mindanao\'s mandate in the region.',
            'badge': 'Mindanao Cluster'
        },
        'UP Los Baños': {
            'image': 'img/pdf/page_32__X1715.png',
            'caption': 'Conducted on March 24, 25, 26, 27 and April 2, 2025 at the College of Public Affairs and Development (CPAF), UP Los Baños. 39 participants engaged in hands-on leadership exercises, value alignment, and problem-solving methodologies under Completed Staff Work to enhance institutional efficiency and stakeholder service.',
            'badge': 'Southern Luzon'
        },
        'UP PGH': {
            'image': 'img/pdf/page_34__X1825.png',
            'caption': 'Conducted on May 19-23, 2025 at the HRDD Training Room, Philippine General Hospital. 40 hospital administrators and support professionals participated in tailored workshops designed to improve communication under pressure, emotional intelligence, and collaborative problem-solving in front-line healthcare service delivery.',
            'badge': 'Healthcare Frontline'
        },
        'UP Tacloban': {
            'image': 'img/pdf/page_35__X1880.png',
            'caption': 'Held on July 7-11, 2025 at the Leyte Samar Heritage Center, UP Tacloban College. 42 participants from academic and support divisions completed the core tracks, emphasizing empathy, integrity, and proactive administrative support for Eastern Visayas communities.',
            'badge': 'Eastern Visayas'
        },
        'UP Manila': {
            'image': 'img/pdf/page_27__X1445.png',
            'caption': 'Held on November 24-28, 2025 at the Social Hall, PGH Building, UP Manila. 46 participants engaged in practical exercises emphasizing ethical public service, constructive interpersonal relationships, and Completed Staff Work frameworks tailored to health sciences administration.',
            'badge': 'Health Sciences'
        },
        'UP Visayas': {
            'image': 'img/pdf/page_26__X1390.png',
            'caption': 'Conducted on January 19-23, 2026 at the GCEB Training Room, Iloilo City Campus. 52 administrative and academic personnel participated in the week-long program, reinforcing organizational cohesion, honor before excellence, and standardized decision-making processes.',
            'badge': 'Western Visayas'
        },
        'UP Baguio': {
            'image': 'img/pdf/page_25__X1335.png',
            'caption': 'Conducted on February 9-13, 2026 at Balay Internasyonal, UP Baguio. 37 participants gathered to build shared values, interpersonal communication channels, and completed staff work practices in support of Northern Luzon initiatives.',
            'badge': 'Cordillera Cluster'
        },
        'UP Open U': {
            'image': 'img/pdf/page_25__X1335.png',
            'caption': 'Conducted on March 23-26, 2026 at CCDL, UPOU Headquarters in Los Baños, Laguna. With 48 participants completing the curriculum, this milestone run marked the triumphant completion of the foundational LINANG 1.0 series across all constituent universities of the UP System.',
            'badge': 'Milestone Finale'
        },
        # LINANG 2.0 Trainers Certification
        'LINANG 2.0 Batch 1': {
            'image': 'img/pdf/page_30__X1608.png',
            'caption': 'The University of the Philippines Office of the Vice President for Administration successfully launched the LINANG 2.0 Trainers\' Certification Program on June 10 and 11, 2025, at the UP Institute for Small-Scale Industries (ISSI), UP Diliman. Backed strongly by UP President Angelo A. Jimenez, the program certified a total of 63 trainers: 23 in ROSES, 21 in WAVES, and 19 in Completed Staff Work. These certified trainers form the vanguard that accelerates LINANG to reach over 14,500 employees across all UP campuses.',
            'badge': '63 Certified Trainers'
        },
        'LINANG 2.0 Batch 2': {
            'image': 'img/pdf/page_12__X618.png',
            'caption': 'Held on April 23-24, 2026, at the Institute for Small-Scale Industries, UP Diliman. The program certified 74 new trainers from across the university system. Spearheaded by VP Augustus Resurreccion and master trainers, Batch 2 expands the certified trainer pool to ensure sustained, high-fidelity delivery of the three core modules across all constituent universities.',
            'badge': '74 Certified Trainers'
        },
    }

    # LINANG 1.1 Cascading fallback image pool
    cascading_images = [
        'img/pdf/page_20__X1062.png',
        'img/pdf/page_18__X952.png',
        'img/pdf/page_16__X840.png',
        'img/pdf/page_14__X729.png',
        'img/pdf/page_11__X563.png',
        'img/pdf/page_21__X1117.png',
        'img/pdf/page_22__X1171.png',
        'img/pdf/page_23__X1227.png',
    ]

    def enrich_run(r, default_badge='Regional Cascading'):
        code = r.batch_run_code
        meta = None
        for key, val in card_metadata.items():
            if key in code or (r.cu and key in r.cu.name) or (r.cu and key in r.cu.code):
                meta = val
                break
        
        # Prioritize values directly edited & saved in CMS database
        if r.banner_image:
            r.card_image = r.banner_image.url
            r.is_uploaded = True
        elif r.image_url:
            r.card_image = r.image_url
            r.is_uploaded = False
        elif meta:
            r.card_image = meta['image']
            r.is_uploaded = False
        else:
            idx = (r.id or 1) % len(cascading_images)
            r.card_image = cascading_images[idx]
            r.is_uploaded = False

        if r.popup_caption:
            r.card_caption = r.popup_caption
        elif meta:
            r.card_caption = meta['caption']
        else:
            venue_txt = f" at {r.venue}" if r.venue else ""
            res_txt = f" facilitated by {r.resource_persons}" if r.resource_persons else " facilitated by Certified Regional Trainers"
            r.card_caption = (
                f"LINANG 1.1 Regional Cascading Batch: {r.batch_run_code} conducted on {r.training_dates}{venue_txt}. "
                f"This session trained {r.actual_participants} personnel{res_txt}, "
                f"reinforcing core competencies, organizational ethics, and Completed Staff Work directly in local operating units."
            )

        if r.card_badge:
            pass  # already on model
        elif meta:
            r.card_badge = meta.get('badge', default_badge)
        else:
            r.card_badge = default_badge

        return r

    runs_1_0 = [enrich_run(r, 'Foundational Run') for r in runs_1_0_raw]
    runs_1_1 = [enrich_run(r, 'Cascading Batch') for r in runs_1_1_raw]
    runs_2_0 = [enrich_run(r, 'Certification Run') for r in runs_2_0_raw]
    cus = ConstituentUniversity.objects.all()

    # Public Impact Metrics for Homepage Stats Bar
    from django.db.models import Sum, Avg
    total_trained = ProgramRun.objects.aggregate(s=Sum('actual_participants'))['s'] or 1489
    total_batches = ProgramRun.objects.count()
    total_cus_reached = ProgramRun.objects.values('cu').distinct().count()
    avg_satisfaction = ProgramRun.objects.exclude(program_rating__isnull=True).exclude(program_rating=0).aggregate(a=Avg('program_rating'))['a'] or 4.89

    stats = {
        'total_trained': total_trained,
        'total_batches': total_batches,
        'total_cus': total_cus_reached,
        'satisfaction_score': f"{avg_satisfaction:.2f}",
        'certified_trainers': 137,  # 63 Batch 1 + 74 Batch 2
    }

    context = {
        'setting': setting,
        'articles': articles,
        'components': components,
        'resources': resources,
        'runs_1_0': runs_1_0,
        'runs_1_1': runs_1_1,
        'runs_2_0': runs_2_0,
        'cus': cus,
        'stats': stats,
    }
    return render(request, 'portal/home.html', context)

def about(request):
    setting = SiteSetting.objects.first()
    return render(request, 'portal/about.html', {'setting': setting})

def programs(request):
    runs_1_0 = ProgramRun.objects.filter(program_type='LINANG 1.0').select_related('cu')
    runs_1_1 = ProgramRun.objects.filter(program_type='LINANG 1.1').select_related('cu')
    runs_2_0 = ProgramRun.objects.filter(program_type='LINANG 2.0').select_related('cu')
    return render(request, 'portal/programs.html', {
        'runs_1_0': runs_1_0,
        'runs_1_1': runs_1_1,
        'runs_2_0': runs_2_0,
    })

def resources(request):
    tier = request.GET.get('tier')
    items = ResourceDocument.objects.filter(is_public=True)
    if tier and tier != 'All':
        items = items.filter(program_tier=tier)
    return render(request, 'portal/resources.html', {'resources': items, 'selected_tier': tier})
