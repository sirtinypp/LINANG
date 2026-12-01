from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


class SiteSetting(models.Model):
    site_title = models.CharField(max_length=200, default="THE LINANG PORTAL")
    tagline = models.CharField(max_length=300, default="Mga Serye ng Pagsasanay para sa Pagpapaunlad ng Paglilingkod sa Pamantasan at Bayan")
    lead_office = models.CharField(max_length=255, default="University of the Philippines - Office of the Vice President for Administration (OVPA)")
    contact_phone = models.CharField(max_length=150, default="(+632) 8981-8500 local 2525 or 2526")
    contact_email = models.CharField(max_length=150, default="linang.ovpa@up.edu.ph or ovpa@up.edu.ph")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.site_title


class EditorialArticle(models.Model):
    SECTION_CHOICES = [
        ('FEATURE', 'Lead Feature Story'),
        ('EXPANSION', 'Program Expansion & Cascading'),
        ('TRAINERS', 'Trainers & Capacity Building'),
        ('ESSAY', 'Commentary & Reflection'),
        ('MILESTONE', 'Milestone & Event Report'),
    ]

    title = models.CharField(max_length=300, help_text="Headline of the story")
    slug = models.SlugField(max_length=300, unique=True, blank=True)
    subtitle = models.TextField(blank=True, help_text="Deck or summary subtitle directly beneath headline")
    section_category = models.CharField(max_length=50, choices=SECTION_CHOICES, default='FEATURE')
    kicker = models.CharField(max_length=120, blank=True, default="FEATURE REPORT", help_text="Small uppercase label above headline (e.g. 2024 PROGRAM RUNS)")
    
    # Image & Caption
    featured_image = models.ImageField(upload_to='editorial/', blank=True, null=True)
    image_url = models.CharField(max_length=500, blank=True, help_text="Image path or static URL e.g. /static/img/pdf/page_2__X67.png")
    image_caption = models.TextField(blank=True, help_text="Caption text displayed directly below the figure")
    figure_label = models.CharField(max_length=50, blank=True, default="Figure 1", help_text="e.g. Figure 1, Figure 2")
    
    # Content Body
    lead_paragraph = models.TextField(blank=True, help_text="First opening paragraph (styled with editorial drop-cap)")
    body_content = models.TextField(help_text="Full editorial body paragraphs")
    
    # Sidebar Highlights
    sidebar_title = models.CharField(max_length=150, blank=True, default="Key Rollout Milestones")
    sidebar_content = models.TextField(blank=True, help_text="HTML or Markdown for side notes / batch summaries")
    
    # Publication Meta
    order = models.PositiveIntegerField(default=1, help_text="Display order on the editorial page")
    is_published = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-id']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:280]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.order}] {self.title}"


class PageComponent(models.Model):
    """
    Allows superusers to toggle, reorder, and edit arbitrary components 
    on the site (e.g. Announcement Ticker, Quote Callouts, Statistics Strip, PDF Downloads)
    """
    COMPONENT_TYPES = [
        ('ANNOUNCEMENT_STRIP', 'Announcement / Alert Ticker'),
        ('QUOTE_CALLOUT', 'Pull Quote / Voice of the Civil Service'),
        ('METRIC_STRIP', 'By-The-Numbers Impact Strip'),
        ('DOWNLOAD_BLOCK', 'PDF / Syllabus Download Section'),
        ('HTML_BLOCK', 'Custom HTML Component'),
    ]

    title = models.CharField(max_length=200)
    component_type = models.CharField(max_length=50, choices=COMPONENT_TYPES, default='QUOTE_CALLOUT')
    subtitle = models.CharField(max_length=300, blank=True)
    content = models.TextField(blank=True, help_text="Content, quote text, or HTML block")
    meta_info = models.CharField(max_length=200, blank=True, help_text="Author, source attribution, or statistic label")
    order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"[{self.get_component_type_display()}] {self.title}"


class ResourceDocument(models.Model):
    CATEGORY_CHOICES = [
        ('Syllabus', 'Training Syllabus & Modules'),
        ('Presentation', 'Presentations & Slides'),
        ('Form', 'Forms & Evaluation Templates'),
        ('Report', 'Accomplishment Reports'),
        ('Memo', 'Guidelines & Memoranda'),
    ]

    title = models.CharField(max_length=250)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Syllabus')
    description = models.TextField(blank=True)
    external_link = models.URLField(blank=True, help_text="Google Drive or direct download URL")
    file_upload = models.FileField(upload_to='resources/', blank=True, null=True)
    program_tier = models.CharField(max_length=50, default="All", choices=[
        ('All', 'All Programs'),
        ('LINANG 1.0', 'LINANG 1.0'),
        ('LINANG 1.1', 'LINANG 1.1 Cascading'),
        ('LINANG 2.0', 'LINANG 2.0 Certified Trainers'),
    ])
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category', 'title']

    def __str__(self):
        return f"[{self.category}] {self.title}"
