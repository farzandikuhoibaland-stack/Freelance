from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Avg, Count, Max, Min, ProtectedError, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from accounts.models import CITY_CHOICES
from orders.models import Order
from .forms import ReviewForm, ServiceForm
from .models import Category, Favorite, Review, Service


def get_services():
    return Service.objects.select_related('category', 'freelancer').annotate(
        avg_rating=Avg('reviews__rating')
    )


def home(request):
    services = get_services().filter(is_active=True)
    best_services = services.filter(avg_rating__isnull=False)
    categories = Category.objects.annotate(
        total=Count('services', filter=Q(services__is_active=True))
    )

    return render(request, 'services/home.html', {
        'new_services': services.order_by('-created_at')[:8],
        'best_services': best_services.order_by('-avg_rating')[:4],
        'categories': categories.order_by('name'),
    })


def service_list(request):
    services = get_services().filter(is_active=True)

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
    elif sort == 'rating':
        services = services.order_by('-avg_rating')
    else:
        services = services.order_by('-created_at')

    return render(request, 'services/service_list.html', {
        'services': services,
        'stats': stats,
        'categories': Category.objects.order_by('name'),
        'cities': CITY_CHOICES,
    })


def can_review(user, service):
    if not user.is_authenticated or user == service.freelancer:
        return False

    has_order = Order.objects.filter(client=user, service=service, status='done').exists()
    has_review = Review.objects.filter(author=user, service=service).exists()
    return has_order and not has_review


def show_service(request, service, review_form):
    is_saved = False
    if request.user.is_authenticated:
        is_saved = service.favorited_by.filter(user=request.user).exists()

    freelancer_reviews = Review.objects.filter(service__freelancer=service.freelancer)
    other_services = get_services().filter(freelancer=service.freelancer, is_active=True)
    other_services = other_services.exclude(pk=service.pk)

    return render(request, 'services/service_detail.html', {
        'service': service,
        'is_saved': is_saved,
        'done_count': service.orders.filter(status='done').count(),
        'saved_count': service.favorited_by.count(),
        'freelancer_rating': freelancer_reviews.aggregate(avg=Avg('rating'))['avg'],
        'reviews': service.reviews.select_related('author').order_by('-created_at'),
        'review_form': review_form,
        'other_services': other_services.order_by('-created_at')[:4],
    })


def service_detail(request, pk):
    service = get_object_or_404(get_services(), pk=pk)
    service.views += 1
    service.save(update_fields=['views'])

    review_form = None
    if can_review(request.user, service):
        review_form = ReviewForm()

    return show_service(request, service, review_form)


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
    services = get_services().filter(freelancer=request.user)
    stats = services.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(is_active=True)),
        views=Sum('views'),
    )
    stats['orders'] = Order.objects.filter(service__freelancer=request.user).count()

    return render(request, 'services/my_services.html', {
        'services': services.order_by('-created_at'),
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
    services = get_services().filter(category=category, is_active=True)

    return render(request, 'services/category_detail.html', {
        'category': category,
        'services': services.order_by('-created_at'),
    })


@login_required
def favorites(request):
    services = get_services().filter(favorited_by__user=request.user)

    return render(request, 'services/favorites.html', {
        'services': services.order_by('-favorited_by__created_at'),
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


@login_required
@require_POST
def review_create(request, pk):
    service = get_object_or_404(get_services(), pk=pk)
    if not can_review(request.user, service):
        return redirect('service-detail', pk)

    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.author = request.user
        review.service = service
        review.save()
        return redirect('service-detail', pk)

    return show_service(request, service, form)


@login_required
@require_POST
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk, author=request.user)
    review.delete()
    return redirect('service-detail', review.service_id)


def stats(request):
    active = Q(services__is_active=True)
    done_orders = Order.objects.filter(status='done')

    categories = Category.objects.annotate(
        total=Count('services', filter=active),
        avg_price=Avg('services__price', filter=active),
    )

    totals = {}
    for row in Order.objects.values('status').annotate(total=Count('id')):
        totals[row['status']] = row['total']

    statuses = []
    for value, name in Order.STATUS_CHOICES:
        statuses.append({'value': value, 'name': name, 'total': totals.get(value, 0)})

    top_freelancers = done_orders.values(
        'service__freelancer', 'service__freelancer__username'
    ).annotate(total=Sum('price')).order_by('-total')[:5]

    services = Service.objects.filter(is_active=True)
    top_rated = services.annotate(avg_rating=Avg('reviews__rating'))
    top_rated = top_rated.filter(avg_rating__isnull=False).order_by('-avg_rating')[:5]
    top_ordered = services.annotate(total=Count('orders'))
    top_ordered = top_ordered.filter(total__gt=0).order_by('-total')[:5]

    return render(request, 'services/stats.html', {
        'services_count': services.count(),
        'orders_count': Order.objects.count(),
        'done_count': done_orders.count(),
        'money': done_orders.aggregate(total=Sum('price'))['total'] or 0,
        'categories': categories.order_by('name'),
        'statuses': statuses,
        'top_freelancers': top_freelancers,
        'top_rated': top_rated,
        'top_ordered': top_ordered,
    })








class SuperuserRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser


class CategoryListView(ListView):
    model = Category
    paginate_by = 20

    def get_queryset(self):
        return Category.objects.annotate(
            total=Count('services', filter=Q(services__is_active=True))
        ).order_by('name')


class CategoryDetailView(DetailView):
    model = Category

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        services = get_services().filter(category=self.object, is_active=True)
        context['services'] = services.order_by('-created_at')
        return context


class CategoryCreateView(SuperuserRequiredMixin, CreateView):
    model = Category
    fields = ['name']
    success_url = reverse_lazy('cbv-category-list')


class CategoryUpdateView(SuperuserRequiredMixin, UpdateView):
    model = Category
    fields = ['name']
    success_url = reverse_lazy('cbv-category-list')


class CategoryDeleteView(SuperuserRequiredMixin, DeleteView):
    model = Category
    success_url = reverse_lazy('cbv-category-list')

    def form_valid(self, form):
        # Service.category uses on_delete=PROTECT
        try:
            return super().form_valid(form)
        except ProtectedError:
            form.add_error(None, "You can't delete this category. It has services.")
            return self.form_invalid(form)
