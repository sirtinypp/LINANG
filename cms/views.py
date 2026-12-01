from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import SiteSetting, EditorialArticle, PageComponent, ResourceDocument
from monitoring.models import ProgramRun, ConstituentUniversity
from monitoring.views import get_user_scope

def superuser_required(view_func):
    """Decorator ensuring only superusers can manage website content"""
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        is_super, _, _ = get_user_scope(request.user)
        if not is_super:
            messages.error(request, "Access restricted: The Content Management System (CMS) is exclusively for Superusers.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@superuser_required
def cms_dashboard(request):
    articles = EditorialArticle.objects.all()
    components = PageComponent.objects.all()
    resources = ResourceDocument.objects.all()
    runs = ProgramRun.objects.all()
    setting = SiteSetting.objects.first()

    context = {
        'setting': setting,
        'articles': articles,
        'components': components,
        'resources': resources,
        'runs': runs,
        'total_articles': articles.count(),
        'total_components': components.count(),
        'total_resources': resources.count(),
        'total_runs': runs.count(),
    }
    return render(request, 'cms/cms_dashboard.html', context)

# --- SCHEDULE CARDS MANAGEMENT ---

@superuser_required
def schedule_cards_list(request):
    program_filter = request.GET.get('program', 'ALL')
    runs = ProgramRun.objects.select_related('cu').order_by('id')
    if program_filter != 'ALL':
        runs = runs.filter(program_type=program_filter)

    return render(request, 'cms/schedule_cards_list.html', {
        'runs': runs,
        'selected_program': program_filter,
    })

@superuser_required
def schedule_card_edit(request, run_id):
    run = get_object_or_404(ProgramRun, id=run_id)
    cus = ConstituentUniversity.objects.all()

    if request.method == 'POST':
        run.batch_run_code = request.POST.get('batch_run_code', run.batch_run_code)
        run.program_type = request.POST.get('program_type', run.program_type)
        cu_id = request.POST.get('cu')
        if cu_id:
            run.cu = ConstituentUniversity.objects.get(id=cu_id)
        run.training_dates = request.POST.get('training_dates', run.training_dates)
        run.venue = request.POST.get('venue', '')
        run.card_badge = request.POST.get('card_badge', '')
        run.image_url = request.POST.get('image_url', '')
        run.popup_caption = request.POST.get('popup_caption', '')
        run.resource_persons = request.POST.get('resource_persons', '')
        run.actual_participants = int(request.POST.get('actual_participants') or 0)
        
        if 'banner_image' in request.FILES:
            run.banner_image = request.FILES['banner_image']

        run.save()
        messages.success(request, f"Schedule Card '{run.batch_run_code}' successfully updated.")
        return redirect('cms_schedule_cards_list')

    return render(request, 'cms/schedule_card_form.html', {
        'run': run,
        'cus': cus,
    })

# --- EDITORIAL STORIES MANAGEMENT ---

@superuser_required
def articles_list(request):
    articles = EditorialArticle.objects.all().order_by('order')
    return render(request, 'cms/articles_list.html', {'articles': articles})

@superuser_required
def article_create(request):
    if request.method == 'POST':
        order_val = int(request.POST.get('order') or 1)
        article = EditorialArticle.objects.create(
            title=request.POST.get('title'),
            subtitle=request.POST.get('subtitle', ''),
            kicker=request.POST.get('kicker', 'FEATURE REPORT'),
            section_category=request.POST.get('section_category', 'FEATURE'),
            image_url=request.POST.get('image_url', ''),
            image_caption=request.POST.get('image_caption', ''),
            figure_label=request.POST.get('figure_label', 'Figure 1'),
            lead_paragraph=request.POST.get('lead_paragraph', ''),
            body_content=request.POST.get('body_content', ''),
            sidebar_title=request.POST.get('sidebar_title', ''),
            sidebar_content=request.POST.get('sidebar_content', ''),
            order=order_val,
            is_published=request.POST.get('is_published') == 'on',
            created_by=request.user
        )
        messages.success(request, f"Article '{article.title}' successfully published to landing page.")
        return redirect('cms_articles_list')

    return render(request, 'cms/article_form.html', {})

@superuser_required
def article_edit(request, article_id):
    article = get_object_or_404(EditorialArticle, id=article_id)
    if request.method == 'POST':
        article.title = request.POST.get('title')
        article.subtitle = request.POST.get('subtitle', '')
        article.kicker = request.POST.get('kicker', 'FEATURE REPORT')
        article.section_category = request.POST.get('section_category', 'FEATURE')
        article.image_url = request.POST.get('image_url', '')
        article.image_caption = request.POST.get('image_caption', '')
        article.figure_label = request.POST.get('figure_label', 'Figure 1')
        article.lead_paragraph = request.POST.get('lead_paragraph', '')
        article.body_content = request.POST.get('body_content', '')
        article.sidebar_title = request.POST.get('sidebar_title', '')
        article.sidebar_content = request.POST.get('sidebar_content', '')
        article.order = int(request.POST.get('order') or 1)
        article.is_published = request.POST.get('is_published') == 'on'
        article.save()
        messages.success(request, f"Article '{article.title}' updated successfully.")
        return redirect('cms_articles_list')

    return render(request, 'cms/article_form.html', {'article': article})

# --- PAGE COMPONENTS MANAGEMENT ---

@superuser_required
def components_list(request):
    components = PageComponent.objects.all().order_by('order')
    return render(request, 'cms/components_list.html', {'components': components})

@superuser_required
def component_create(request):
    if request.method == 'POST':
        comp = PageComponent.objects.create(
            title=request.POST.get('title'),
            component_type=request.POST.get('component_type'),
            subtitle=request.POST.get('subtitle', ''),
            content=request.POST.get('content', ''),
            meta_info=request.POST.get('meta_info', ''),
            order=int(request.POST.get('order') or 1),
            is_active=request.POST.get('is_active') == 'on'
        )
        messages.success(request, f"Component '{comp.title}' added to site.")
        return redirect('cms_components_list')

    return render(request, 'cms/component_form.html', {})

@superuser_required
def component_edit(request, comp_id):
    comp = get_object_or_404(PageComponent, id=comp_id)
    if request.method == 'POST':
        comp.title = request.POST.get('title')
        comp.component_type = request.POST.get('component_type')
        comp.subtitle = request.POST.get('subtitle', '')
        comp.content = request.POST.get('content', '')
        comp.meta_info = request.POST.get('meta_info', '')
        comp.order = int(request.POST.get('order') or 1)
        comp.is_active = request.POST.get('is_active') == 'on'
        comp.save()
        messages.success(request, f"Component '{comp.title}' updated.")
        return redirect('cms_components_list')

    return render(request, 'cms/component_form.html', {'comp': comp})

# --- SITE SETTINGS ---

@superuser_required
def site_settings_edit(request):
    setting = SiteSetting.objects.first()
    if not setting:
        setting = SiteSetting.objects.create()

    if request.method == 'POST':
        setting.site_title = request.POST.get('site_title')
        setting.tagline = request.POST.get('tagline')
        setting.lead_office = request.POST.get('lead_office')
        setting.contact_phone = request.POST.get('contact_phone')
        setting.contact_email = request.POST.get('contact_email')
        setting.save()
        messages.success(request, "Masthead settings updated.")
        return redirect('cms_dashboard')

    return render(request, 'cms/site_settings_form.html', {'setting': setting})
