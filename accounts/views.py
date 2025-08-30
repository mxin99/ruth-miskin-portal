from django.db import IntegrityError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib import messages
from django.contrib.auth import login
from accounts.forms import RegistrationForm
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from schools.models import Schools

# Create your views here.
# Get and post request handling


class RegistrationView(CreateView):
    form_class = RegistrationForm
    template_name = "accounts/register.html"
    #  after registration successful redirect to welcome page
    success_url = reverse_lazy("home:welcome")

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            # Automatically log in the user after successful registration
            login(self.request, self.object)
            return response
        except IntegrityError:
            messages.error(
                self.request,
                "A user with this username already exists. Please choose a different username.",
            )
            return redirect("accounts:register")  # Adjust URL name as needed


@require_GET
def school_search(request):
    query = request.GET.get("q", "")
    page = int(request.GET.get("page", 1))
    page_size = 10
    offset = (page - 1) * page_size

    if query:
        schools_qs = Schools.objects.filter(
            establishment_status="Open", establishment_name__icontains=query
        )
        total_count = schools_qs.count()
        schools = schools_qs[offset : offset + page_size]
        results = [
            {"id": school.id, "text": school.establishment_name} for school in schools
        ]
        has_more = (offset + page_size) < total_count
    else:
        # Return paginated open schools when no query
        schools_qs = Schools.objects.filter(establishment_status="Open").order_by(
            "establishment_name"
        )
        total_count = schools_qs.count()
        schools = schools_qs[offset : offset + page_size]
        results = [
            {"id": school.id, "text": school.establishment_name} for school in schools
        ]
        has_more = (offset + page_size) < total_count

    return JsonResponse({"results": results, "pagination": {"more": has_more}})
