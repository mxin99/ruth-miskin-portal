from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def welcome_view(request):
    """
    Welcome view for authenticated users.
    """
    return render(request, "home/welcome_page.html", {"account": request.user})
