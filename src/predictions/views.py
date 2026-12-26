import logging
from django.shortcuts import render
from django.contrib.auth.models import User
from rest_framework import status, generics
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token

from .serializers import LoanApplicationSerializer, RegisterSerializer, LoanApplicationOutputSerializer
from .services import predict_loan
from .models import LoanApplication

# Module-level logger
logger = logging.getLogger(__name__)

# Loan Application Prediction Endpoint (Requires Token Auth)
# @api_view(["POST"])
# @authentication_classes([TokenAuthentication])
# @permission_classes([IsAuthenticated])
# def predict_loan_approval(request):
#     # 1. Pass request JSON to serializer
#     serializer = LoanApplicationSerializer(data=request.data)

#     # 2. Validate input payload (automatically returns HTTP 400 if invalid, if any field fails)
#     serializer.is_valid(raise_exception=True)

    
#     # 3. Access cleaned, validated data
#     result = predict_loan(serializer.validated_data)
#     return Response(result, status=status.HTTP_200_OK)


# User Registration Endpoint (Class-Based Generic View)
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


# Costom Authentication Token View (DRF ObtainAuthToken Subclass)
class CustomAuthToken(ObtainAuthToken):
    """
    Subclasses DRF's ObtainAuthToken to validate credentials and return  the token alongside user role flags(is_staff, is_superuser).
    """
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username,
            'is_staff': user.is_staff, 
            'is_superuser': user.is_superuser,
        }, status=status.HTTP_200_OK)

# Loan Applications & Prediction Endpoints
@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([AllowAny])
def predict_loan_view(request):
    """
        Validates input features using LoanApplicationSerializer, invokes ML inference from services.py, 
        persists the applicant input + prediction outputs into the database, and returns the output.
    """
    # Inputs Validation via serializer
    # Calling is_valid(raise_exception=True) automatically validates fields and returns 
    # a structured HTTp 400 Bad Request JSON response if any fields fail validation
    serializer = LoanApplicationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    validated_data = serializer.validated_data


    try:
        # Delegate prediction & preprocessing to services.py
        result = predict_loan(validated_data)

        # Extract values returned by predict_loan(data)
        is_approved = result["approved"]      # True or False
        probability = result["probability"]    # Float (e.g. 0.8421)
        status_label = "Approved" if is_approved else "Rejected"

        # Handle User Identity via TokenAuthentication
        # TokenAuthentication populates request.user if a valid token header is present
        user_instance = request.user if request.user.is_authenticated else None

        # Save record to Database
        application = LoanApplication.objects.create(
            user=user_instance,
            person_age=validated_data['person_age'],
            person_income=validated_data['person_income'],
            person_emp_exp = validated_data['person_emp_exp'],
            loan_amnt = validated_data['loan_amnt'],
            loan_int_rate = validated_data['loan_int_rate'],
            loan_percent_income=validated_data['loan_percent_income'], 
            cb_person_cred_hist_length=validated_data['cb_person_cred_hist_length'],
            credit_score=validated_data['credit_score'], 
            person_gender=validated_data['person_gender'], 
            person_education=validated_data['person_education'], 
            person_home_ownership=validated_data['person_home_ownership'], 
            loan_intent=validated_data['loan_intent'],
            previous_loan_defaults_on_file=validated_data['previous_loan_defaults_on_file'],
            status=status_label,
            approval_probability=probability
        )

        # Return the response to the client
        return Response({
            "id": application.id,
            "status": status_label,
            "approved": is_approved,
            "probability": probability,
        },  status=status.HTTP_200_OK)

    except Exception as exc:
        # Log stack trace for server monitoring while returning a generic 500 error response to the client
        logger.exception("An unexpected error occurred during loan prediction: %s", exc)
        return Response(
            {"detail": "An unexpected server error occurred while processing your loan application."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAdminUser])
def dashboard_applications(request):
    """
        Retrieves all stored loan applications for the financial institution dashboard,
        Allows risk managers to inspect both qualified (Approved) and non-qualified (Rejected) applicants.
    """

    all_applications = LoanApplication.objects.all().order_by('-created_at')
    serializer = LoanApplicationOutputSerializer(all_applications, many=True)

    return Response({
        "total_count": all_applications.count(),
        "approved_count": all_applications.filter(status="Approved").count(),
        "rejected_count": all_applications.filter(status="Rejected").count(),
        "applications": serializer.data
    }, status=status.HTTP_200_OK)