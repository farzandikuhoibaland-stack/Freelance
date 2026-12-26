from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ServiceForm
from .models import Service


def service_detail(request, pk):
    service = get_object_or_404(Service.objects.select_related('category', 'freelancer'), pk=pk)
    service.views += 1
    service.save(update_fields=['views'])

    return render(request, 'services/service_detail.html', {'service': service})


@login_required
def service_create(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save(commit=False)
            service.freelancer = request.user
            service.save()
            return redirect('service-detail', service.pk)
    else:
        form = ServiceForm()

    return render(request, 'services/form.html', {'form': form})
