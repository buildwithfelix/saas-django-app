from django.urls import reverse
from rest_framework import status
from rest_framework.test import APISimpleTestCase, APITestCase
from predictions.serializers import LoanApplicationSerializer

class LoanApplicationSerializerTests(APISimpleTestCase):
    def setUp(self):
        """Define a baseline valid payload for the Happy Path."""
        self.valid_payload = {
            "person_age": 30, 
            "person_gender": "female", 
            "person_education": "Bachelor", 
            "person_income": 60000.00, 
            "person_emp_exp": 5, 
            "person_home_ownership": "RENT", 
            "loan_amnt": 10000.00, 
            "loan_intent": "PERSONAL", 
            "loan_int_rate": 10.50, 
            "loan_percent_income": 0.17, 
            "cb_person_cred_hist_length": 6.0, 
            "credit_score": 720, 
            "previous_loan_defaults_on_file": "No",
        }

    def test_happy_path_validation(self):
        """Happy Path: Valid JSON payload passes validation."""
        serializer = LoanApplicationSerializer(data=self.valid_payload)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data["person_age"], 30)

    def test_edge_case_age_under_minimum(self):
        """Edge Case: Age under 18 triggers validation error."""
        invalid_payload = self.valid_payload.copy()
        invalid_payload["person_age"] = 16

        serializer = LoanApplicationSerializer(data=invalid_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("person_age", serializer.errors)

    def test_edge_case_credit_score_out_of_bounds(self):
        """Edge Case: Credit score above 850 is rejected."""
        invalid_payload = self.valid_payload.copy()
        invalid_payload["credit_score"] = 900

        serializer = LoanApplicationSerializer(data=invalid_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("credit_score", serializer.errors)

    def test_cross_field_experience_exceeds_age_capacity(self):
        """Cross-Field Error: Work experience exceeding age logic raises validation errors."""
        invalid_payload = self.valid_payload.copy()
        invalid_payload["person_age"] = 20
        invalid_payload["person_emp_exp"] = 15

        serializer = LoanApplicationSerializer(data=invalid_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("person_emp_exp", serializer.errors)

#2. Endpoint Integration Tests (APITestCase)

class LoanPredictionAPITests(APITestCase):
    def setUp(self):
        """Set up target endpoint URL and baseline JSON payload."""
        try:
            self.url = reverse("predict")
        except Exception:
            self.url = "/api/predict/"

        self.valid_payload = {
            "person_age": 30, 
            "person_gender": "female", 
            "person_education": "Bachelor", 
            "person_income": 60000.00, 
            "person_emp_exp": 5, 
            "person_home_ownership": "RENT", 
            "loan_amnt": 10000.00, 
            "loan_intent": "PERSONAL", 
            "loan_int_rate": 10.50, 
            "loan_percent_income": 0.17, 
            "cb_person_cred_hist_length": 6.0, 
            "credit_score": 720, 
            "previous_loan_defaults_on_file": "No",
        }

    def test_predict_endpoint_success(self):
        """Verify POST request with valid data returns 200 OK and prediction status."""
        response = self.client.post(self.url, self.valid_payload, format="json")

        # Assert HTTP 200 OK status
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that response data contains the exact dictionary key fields expected from ML prediction view
        self.assertIn("prediction", response.data)
        self.assertIn("approved", response.data)
        self.assertIn("probability", response.data)

        # Assert correct data types for the payload
        self.assertIsInstance(response.data["prediction"], int)
        self.assertIsInstance(response.data["approved"], bool)
        self.assertIsInstance(response.data["probability"], float)

    def test_predict_endpoint_invalid_data_returns_400(self):
        """Verify POST request with invalid age returns 400 Bad Request"""
        invalid_payload = self.valid_payload.copy()
        invalid_payload["person_age"] = 12

        response = self.client.post(self.url, invalid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("person_age", response.data)

    def test_predict_endpoint_missing_fields_returns_400(self):
        """Verify POST request missing required fields is rejected with 400 Bad Request."""
        incomplete_payload = {"person_age": 30}

        response = self.client.post(self.url, incomplete_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_predict_endpoint_disallows_get_method(self):
        """Verify sending a GET request returns 405 Method Not Allowed."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)