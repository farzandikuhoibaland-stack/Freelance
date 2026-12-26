from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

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


@login_required
def service_update(request, pk):
    service = get_object_or_404(Service, pk=pk, freelancer=request.user)

    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            return redirect('service-detail', pk)
    else:
        form = ServiceForm(instance=service)

    return render(request, 'services/form.html', {'form': form})


@login_required
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk, freelancer=request.user)

    if request.method == 'POST':
        service.delete()
        return redirect('my-services')

    return render(request, 'services/service_delete.html', {'service': service})


@login_required
@require_POST
def service_pause(request, pk):
    service = get_object_or_404(Service, pk=pk, freelancer=request.user)
    service.is_active = not service.is_active
    service.save()
    return redirect('service-detail', pk)


@login_required
def my_services(request):
    services = Service.objects.filter(freelancer=request.user)
    stats = services.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(is_active=True)),
        views=Sum('views'),
    )

    return render(request, 'services/my_services.html', {
        'services': services.select_related('category', 'freelancer').order_by('-created_at'),
        'stats': stats,
    })
