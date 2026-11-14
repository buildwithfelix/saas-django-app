from rest_framework import serializers

class LoanApplicationSerializer(serializers.Serializer):
    person_age = serializers.IntegerField(min_value=18, max_value=100)
    person_gender = serializers.ChoiceField(choices=["female", "male"])
    person_education = serializers.ChoiceField(
        choices=["Associate", "Bachelor", "Doctorate", "High School", "Master"]
    )
    person_income = serializers.FloatField(min_value=0)
    person_emp_exp = serializers.IntegerField(min_value=0)
    person_home_ownership = serializers.ChoiceField(
        choices=["MORTGAGE", "OTHER", "OWN", "RENT"]
    )
    loan_amnt = serializers.FloatField(min_value=0)
    loan_intent = serializers.ChoiceField(
        choices=[
            "DEBTCONSOLIDATION", "EDUCATION", "HOMEIMPROVEMENT", "MEDICAL", "PERSONAL", "VENTURE",
        ]
    )
    loan_int_rate = serializers.FloatField(min_value=0, max_value=100)
    loan_percent_income = serializers.FloatField(min_value=0, max_value=1)
    cb_person_cred_hist_length = serializers.FloatField(min_value=0)
    credit_score = serializers.IntegerField(min_value=300, max_value=850)
    previous_loan_defaults_on_file = serializers.ChoiceField(choices=["No", "Yes"])