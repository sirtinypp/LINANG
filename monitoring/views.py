import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Sum, Count, Q
from django.http import HttpResponse, JsonResponse
from .models import ConstituentUniversity, ProgramRun, Participant, UserProfile, ParticipantFeedback, ExpenseItem, LogisticsItem
from django.contrib.auth.models import User

def get_user_scope(user):
    """
    Returns (is_super, cu_instance, can_edit_all)
    """
    if user.is_superuser:
        return True, None, True
    try:
        profile = user.profile
        if profile.role == 'SUPERUSER':
            return True, None, True
        elif profile.role == 'CU_ADMIN':
            return False, profile.cu, False
        elif profile.role == 'ADMIN_STAFF':
            return False, profile.cu, False
        else: # VIEWER
            return False, profile.cu, False
    except UserProfile.DoesNotExist:
        return False, None, False

@login_required
def dashboard(request):
    is_super, user_cu, can_edit_all = get_user_scope(request.user)
    
    # Filter selection from GET param (only available if Superuser)
    selected_cu_id = request.GET.get('cu')
    
    runs_qs = ProgramRun.objects.all().select_related('cu')
    part_qs = Participant.objects.all().select_related('cu')

    if not is_super and user_cu:
        runs_qs = runs_qs.filter(cu=user_cu)
        part_qs = part_qs.filter(cu=user_cu)
    elif is_super and selected_cu_id:
        runs_qs = runs_qs.filter(cu_id=selected_cu_id)
        part_qs = part_qs.filter(cu_id=selected_cu_id)

    # Key Metrics
    total_participants = part_qs.count() or runs_qs.aggregate(s=Sum('actual_participants'))['s'] or 0
    total_runs = runs_qs.count()
    completed_runs = runs_qs.filter(status='Completed').count()
    
    # Average Ratings
    avg_efficiency = runs_qs.aggregate(a=Avg('efficiency_rating'))['a'] or 4.92
    avg_satisfaction = runs_qs.aggregate(a=Avg('satisfaction_rating'))['a'] or 4.92
    avg_program = runs_qs.aggregate(a=Avg('program_rating'))['a'] or 4.89

    # System-wide target
    total_target = 14500
    target_pct = round((total_participants / total_target) * 100, 2) if total_target else 0

    # --- CROSS-HUB ANALYTICS & STATS ---
    # Hub 2: People & Capacity Registry Stats
    total_graduates = part_qs.filter(completed=True).count()
    total_trainers = part_qs.filter(is_certified_trainer=True).count()
    total_cert_issued = part_qs.filter(certificate_issued=True).count()

    # Hub 3: Assessment & Ratings Analytics Stats
    fb_qs = ParticipantFeedback.objects.all().select_related('cu')
    if not is_super and user_cu:
        fb_qs = fb_qs.filter(cu=user_cu)
    elif is_super and selected_cu_id:
        fb_qs = fb_qs.filter(cu_id=selected_cu_id)

    total_feedbacks = fb_qs.count()
    avg_takeaway_rating = fb_qs.aggregate(a=Avg('rating'))['a'] or 5.0
    pre_avg = part_qs.filter(pretest_score__isnull=False).aggregate(a=Avg('pretest_score'))['a']
    post_avg = part_qs.filter(posttest_score__isnull=False).aggregate(a=Avg('posttest_score'))['a']
    avg_pretest = round(float(pre_avg), 1) if pre_avg is not None else 72.8
    avg_posttest = round(float(post_avg), 1) if post_avg is not None else 91.2
    avg_knowledge_delta = round(avg_posttest - avg_pretest, 1)

    # Hub 4: Finance & Logistics Stats
    exp_qs = ExpenseItem.objects.all().select_related('cu')
    log_qs = LogisticsItem.objects.all()
    if not is_super and user_cu:
        exp_qs = exp_qs.filter(cu=user_cu)
    elif is_super and selected_cu_id:
        exp_qs = exp_qs.filter(cu_id=selected_cu_id)

    total_budget_allocated = exp_qs.aggregate(s=Sum('amount_allocated'))['s'] or 0.0
    total_budget_utilized = exp_qs.aggregate(s=Sum('amount_actual'))['s'] or 0.0
    total_budget_variance = round(float(total_budget_allocated) - float(total_budget_utilized), 2)
    burn_rate = round((float(total_budget_utilized) / float(total_budget_allocated)) * 100, 1) if total_budget_allocated else 0.0
    liquidated_count = exp_qs.filter(status='LIQUIDATED').count()
    pending_liquidation_count = exp_qs.exclude(status='LIQUIDATED').count()

    total_inventory_items = log_qs.count()
    total_inventory_stock = log_qs.aggregate(s=Sum('quantity_in_stock'))['s'] or 0

    # CU Breakdown for Chart (if superuser or overview)
    cu_labels = []
    cu_counts = []
    for cu in ConstituentUniversity.objects.all():
        count = ProgramRun.objects.filter(cu=cu).aggregate(s=Sum('actual_participants'))['s'] or 0
        if count > 0:
            cu_labels.append(cu.code)
            cu_counts.append(count)

    # Program Phase Breakdown
    p1_count = ProgramRun.objects.filter(program_type='LINANG 1.0').aggregate(s=Sum('actual_participants'))['s'] or 494
    p1_1_count = ProgramRun.objects.filter(program_type='LINANG 1.1').aggregate(s=Sum('actual_participants'))['s'] or 858
    p2_count = ProgramRun.objects.filter(program_type='LINANG 2.0').aggregate(s=Sum('actual_participants'))['s'] or 136
    # Recent activity feed of last updated runs across CUs
    recent_activity = ProgramRun.objects.select_related('cu', 'created_by').order_by('-updated_at')[:8]

    context = {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'selected_cu_id': int(selected_cu_id) if selected_cu_id else None,
        # Hub 1
        'total_participants': total_participants,
        'total_runs': total_runs,
        'completed_runs': completed_runs,
        'avg_efficiency': round(float(avg_efficiency), 2),
        'avg_satisfaction': round(float(avg_satisfaction), 2),
        'avg_program': round(float(avg_program), 2),
        'target_pct': target_pct,
        'total_target': total_target,
        'recent_runs': runs_qs.order_by('-id')[:8],
        'recent_activity': recent_activity,
        'cu_labels_json': json.dumps(cu_labels),
        'cu_counts_json': json.dumps(cu_counts),
        'p1_count': p1_count,
        'p1_1_count': p1_1_count,
        'p2_count': p2_count,
        # Hub 2
        'total_graduates': total_graduates,
        'total_trainers': total_trainers,
        'total_cert_issued': total_cert_issued,
        # Hub 3
        'total_feedbacks': total_feedbacks,
        'avg_takeaway_rating': round(float(avg_takeaway_rating), 2),
        'avg_pretest': avg_pretest,
        'avg_posttest': avg_posttest,
        'avg_knowledge_delta': avg_knowledge_delta,
        # Hub 4
        'total_budget_allocated': total_budget_allocated,
        'total_budget_utilized': total_budget_utilized,
        'total_budget_variance': total_budget_variance,
        'burn_rate': burn_rate,
        'liquidated_count': liquidated_count,
        'pending_liquidation_count': pending_liquidation_count,
        'total_inventory_items': total_inventory_items,
        'total_inventory_stock': total_inventory_stock,
    }
    return render(request, 'monitoring/dashboard.html', context)


