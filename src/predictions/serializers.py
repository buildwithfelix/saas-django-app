# Validates the loan-application JSON received by the prediction API

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import LoanApplication
class LoanApplicationSerializer(serializers.Serializer):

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

    # Field Declarations with Strict Range Bounds
    person_age = serializers.IntegerField(min_value=18, max_value=100)
    person_gender = serializers.ChoiceField(choices=GENDER_CHOICES)
    person_education = serializers.ChoiceField(choices=EDUCATION_CHOICES)

    # Financial fields: DecimalField prevents floating-point inaccuracies 
    person_income = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)
    person_emp_exp = serializers.IntegerField(min_value=0)
    person_home_ownership = serializers.ChoiceField(choices=HOME_OWNERSHIP_CHOICES)

    loan_amnt = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)
    loan_intent = serializers.ChoiceField(choices=LOAN_INTENT_CHOICES)
    loan_int_rate = serializers.DecimalField(max_digits=5, decimal_places=2, min_value=0, max_value=100)
    loan_percent_income = serializers.DecimalField(max_digits=3, decimal_places=2, min_value=0, max_value=1)

    cb_person_cred_hist_length = serializers.DecimalField(max_digits=4, decimal_places=1, min_value=0)
    credit_score = serializers.IntegerField(min_value=300, max_value=850)


    # Categorical field for defaults on file - ML model expects 'Yes' / 'No' strings
    previous_loan_defaults_on_file = serializers.ChoiceField(choices=[('No', 'No'), ('Yes', 'Yes')])

    # DRF Object-Level Validation: Cross-field sanity checks for the ML model
    def validate(self, data):
        """
        Cross-field validation to protect the ML model from nonsensical input data.
        """
        age = data.get('person_age')
        emp_exp = data.get('person_emp_exp')

        # Logical check: Employment experience cannot exceed age minus working start age
        if emp_exp and age and emp_exp > (age - 18):
            raise serializers.ValidationError({
                "person_emp_exp": "Years of employment experience is unrealistically high for the given age. "
            })

        return data

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        extra_kwargs = {
            'password': {'write_only': True, 'required': True},
            'email': {'required': True}
        }

    def create(self, validated_data):
        # Use create_user to properly hash the raw password string before saving
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user

class LoanApplicationOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanApplication
        fields = '__all__' # Expose input fields and prediction