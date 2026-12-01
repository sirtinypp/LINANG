from django.contrib import admin
from .models import ConstituentUniversity, UserProfile, ProgramRun, Participant

@admin.register(ConstituentUniversity)
class ConstituentUniversityAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'region', 'focal_person', 'contact_email')
    search_fields = ('code', 'name', 'region')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'cu', 'designation')
    list_filter = ('role', 'cu')
    search_fields = ('user__username', 'user__email', 'designation')

@admin.register(ProgramRun)
class ProgramRunAdmin(admin.ModelAdmin):
    list_display = ('batch_run_code', 'cu', 'program_type', 'training_dates', 'actual_participants', 'status')
    list_filter = ('program_type', 'cu', 'status')
    search_fields = ('batch_run_code', 'venue', 'resource_persons')

@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'cu', 'program_run', 'position', 'employment_status', 'completed')
    list_filter = ('cu', 'employment_status', 'sex', 'completed')
    search_fields = ('last_name', 'first_name', 'email', 'office_unit')
