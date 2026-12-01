from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ConstituentUniversity(models.Model):
    code = models.CharField(max_length=20, unique=True, help_text="e.g. UPD, UPLB, UPM, UPV, UPMIN, UPB, UPC, UPOU, UPPGH, UPSA")
    name = models.CharField(max_length=150, help_text="Full CU Name, e.g. University of the Philippines Diliman")
    short_name = models.CharField(max_length=50, blank=True)
    region = models.CharField(max_length=100, blank=True)
    focal_person = models.CharField(max_length=150, blank=True)
    contact_email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Constituent University"
        verbose_name_plural = "Constituent Universities"
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('SUPERUSER', 'Superuser / System Admin'),
        ('CU_ADMIN', 'CU Admin (Constituent University)'),
        ('ADMIN_STAFF', 'Admin Staff / Contributor'),
        ('VIEWER', 'Viewer / Executive'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='ADMIN_STAFF')
    cu = models.ForeignKey(ConstituentUniversity, on_delete=models.SET_NULL, null=True, blank=True,
                           help_text="Designated CU. Superusers leave blank to access all CUs.")
    designation = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=30, blank=True)

    def __str__(self):
        cu_name = self.cu.code if self.cu else "All CUs"
        return f"{self.user.username} ({self.get_role_display()} - {cu_name})"

    @property
    def is_super(self):
        return self.role == 'SUPERUSER' or self.user.is_superuser

    @property
    def is_cu_admin(self):
        return self.role == 'CU_ADMIN'


class ProgramRun(models.Model):
    PROGRAM_CHOICES = [
        ('LINANG 1.0', 'LINANG 1.0 Original'),
        ('LINANG 1.1', 'LINANG 1.1 Cascading'),
        ('LINANG 2.0', 'LINANG 2.0 Certified Trainers'),
    ]

    program_type = models.CharField(max_length=20, choices=PROGRAM_CHOICES, default='LINANG 1.1')
    batch_run_code = models.CharField(max_length=100, help_text="e.g. UPSA-B1-C2, UPD-B1-C3, UP Mindanao B3-C9")
    cu = models.ForeignKey(ConstituentUniversity, on_delete=models.CASCADE, related_name='runs')
    training_dates = models.CharField(max_length=200, help_text="e.g. 14, 15, 16, 22, 27 Aug 2024")
    venue = models.CharField(max_length=255, blank=True)
    resource_persons = models.TextField(blank=True, help_text="Trainers / Speakers")
    coordinators_facilitators = models.TextField(blank=True, help_text="Support staff / Facilitators")
    target_participants = models.PositiveIntegerField(default=40)
    actual_participants = models.PositiveIntegerField(default=0)
    efficiency_rating = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, help_text="out of 5.0")
    satisfaction_rating = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, help_text="out of 5.0")
    program_rating = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, help_text="out of 5.0")
    budget_allocated = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    budget_utilized = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=30, choices=[('Completed', 'Completed'), ('In Progress', 'In Progress'), ('Scheduled', 'Scheduled')], default='Completed')
    # Schedule Card Visuals & Modal Content (CMS Editable)
    banner_image = models.ImageField(upload_to='schedule_cards/', blank=True, null=True, help_text="Uploaded card banner image")
    image_url = models.CharField(max_length=500, blank=True, help_text="Static image path or external URL if not uploaded")
    card_badge = models.CharField(max_length=100, blank=True, help_text="e.g. Flagship Campus, Pilot Inaugural Run, 63 Certified Trainers")
    popup_caption = models.TextField(blank=True, help_text="Full unsummarized narrative documentation and recap for the modal pop-up")

    training_hours = models.PositiveIntegerField(default=24, help_text="Total training hours (e.g. 24 or 36 hrs)")
    delivery_mode = models.CharField(max_length=50, default="Face-to-Face", choices=[
        ('Face-to-Face', 'Face-to-Face'),
        ('Blended / Hybrid', 'Blended / Hybrid'),
        ('Online Synchronous', 'Online Synchronous'),
    ])

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def completion_rate(self):
        if self.target_participants > 0:
            return round((self.actual_participants / self.target_participants) * 100, 1)
        return 0.0

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f"{self.batch_run_code} ({self.cu.code}) - {self.program_type}"


