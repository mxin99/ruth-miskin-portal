from django.http import HttpResponse
from django.shortcuts import render


# Create your views here.
def list_view(request):
    return HttpResponse("List of schools")
