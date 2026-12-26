from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from services.models import Service

from .forms import OrderForm
from .models import Order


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

    return render(request, 'orders/order_detail.html', {'order': order})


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