class Participant(models.Model):
    cu = models.ForeignKey(ConstituentUniversity, on_delete=models.CASCADE, related_name='participants')
    program_run = models.ForeignKey(ProgramRun, on_delete=models.SET_NULL, null=True, blank=True, related_name='participants')
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    office_unit = models.CharField(max_length=200, blank=True)
    sex = models.CharField(max_length=20, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], blank=True)
    position = models.CharField(max_length=150, blank=True)
    position_type = models.CharField(max_length=100, blank=True, help_text="e.g. Administrative Staff, REPS, Faculty")
    employment_status = models.CharField(max_length=100, blank=True, help_text="Permanent, Coterminous, UP Contractual, COS/JO")
    salary_grade = models.CharField(max_length=50, blank=True)
    length_of_service = models.CharField(max_length=50, blank=True)
    highest_education = models.CharField(max_length=100, blank=True)
    attended_all_days = models.BooleanField(default=True)
    completed = models.BooleanField(default=True)
    pretest_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    posttest_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    certificate_issued = models.BooleanField(default=True)

    # LINANG 2.0 Certified Trainer Track (Replaces Sheet 11: L2.0 Certified Trainers)
    is_certified_trainer = models.BooleanField(default=False, help_text="True if certified under LINANG 2.0 TOT")
    trainer_track = models.CharField(max_length=100, blank=True, choices=[
        ('ROSES', 'ROSES - Relationship Operations & Sensitivity'),
        ('WAVES', 'WAVES - Work Attitude & Value Enhancement'),
        ('CSW', 'CSW - Completed Staff Work'),
    ], help_text="Certified specialization track")
    certification_batch = models.CharField(max_length=50, blank=True, help_text="e.g. Batch 1 (June 2025) or Batch 2 (April 2026)")

    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def full_name(self):
        mi = f" {self.middle_name[0]}." if self.middle_name else ""
        return f"{self.first_name}{mi} {self.last_name}"

    @property
    def score_delta(self):
        if self.posttest_score is not None and self.pretest_score is not None:
            return round(self.posttest_score - self.pretest_score, 1)
        return None

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name}, {self.first_name} ({self.cu.code})"


class ParticipantFeedback(models.Model):
    MODULE_CHOICES = [
        ('ROSES', 'ROSES (Prof. Richard Javier)'),
        ('WAVES', 'WAVES (Dr. Tiffany Adelaine Tan)'),
        ('CSW', 'CSW (PDA Pepito Dizon)'),
        ('OVERALL', 'Overall LINANG Program Experience'),
    ]

    cu = models.ForeignKey(ConstituentUniversity, on_delete=models.CASCADE, related_name='feedbacks')
    program_run = models.ForeignKey(ProgramRun, on_delete=models.CASCADE, related_name='feedbacks')
    participant_name = models.CharField(max_length=150, blank=True, help_text="Anonymous if blank")
    module_track = models.CharField(max_length=50, choices=MODULE_CHOICES, default='OVERALL')
    key_takeaway = models.TextField(help_text="Key learning takeaway from the session")
    comments_suggestions = models.TextField(blank=True, help_text="Suggestions for future runs")
    rating = models.DecimalField(max_digits=4, decimal_places=2, default=5.0, help_text="Rating out of 5.0")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f"[{self.module_track}] {self.cu.code} - {self.key_takeaway[:40]}..."


class ExpenseItem(models.Model):
    EXPENSE_CLASS_CHOICES = [
        ('TRAVEL', 'Travel, Transportation & Airfare'),
        ('MEALS_VENUE', 'Meals, Accommodation & Venue'),
        ('HONORARIA', 'Honoraria & Professional Fees'),
        ('SUPPLIES', 'Training Supplies & Learning Materials'),
        ('CONTINGENCY', 'Contingency & Administrative Operational Costs'),
    ]

    STATUS_CHOICES = [
        ('LIQUIDATED', 'Liquidated'),
        ('PENDING_LIQUIDATION', 'Pending Liquidation'),
        ('ADVANCED', 'Cash Advance Released'),
    ]

    cu = models.ForeignKey(ConstituentUniversity, on_delete=models.CASCADE, related_name='expenses')
    program_run = models.ForeignKey(ProgramRun, on_delete=models.CASCADE, related_name='expenses')
    particulars = models.CharField(max_length=255, help_text="e.g. Cebu Pacific Airfare for 5 Speakers, Catering Day 1-5")
    expense_class = models.CharField(max_length=50, choices=EXPENSE_CLASS_CHOICES, default='MEALS_VENUE')
    payee_supplier = models.CharField(max_length=200, blank=True, help_text="Payee, airline, hotel, or supplier")
    amount_allocated = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    amount_actual = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='LIQUIDATED')
    disbursement_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-disbursement_date', '-id']

    @property
    def variance(self):
        return round(self.amount_allocated - self.amount_actual, 2)

    def __str__(self):
        return f"{self.particulars} ({self.cu.code}) - ₱{self.amount_actual:,.2f}"


class LogisticsItem(models.Model):
    CATEGORY_CHOICES = [
        ('CERTIFICATES', 'Certificates & Certificate Holders'),
        ('KITS', 'Participant Training Kits & Tote Bags'),
        ('STATIONERY', 'Notebooks, Manila Paper & Whiteboards'),
        ('HARDWARE', 'Sintraboards & Presentation Gear'),
    ]

    item_name = models.CharField(max_length=150, help_text="e.g. LINANG Tote Bag, Certificate Holder, Sintraboard")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='KITS')
    quantity_ordered = models.PositiveIntegerField(default=0)
    quantity_allocated = models.PositiveIntegerField(default=0)
    quantity_in_stock = models.PositiveIntegerField(default=0)
    supplier = models.CharField(max_length=200, blank=True)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    storage_location = models.CharField(max_length=150, default="UP OVPA Central Stockroom")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'item_name']

    def __str__(self):
        return f"{self.item_name} ({self.quantity_in_stock} in stock)"
