from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, ListView
from services.models import Service
from .forms import OrderForm
from .models import Order


def get_allowed_statuses(order, user):
    if user == order.service.freelancer:
        if order.status == 'pending':
            return ['in_progress', 'cancelled']
        if order.status == 'in_progress':
            return ['done']

    if user == order.client and order.status == 'pending':
        return ['cancelled']

    return []


@login_required
def order_create(request, pk):
    service = get_object_or_404(Service.objects.select_related('freelancer'), pk=pk)

    if service.freelancer == request.user or not service.is_active:
        return redirect('service-detail', pk)

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.service = service
            order.client = request.user
            order.price = service.price
            order.save()
            return redirect('order-detail', order.pk)
    else:
        form = OrderForm()

    return render(request, 'orders/order_create.html', {'form': form, 'service': service})


@login_required
def order_detail(request, pk):
    orders = Order.objects.select_related('service', 'service__freelancer', 'client')
    order = get_object_or_404(orders, pk=pk)

    if request.user != order.client and request.user != order.service.freelancer:
        raise Http404

    return render(request, 'orders/order_detail.html', {
        'order': order,
        'allowed': get_allowed_statuses(order, request.user),
    })


@login_required
@require_POST
def order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    status = request.POST.get('status')

    if status not in get_allowed_statuses(order, request.user):
        raise Http404

    order.status = status
    order.save()
    return redirect('order-detail', pk)


@login_required
def my_orders(request):
    orders = Order.objects.filter(client=request.user)
    status = request.GET.get('status', 'all')
    if status != 'all':
        orders = orders.filter(status=status)

    orders = orders.select_related('service', 'service__freelancer')

    return render(request, 'orders/my_orders.html', {
        'orders': orders.order_by('-created_at'),
        'statuses': Order.STATUS_CHOICES,
        'status': status,
    })


@login_required
def incoming_orders(request):
    orders = Order.objects.filter(service__freelancer=request.user)
    status = request.GET.get('status', 'all')
    if status != 'all':
        orders = orders.filter(status=status)

    orders = orders.select_related('service', 'client')

    return render(request, 'orders/incoming_orders.html', {
        'orders': orders.order_by('-created_at'),
        'statuses': Order.STATUS_CHOICES,
        'status': status,
    })








class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'orders/my_orders.html'
    context_object_name = 'orders'

    def get_queryset(self):
        orders = Order.objects.filter(client=self.request.user)
        status = self.request.GET.get('status', 'all')
        if status != 'all':
            orders = orders.filter(status=status)
        return orders.select_related('service', 'service__freelancer').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = Order.STATUS_CHOICES
        context['status'] = self.request.GET.get('status', 'all')
        return context


class OrderDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Order

    def test_func(self):
        order = self.get_object()
        return self.request.user in [order.client, order.service.freelancer]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['allowed'] = get_allowed_statuses(self.object, self.request.user)
        return context