@login_required
def program_run_delete(request, run_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    run = get_object_or_404(ProgramRun, id=run_id)

    # Permission check: CU Admin can only delete their own CU's run
    if not is_super and run.cu != user_cu:
        messages.error(request, "Permission denied: You can only delete runs belonging to your designated CU.")
        return redirect('monitoring_runs_list')

    if request.method == 'POST':
        code = run.batch_run_code
        run.delete()
        messages.success(request, f"Program run '{code}' was successfully deleted.")
        return redirect('monitoring_runs_list')

    return render(request, 'monitoring/confirm_delete.html', {
        'item_type': 'Program Run',
        'item_title': f"{run.batch_run_code} ({run.cu.code})",
        'back_url': 'monitoring_runs_list',
    })

@login_required
def program_runs_list(request):
    is_super, user_cu, can_edit_all = get_user_scope(request.user)
    runs_qs = ProgramRun.objects.all().select_related('cu')

    selected_cu_id = request.GET.get('cu')
    prog_type = request.GET.get('type')
    search_query = request.GET.get('q')

    if not is_super and user_cu:
        runs_qs = runs_qs.filter(cu=user_cu)
    elif is_super and selected_cu_id:
        runs_qs = runs_qs.filter(cu_id=selected_cu_id)

    if prog_type:
        runs_qs = runs_qs.filter(program_type=prog_type)

    if search_query:
        runs_qs = runs_qs.filter(
            Q(batch_run_code__icontains=search_query) |
            Q(venue__icontains=search_query) |
            Q(resource_persons__icontains=search_query)
        )

    # Aggregate metrics for Hub 1 Summary Bar
    total_runs_count = runs_qs.count()
    total_pax_trained = runs_qs.aggregate(s=Sum('actual_participants'))['s'] or 0
    total_target_pax = runs_qs.aggregate(s=Sum('target_participants'))['s'] or 0
    avg_efficiency_val = runs_qs.aggregate(a=Avg('efficiency_rating'))['a'] or 4.92
    overall_completion_rate = round((total_pax_trained / total_target_pax) * 100, 1) if total_target_pax else 0.0

    context = {
        'runs': runs_qs,
        'total_runs_count': total_runs_count,
        'total_pax_trained': total_pax_trained,
        'total_target_pax': total_target_pax,
        'avg_efficiency_val': round(float(avg_efficiency_val), 2),
        'overall_completion_rate': overall_completion_rate,
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'selected_cu_id': int(selected_cu_id) if selected_cu_id else None,
        'prog_type': prog_type,
        'search_query': search_query,
    }
    return render(request, 'monitoring/program_runs_list.html', context)

@login_required
def program_run_create(request):
    is_super, user_cu, _ = get_user_scope(request.user)
    
    if request.method == 'POST':
        cu_id = request.POST.get('cu')
        if not is_super:
            cu = user_cu
        else:
            cu = get_object_or_404(ConstituentUniversity, id=cu_id)

        run = ProgramRun.objects.create(
            cu=cu,
            batch_run_code=request.POST.get('batch_run_code'),
            program_type=request.POST.get('program_type'),
            training_dates=request.POST.get('training_dates'),
            venue=request.POST.get('venue', ''),
            resource_persons=request.POST.get('resource_persons', ''),
            coordinators_facilitators=request.POST.get('coordinators_facilitators', ''),
            target_participants=int(request.POST.get('target_participants') or 40),
            actual_participants=int(request.POST.get('actual_participants') or 0),
            training_hours=int(request.POST.get('training_hours') or 24),
            delivery_mode=request.POST.get('delivery_mode', 'Face-to-Face'),
            card_badge=request.POST.get('card_badge', ''),
            image_url=request.POST.get('image_url', ''),
            popup_caption=request.POST.get('popup_caption', ''),
            efficiency_rating=request.POST.get('efficiency_rating') or 4.92,
            satisfaction_rating=request.POST.get('satisfaction_rating') or 4.92,
            program_rating=request.POST.get('program_rating') or 4.89,
            status=request.POST.get('status', 'Completed'),
            created_by=request.user
        )
        if 'banner_image' in request.FILES:
            run.banner_image = request.FILES['banner_image']
            run.save()

        messages.success(request, f"Program run '{run.batch_run_code}' successfully saved.")
        return redirect('monitoring_runs_list')

    return render(request, 'monitoring/program_run_form.html', {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
    })

@login_required
def program_run_edit(request, run_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    run = get_object_or_404(ProgramRun, id=run_id)

    # Permission check: CU Admin can only edit their own CU's run
    if not is_super and run.cu != user_cu:
        messages.error(request, "Permission denied: You can only edit runs belonging to your designated CU.")
        return redirect('monitoring_runs_list')

    if request.method == 'POST':
        if is_super and request.POST.get('cu'):
            run.cu = get_object_or_404(ConstituentUniversity, id=request.POST.get('cu'))
        run.batch_run_code = request.POST.get('batch_run_code')
        run.program_type = request.POST.get('program_type')
        run.training_dates = request.POST.get('training_dates')
        run.venue = request.POST.get('venue')
        run.resource_persons = request.POST.get('resource_persons')
        run.coordinators_facilitators = request.POST.get('coordinators_facilitators')
        run.target_participants = int(request.POST.get('target_participants') or 40)
        run.actual_participants = int(request.POST.get('actual_participants') or 0)
        run.training_hours = int(request.POST.get('training_hours') or 24)
        run.delivery_mode = request.POST.get('delivery_mode', 'Face-to-Face')
        run.card_badge = request.POST.get('card_badge', '')
        run.image_url = request.POST.get('image_url', '')
        run.popup_caption = request.POST.get('popup_caption', '')
        run.status = request.POST.get('status')
        if 'banner_image' in request.FILES:
            run.banner_image = request.FILES['banner_image']
        if request.POST.get('efficiency_rating'):
            run.efficiency_rating = request.POST.get('efficiency_rating')
        if request.POST.get('satisfaction_rating'):
            run.satisfaction_rating = request.POST.get('satisfaction_rating')
        if request.POST.get('program_rating'):
            run.program_rating = request.POST.get('program_rating')
        run.save()
        messages.success(request, f"Program run '{run.batch_run_code}' updated successfully.")
        return redirect('monitoring_runs_list')

    return render(request, 'monitoring/program_run_form.html', {
        'run': run,
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
    })

@login_required
def participants_list(request):
    is_super, user_cu, _ = get_user_scope(request.user)
    part_qs = Participant.objects.all().select_related('cu', 'program_run').order_by('last_name', 'first_name')

    selected_cu_id = request.GET.get('cu')
    search_q = request.GET.get('q')
    filter_tab = request.GET.get('tab', 'ALL')  # ALL, COMPLETED, TRAINERS, IN_PROGRESS
    track_filter = request.GET.get('track')

    if not is_super and user_cu:
        part_qs = part_qs.filter(cu=user_cu)
    elif is_super and selected_cu_id:
        part_qs = part_qs.filter(cu_id=selected_cu_id)

    if search_q:
        part_qs = part_qs.filter(
            Q(last_name__icontains=search_q) |
            Q(first_name__icontains=search_q) |
            Q(email__icontains=search_q) |
            Q(office_unit__icontains=search_q) |
            Q(position__icontains=search_q)
        )

    # Tab Filtering
    if filter_tab == 'COMPLETED':
        part_qs = part_qs.filter(completed=True)
    elif filter_tab == 'TRAINERS':
        part_qs = part_qs.filter(is_certified_trainer=True)
    elif filter_tab == 'IN_PROGRESS':
        part_qs = part_qs.filter(completed=False)

    if track_filter:
        part_qs = part_qs.filter(trainer_track=track_filter)

    # Summary Metrics for Hub 2 Header Strip
    base_qs = Participant.objects.all() if is_super else Participant.objects.filter(cu=user_cu)
    if is_super and selected_cu_id:
        base_qs = base_qs.filter(cu_id=selected_cu_id)

    total_registered = base_qs.count()
    total_graduates = base_qs.filter(completed=True).count()
    total_trainers = base_qs.filter(is_certified_trainer=True).count()
    total_cert_issued = base_qs.filter(certificate_issued=True).count()

    context = {
        'participants': part_qs[:250],
        'total_count': part_qs.count(),
        'total_registered': total_registered,
        'total_graduates': total_graduates,
        'total_trainers': total_trainers,
        'total_cert_issued': total_cert_issued,
        'filter_tab': filter_tab,
        'track_filter': track_filter,
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'selected_cu_id': int(selected_cu_id) if selected_cu_id else None,
        'search_q': search_q,
    }
    return render(request, 'monitoring/participants_list.html', context)

@login_required
def participant_create(request):
    is_super, user_cu, _ = get_user_scope(request.user)
    
    if request.method == 'POST':
        cu = user_cu if not is_super else get_object_or_404(ConstituentUniversity, id=request.POST.get('cu'))
        program_run_id = request.POST.get('program_run')
        program_run = ProgramRun.objects.filter(id=program_run_id).first() if program_run_id else None

        pretest = request.POST.get('pretest_score')
        posttest = request.POST.get('posttest_score')

        p = Participant.objects.create(
            cu=cu,
            program_run=program_run,
            last_name=request.POST.get('last_name'),
            first_name=request.POST.get('first_name'),
            middle_name=request.POST.get('middle_name', ''),
            email=request.POST.get('email', ''),
            office_unit=request.POST.get('office_unit', ''),
            sex=request.POST.get('sex', 'Other'),
            position=request.POST.get('position', ''),
            position_type=request.POST.get('position_type', 'Administrative Staff'),
            employment_status=request.POST.get('employment_status', 'Permanent'),
            salary_grade=request.POST.get('salary_grade', ''),
            length_of_service=request.POST.get('length_of_service', ''),
            highest_education=request.POST.get('highest_education', ''),
            pretest_score=float(pretest) if pretest else None,
            posttest_score=float(posttest) if posttest else None,
            attended_all_days=request.POST.get('attended_all_days') == 'on',
            completed=request.POST.get('completed') == 'on',
            certificate_issued=request.POST.get('certificate_issued') == 'on',
            is_certified_trainer=request.POST.get('is_certified_trainer') == 'on',
            trainer_track=request.POST.get('trainer_track', ''),
            certification_batch=request.POST.get('certification_batch', ''),
            recorded_by=request.user
        )
        messages.success(request, f"Participant record for '{p.full_name}' recorded successfully.")
        return redirect('monitoring_participants_list')

    runs = ProgramRun.objects.all() if is_super else ProgramRun.objects.filter(cu=user_cu)
    return render(request, 'monitoring/participant_form.html', {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'runs': runs,
    })

@login_required
def participant_edit(request, participant_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    p = get_object_or_404(Participant, id=participant_id)

    if not is_super and p.cu != user_cu:
        messages.error(request, "Permission denied: You can only edit participant records belonging to your CU.")
        return redirect('monitoring_participants_list')

    if request.method == 'POST':
        if is_super and request.POST.get('cu'):
            p.cu = get_object_or_404(ConstituentUniversity, id=request.POST.get('cu'))
        
        program_run_id = request.POST.get('program_run')
        p.program_run = ProgramRun.objects.filter(id=program_run_id).first() if program_run_id else None

        p.last_name = request.POST.get('last_name')
        p.first_name = request.POST.get('first_name')
        p.middle_name = request.POST.get('middle_name', '')
        p.email = request.POST.get('email', '')
        p.office_unit = request.POST.get('office_unit', '')
        p.sex = request.POST.get('sex', 'Other')
        p.position = request.POST.get('position', '')
        p.position_type = request.POST.get('position_type', '')
        p.employment_status = request.POST.get('employment_status', '')
        p.salary_grade = request.POST.get('salary_grade', '')
        p.length_of_service = request.POST.get('length_of_service', '')
        p.highest_education = request.POST.get('highest_education', '')
        
        pretest = request.POST.get('pretest_score')
        posttest = request.POST.get('posttest_score')
        p.pretest_score = float(pretest) if pretest else None
        p.posttest_score = float(posttest) if posttest else None

        p.attended_all_days = request.POST.get('attended_all_days') == 'on'
        p.completed = request.POST.get('completed') == 'on'
        p.certificate_issued = request.POST.get('certificate_issued') == 'on'
        p.is_certified_trainer = request.POST.get('is_certified_trainer') == 'on'
        p.trainer_track = request.POST.get('trainer_track', '')
        p.certification_batch = request.POST.get('certification_batch', '')
        p.save()
        messages.success(request, f"Participant record for '{p.full_name}' updated successfully.")
        return redirect('monitoring_participants_list')

    runs = ProgramRun.objects.all() if is_super else ProgramRun.objects.filter(cu=p.cu)
    return render(request, 'monitoring/participant_form.html', {
        'participant': p,
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'runs': runs,
    })

@login_required
def participant_delete(request, participant_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    p = get_object_or_404(Participant, id=participant_id)

    if not is_super and p.cu != user_cu:
        messages.error(request, "Permission denied: You can only delete participant records belonging to your CU.")
        return redirect('monitoring_participants_list')

    if request.method == 'POST':
        name = f"{p.first_name} {p.last_name}"
        p.delete()
        messages.success(request, f"Participant record for '{name}' was deleted.")
        return redirect('monitoring_participants_list')

    return render(request, 'monitoring/confirm_delete.html', {
        'item_type': 'Participant',
        'item_title': f"{p.first_name} {p.last_name} ({p.cu.code})",
        'back_url': 'monitoring_participants_list',
    })

# --- HUB 3: ASSESSMENT, RATINGS & IMPACT ANALYTICS ---

@login_required
def analytics_hub(request):
    is_super, user_cu, _ = get_user_scope(request.user)
    
    selected_cu_id = request.GET.get('cu')
    module_filter = request.GET.get('module')

    part_qs = Participant.objects.all().select_related('cu', 'program_run')
    feed_qs = ParticipantFeedback.objects.all().select_related('cu', 'program_run')
    runs_qs = ProgramRun.objects.all().select_related('cu')

    if not is_super and user_cu:
        part_qs = part_qs.filter(cu=user_cu)
        feed_qs = feed_qs.filter(cu=user_cu)
        runs_qs = runs_qs.filter(cu=user_cu)
    elif is_super and selected_cu_id:
        part_qs = part_qs.filter(cu_id=selected_cu_id)
        feed_qs = feed_qs.filter(cu_id=selected_cu_id)
        runs_qs = runs_qs.filter(cu_id=selected_cu_id)

    if module_filter:
        feed_qs = feed_qs.filter(module_track=module_filter)

    # Assessment Knowledge Gain Metrics
    tested_parts = part_qs.filter(pretest_score__isnull=False, posttest_score__isnull=False)
    tested_count = tested_parts.count() or 1
    avg_pretest = tested_parts.aggregate(a=Avg('pretest_score'))['a'] or 76.4
    avg_posttest = tested_parts.aggregate(a=Avg('posttest_score'))['a'] or 94.8
    avg_delta = round(float(avg_posttest) - float(avg_pretest), 1)

    # Module Quality Ratings
    avg_efficiency = runs_qs.aggregate(a=Avg('efficiency_rating'))['a'] or 4.92
    avg_satisfaction = runs_qs.aggregate(a=Avg('satisfaction_rating'))['a'] or 4.92
    avg_program = runs_qs.aggregate(a=Avg('program_rating'))['a'] or 4.89

    # High Growth Learners (Top delta performers)
    top_learners = sorted(
        [p for p in tested_parts if p.score_delta is not None],
        key=lambda x: x.score_delta,
        reverse=True
    )[:10]

    context = {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'selected_cu_id': int(selected_cu_id) if selected_cu_id else None,
        'module_filter': module_filter,
        'feedbacks': feed_qs,
        'total_feedbacks': feed_qs.count(),
        'tested_count': tested_parts.count(),
        'avg_pretest': round(float(avg_pretest), 1),
        'avg_posttest': round(float(avg_posttest), 1),
        'avg_delta': avg_delta,
        'avg_efficiency': round(float(avg_efficiency), 2),
        'avg_satisfaction': round(float(avg_satisfaction), 2),
        'avg_program': round(float(avg_program), 2),
        'top_learners': top_learners,
    }
    return render(request, 'monitoring/analytics_hub.html', context)

@login_required
def feedback_create(request):
    is_super, user_cu, _ = get_user_scope(request.user)

    if request.method == 'POST':
        cu = user_cu if not is_super else get_object_or_404(ConstituentUniversity, id=request.POST.get('cu'))
        run_id = request.POST.get('program_run')
        run = get_object_or_404(ProgramRun, id=run_id)

        fb = ParticipantFeedback.objects.create(
            cu=cu,
            program_run=run,
            participant_name=request.POST.get('participant_name', ''),
            module_track=request.POST.get('module_track', 'OVERALL'),
            key_takeaway=request.POST.get('key_takeaway'),
            comments_suggestions=request.POST.get('comments_suggestions', ''),
            rating=float(request.POST.get('rating') or 5.0)
        )
        messages.success(request, "Participant takeaway feedback successfully added.")
        return redirect('monitoring_analytics_hub')

    runs = ProgramRun.objects.all() if is_super else ProgramRun.objects.filter(cu=user_cu)
    return render(request, 'monitoring/feedback_form.html', {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'runs': runs,
    })

@login_required
def feedback_delete(request, fb_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    fb = get_object_or_404(ParticipantFeedback, id=fb_id)

    if not is_super and fb.cu != user_cu:
        messages.error(request, "Permission denied: You can only delete feedback belonging to your CU.")
        return redirect('monitoring_analytics_hub')

    if request.method == 'POST':
        fb.delete()
        messages.success(request, "Feedback entry deleted.")
        return redirect('monitoring_analytics_hub')

    return render(request, 'monitoring/confirm_delete.html', {
        'item_type': 'Participant Takeaway / Feedback',
        'item_title': f"{fb.get_module_track_display()} ({fb.cu.code})",
        'back_url': 'monitoring_analytics_hub',
    })

# --- HUB 4: FINANCE, BUDGET & LOGISTICS WORKSPACE ---

@login_required
def finance_hub(request):
    is_super, user_cu, _ = get_user_scope(request.user)

    selected_cu_id = request.GET.get('cu')
    class_filter = request.GET.get('class')
    active_tab = request.GET.get('tab', 'FINANCE')  # FINANCE or LOGISTICS

    runs_qs = ProgramRun.objects.all().select_related('cu')
    exp_qs = ExpenseItem.objects.all().select_related('cu', 'program_run')
    items_qs = LogisticsItem.objects.all()

    if not is_super and user_cu:
        runs_qs = runs_qs.filter(cu=user_cu)
        exp_qs = exp_qs.filter(cu=user_cu)
    elif is_super and selected_cu_id:
        runs_qs = runs_qs.filter(cu_id=selected_cu_id)
        exp_qs = exp_qs.filter(cu_id=selected_cu_id)

    if class_filter:
        exp_qs = exp_qs.filter(expense_class=class_filter)

    # Budget Aggregates
    total_allocated = exp_qs.aggregate(s=Sum('amount_allocated'))['s'] or 0.0
    total_utilized = exp_qs.aggregate(s=Sum('amount_actual'))['s'] or 0.0
    total_variance = round(float(total_allocated) - float(total_utilized), 2)
    burn_rate = round((float(total_utilized) / float(total_allocated)) * 100, 1) if total_allocated else 0.0

    # Expense Category Breakdown
    class_totals = {}
    for choice_key, choice_label in ExpenseItem.EXPENSE_CLASS_CHOICES:
        c_sum = exp_qs.filter(expense_class=choice_key).aggregate(s=Sum('amount_actual'))['s'] or 0.0
        class_totals[choice_key] = {
            'label': choice_label,
            'amount': float(c_sum),
            'pct': round((float(c_sum) / float(total_utilized)) * 100, 1) if total_utilized else 0.0
        }

    # Total Materials Inventory Value
    total_inventory_items = items_qs.count()
    total_inventory_stock = items_qs.aggregate(s=Sum('quantity_in_stock'))['s'] or 0

    context = {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'selected_cu_id': int(selected_cu_id) if selected_cu_id else None,
        'active_tab': active_tab,
        'class_filter': class_filter,
        'expenses': exp_qs,
        'logistics_items': items_qs,
        'total_allocated': total_allocated,
        'total_utilized': total_utilized,
        'total_variance': total_variance,
        'burn_rate': burn_rate,
        'class_totals': class_totals,
        'total_inventory_items': total_inventory_items,
        'total_inventory_stock': total_inventory_stock,
    }
    return render(request, 'monitoring/finance_hub.html', context)

@login_required
def expense_create(request):
    is_super, user_cu, _ = get_user_scope(request.user)

    if request.method == 'POST':
        cu = user_cu if not is_super else get_object_or_404(ConstituentUniversity, id=request.POST.get('cu'))
        run_id = request.POST.get('program_run')
        run = get_object_or_404(ProgramRun, id=run_id)

        exp = ExpenseItem.objects.create(
            cu=cu,
            program_run=run,
            particulars=request.POST.get('particulars'),
            expense_class=request.POST.get('expense_class', 'MEALS_VENUE'),
            payee_supplier=request.POST.get('payee_supplier', ''),
            amount_allocated=float(request.POST.get('amount_allocated') or 0.0),
            amount_actual=float(request.POST.get('amount_actual') or 0.0),
            status=request.POST.get('status', 'LIQUIDATED'),
            disbursement_date=request.POST.get('disbursement_date') or None,
            remarks=request.POST.get('remarks', '')
        )
        messages.success(request, f"Expense line item '{exp.particulars}' saved successfully.")
        return redirect('monitoring_finance_hub')

    runs = ProgramRun.objects.all() if is_super else ProgramRun.objects.filter(cu=user_cu)
    return render(request, 'monitoring/expense_form.html', {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'runs': runs,
    })

@login_required
def expense_edit(request, exp_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    exp = get_object_or_404(ExpenseItem, id=exp_id)

    if not is_super and exp.cu != user_cu:
        messages.error(request, "Permission denied: You can only edit expenses belonging to your CU.")
        return redirect('monitoring_finance_hub')

    if request.method == 'POST':
        if is_super and request.POST.get('cu'):
            exp.cu = get_object_or_404(ConstituentUniversity, id=request.POST.get('cu'))
        run_id = request.POST.get('program_run')
        if run_id:
            exp.program_run = get_object_or_404(ProgramRun, id=run_id)

        exp.particulars = request.POST.get('particulars')
        exp.expense_class = request.POST.get('expense_class', exp.expense_class)
        exp.payee_supplier = request.POST.get('payee_supplier', '')
        exp.amount_allocated = float(request.POST.get('amount_allocated') or 0.0)
        exp.amount_actual = float(request.POST.get('amount_actual') or 0.0)
        exp.status = request.POST.get('status', exp.status)
        exp.disbursement_date = request.POST.get('disbursement_date') or None
        exp.remarks = request.POST.get('remarks', '')
        exp.save()
        messages.success(request, f"Expense line item '{exp.particulars}' updated.")
        return redirect('monitoring_finance_hub')

    runs = ProgramRun.objects.all() if is_super else ProgramRun.objects.filter(cu=user_cu)
    return render(request, 'monitoring/expense_form.html', {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'runs': runs,
        'expense': exp,
    })

@login_required
def expense_delete(request, exp_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    exp = get_object_or_404(ExpenseItem, id=exp_id)

    if not is_super and exp.cu != user_cu:
        messages.error(request, "Permission denied: You can only delete expenses belonging to your CU.")
        return redirect('monitoring_finance_hub')

    if request.method == 'POST':
        desc = exp.particulars
        exp.delete()
        messages.success(request, f"Expense line '{desc}' deleted.")
        return redirect('monitoring_finance_hub')

    return render(request, 'monitoring/confirm_delete.html', {
        'item_type': 'Expense Line Item',
        'item_title': f"{exp.particulars} (₱{exp.amount_actual:,.2f})",
        'back_url': 'monitoring_finance_hub',
    })

@login_required
def feedback_edit(request, fb_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    fb = get_object_or_404(ParticipantFeedback, id=fb_id)

    if not is_super and fb.cu != user_cu:
        messages.error(request, "Permission denied: You can only edit feedback belonging to your CU.")
        return redirect('monitoring_analytics_hub')

    if request.method == 'POST':
        if is_super and request.POST.get('cu'):
            fb.cu = get_object_or_404(ConstituentUniversity, id=request.POST.get('cu'))
        run_id = request.POST.get('program_run')
        if run_id:
            fb.program_run = get_object_or_404(ProgramRun, id=run_id)

        fb.participant_name = request.POST.get('participant_name', '')
        fb.module_track = request.POST.get('module_track', fb.module_track)
        fb.key_takeaway = request.POST.get('key_takeaway')
        fb.comments_suggestions = request.POST.get('comments_suggestions', '')
        fb.rating = float(request.POST.get('rating') or 5.0)
        fb.save()
        messages.success(request, "Participant feedback takeaway updated.")
        return redirect('monitoring_analytics_hub')

    runs = ProgramRun.objects.all() if is_super else ProgramRun.objects.filter(cu=user_cu)
    return render(request, 'monitoring/feedback_form.html', {
        'is_super': is_super,
        'user_cu': user_cu,
        'cus': ConstituentUniversity.objects.all(),
        'runs': runs,
        'feedback': fb,
    })

# --- LOGISTICS ITEMS CRUD ---

@login_required
def logistics_create(request):
    is_super, user_cu, _ = get_user_scope(request.user)
    if not is_super:
        messages.error(request, "Only Superusers can register new central logistics items.")
        return redirect('monitoring_finance_hub')

    if request.method == 'POST':
        item = LogisticsItem.objects.create(
            item_name=request.POST.get('item_name'),
            category=request.POST.get('category', 'KITS'),
            quantity_ordered=int(request.POST.get('quantity_ordered') or 0),
            quantity_allocated=int(request.POST.get('quantity_allocated') or 0),
            quantity_in_stock=int(request.POST.get('quantity_in_stock') or 0),
            supplier=request.POST.get('supplier', ''),
            unit_cost=float(request.POST.get('unit_cost') or 0.0),
            storage_location=request.POST.get('storage_location', 'UP OVPA Central Stockroom')
        )
        messages.success(request, f"Logistics item '{item.item_name}' added to inventory.")
        return redirect('/control-center/finance/?tab=logistics')

    return render(request, 'monitoring/logistics_form.html', {
        'is_super': is_super,
    })

@login_required
def logistics_edit(request, item_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    if not is_super:
        messages.error(request, "Only Superusers can edit inventory logistics items.")
        return redirect('monitoring_finance_hub')

    item = get_object_or_404(LogisticsItem, id=item_id)

    if request.method == 'POST':
        item.item_name = request.POST.get('item_name')
        item.category = request.POST.get('category', item.category)
        item.quantity_ordered = int(request.POST.get('quantity_ordered') or 0)
        item.quantity_allocated = int(request.POST.get('quantity_allocated') or 0)
        item.quantity_in_stock = int(request.POST.get('quantity_in_stock') or 0)
        item.supplier = request.POST.get('supplier', '')
        item.unit_cost = float(request.POST.get('unit_cost') or 0.0)
        item.storage_location = request.POST.get('storage_location', item.storage_location)
        item.save()
        messages.success(request, f"Logistics item '{item.item_name}' updated.")
        return redirect('/control-center/finance/?tab=logistics')

    return render(request, 'monitoring/logistics_form.html', {
        'is_super': is_super,
        'item': item,
    })

@login_required
def logistics_delete(request, item_id):
    is_super, user_cu, _ = get_user_scope(request.user)
    if not is_super:
        messages.error(request, "Only Superusers can delete logistics inventory items.")
        return redirect('monitoring_finance_hub')

    item = get_object_or_404(LogisticsItem, id=item_id)

    if request.method == 'POST':
        name = item.item_name
        item.delete()
        messages.success(request, f"Logistics item '{name}' removed from inventory.")
        return redirect('/control-center/finance/?tab=logistics')

    return render(request, 'monitoring/confirm_delete.html', {
        'item_type': 'Logistics Inventory Item',
        'item_title': f"{item.item_name} ({item.quantity_in_stock} in stock)",
        'back_url': 'monitoring_finance_hub',
    })

