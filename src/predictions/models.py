from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

# Create your models here.
class LoanApplication(models.Model):
    # Field choice tuples for categorical inputs
    GENDER_CHOICES = (
        ('female', 'Female'),
        ('male', 'Male'),
    )

    EDUCATION_CHOICES = (
        ('Associate', 'Associate Degree'),
        ('Bachelor', 'Bachelor Degree'),
        ('Doctorate', 'Doctorate'),
        ('High School', 'High School'),
        ('Master', 'Master Degree'),
    )

    HOME_OWNERSHIP_CHOICES = (
        ('MORTGAGE', 'Mortgage'),
        ('OTHER', 'Other'),
        ('OWN', 'Own'),
        ('RENT', 'Rent'),
    )

    LOAN_INTENT_CHOICES = (
        ('DEBTCONSOLIDATION', 'Debt Consolidation'),
        ('EDUCATION', 'Education'),
        ('HOMEIMPROVEMENT', 'Home Improvement'),
        ('MEDICAL', 'Medical'),
        ('PERSONAL', 'Personal'),
        ('VENTURE', 'Venture'),
    )

    DEFAULT_CHOICES = (('No', 'No'), ('Yes', 'Yes'))
    STATUS_CHOICES = (('Approved', 'Approved'), ('Rejected', 'Rejected'))

    # Optional relationship to logged-in Django User
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    # Applicant Financial & Demographic Inputs
    person_age = models.IntegerField()
    person_income = models.IntegerField()
    person_emp_exp = models.IntegerField()
    loan_amnt = models.IntegerField()
    loan_int_rate = models.FloatField()
    loan_percent_income = models.FloatField()
    cb_person_cred_hist_length = models.IntegerField()
    credit_score = models.IntegerField()

    person_gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    person_education = models.CharField(max_length=20, choices=EDUCATION_CHOICES)
    person_home_ownership = models.CharField(max_length=20, choices=HOME_OWNERSHIP_CHOICES)
    loan_intent = models.CharField(max_length=30, choices=LOAN_INTENT_CHOICES)
    previous_loan_defaults_on_file = models.CharField(max_length=5, choices=DEFAULT_CHOICES)

    # Machine Learning Prediction Outputs
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    approval_probability = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        username = self.user.username if self.user else "Anonymous"
        return f"{username} - {self.loan_intent} (${self.loan_amnt}) - {self.status}"
