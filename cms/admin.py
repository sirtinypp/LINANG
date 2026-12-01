from django.contrib import admin
from .models import SiteSetting, EditorialArticle, PageComponent, ResourceDocument

@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ('site_title', 'lead_office', 'updated_at')

@admin.register(EditorialArticle)
class EditorialArticleAdmin(admin.ModelAdmin):
    list_display = ('order', 'title', 'section_category', 'figure_label', 'is_published', 'created_at')
    list_filter = ('section_category', 'is_published')
    search_fields = ('title', 'subtitle', 'body_content')
    prepopulated_fields = {'slug': ('title',)}

@admin.register(PageComponent)
class PageComponentAdmin(admin.ModelAdmin):
    list_display = ('order', 'title', 'component_type', 'is_active')
    list_filter = ('component_type', 'is_active')
    search_fields = ('title', 'content')

@admin.register(ResourceDocument)
class ResourceDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'program_tier', 'is_public', 'created_at')
    list_filter = ('category', 'program_tier', 'is_public')
    search_fields = ('title', 'description')
