from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from rest_framework.response import Response

from .serializers import LoanApplicationSerializer
from .services import predict_loan

@api_view(["POST"])
@authentication_classes([])
def predict(request):
    serializer = LoanApplicationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    result = predict_loan(serializer.validated_data)
    return Response(result)

