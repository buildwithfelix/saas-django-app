from django.urls import path
from .views import predict_loan_view, dashboard_applications, RegisterView, CustomAuthToken
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    # POST /api/predict/
    path("predict/", predict_loan_view, name="predict"),

    # User Registration Endpoint (Class-Based View)
    path("register/", RegisterView.as_view(), name="register"),

    # DRF Token Authentication Endpoint
    # path("api-token-auth/", CustomAuthToken.as_view(), name="api-token-auth"),

    # GET /api/admin/dashboard-applications/
    path("admin/dashboard-applications/", dashboard_applications, name="dashboard_applications")
]


