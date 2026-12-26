from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import CITY_CHOICES
from orders.models import Order

from .forms import ServiceForm
from .models import Category, Favorite, Service


def home(request):
    services = Service.objects.filter(is_active=True).select_related('category', 'freelancer')
    categories = Category.objects.annotate(
        total=Count('services', filter=Q(services__is_active=True))
    )

    return render(request, 'services/home.html', {
        'new_services': services.order_by('-created_at')[:8],
        'categories': categories.order_by('name'),
    })


def service_list(request):
    services = Service.objects.filter(is_active=True)

    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    price_from = request.GET.get('price_from', '')
    price_to = request.GET.get('price_to', '')
    days = request.GET.get('days', '')
    city = request.GET.get('city', '')
    sort = request.GET.get('sort', '')

    if q:
        services = services.filter(title__icontains=q)
    if category.isdecimal():
        services = services.filter(category_id=category)
    if price_from.isdecimal():
        services = services.filter(price__gte=price_from)
    if price_to.isdecimal():
        services = services.filter(price__lte=price_to)
    if days.isdecimal():
        services = services.filter(delivery_days__lte=days)
    if city:
        services = services.filter(freelancer__city=city)

    stats = services.aggregate(
        total=Count('id'),
        min_price=Min('price'),
        max_price=Max('price'),
        avg_price=Avg('price'),
        avg_days=Avg('delivery_days'),
    )

    if sort == 'cheap':
        services = services.order_by('price')
    elif sort == 'expensive':
        services = services.order_by('-price')
    elif sort == 'fast':
        services = services.order_by('delivery_days')
    else:
        services = services.order_by('-created_at')

    return render(request, 'services/service_list.html', {
        'services': services.select_related('category', 'freelancer'),
        'stats': stats,
        'categories': Category.objects.order_by('name'),
        'cities': CITY_CHOICES,
    })


def service_detail(request, pk):
    service = get_object_or_404(Service.objects.select_related('category', 'freelancer'), pk=pk)
    service.views += 1
    service.save(update_fields=['views'])

    is_saved = False
    if request.user.is_authenticated:
        is_saved = service.favorited_by.filter(user=request.user).exists()

    other_services = Service.objects.filter(freelancer=service.freelancer, is_active=True)
    other_services = other_services.exclude(pk=pk).select_related('category', 'freelancer')

    return render(request, 'services/service_detail.html', {
        'service': service,
        'is_saved': is_saved,
        'done_count': service.orders.filter(status='done').count(),
        'saved_count': service.favorited_by.count(),
        'other_services': other_services.order_by('-created_at')[:4],
    })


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

    error = ''

    if request.method == 'POST':
        if service.orders.filter(status='in_progress').exists():
            error = "You can't delete this service. It has orders in progress."
        else:
            service.delete()
            return redirect('my-services')

    return render(request, 'services/service_delete.html', {'service': service, 'error': error})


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
    stats['orders'] = Order.objects.filter(service__freelancer=request.user).count()

    return render(request, 'services/my_services.html', {
        'services': services.select_related('category', 'freelancer').order_by('-created_at'),
        'stats': stats,
    })


def categories(request):
    active = Q(services__is_active=True)
    categories = Category.objects.annotate(
        total=Count('services', filter=active),
        avg_price=Avg('services__price', filter=active),
    )

    return render(request, 'services/categories.html', {
        'categories': categories.order_by('name'),
    })


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    services = category.services.filter(is_active=True).select_related('category', 'freelancer')

    return render(request, 'services/category_detail.html', {
        'category': category,
        'services': services.order_by('-created_at'),
    })


@login_required
def favorites(request):
    favorites = request.user.favorites.select_related(
        'service', 'service__category', 'service__freelancer'
    )

    return render(request, 'services/favorites.html', {
        'favorites': favorites.order_by('-created_at'),
    })


@login_required
@require_POST
def favorite_toggle(request, pk):
    service = get_object_or_404(Service, pk=pk)
    favorite = Favorite.objects.filter(user=request.user, service=service).first()

    if favorite:
        favorite.delete()
    elif service.freelancer != request.user:
        Favorite.objects.create(user=request.user, service=service)

    return redirect('service-detail', pk)
