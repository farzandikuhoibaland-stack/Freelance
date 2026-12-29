import secrets
from datetime import timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.db.models import Avg, Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView, UpdateView
from orders.models import Order
from services.models import Review
from services.views import get_services
from .forms import ProfileForm
from .models import EmailCode, User


def send_code(user):
    code = str(secrets.randbelow(900000) + 100000)
    EmailCode.objects.create(user=user, code=code)
    send_mail(
        subject='Your code for FreelanceHub',
        message=f'Hello, {user.username}! Your code: {code}',
        from_email=None,
        recipient_list=[user.email],
    )


def check_code(user, code):
    email_code = user.codes.last()
    if not email_code:
        return 'Ask for a new code.'

    email_code.tries += 1
    email_code.save()

    if timezone.now() - email_code.created_at > timedelta(minutes=10):
        return 'This code is too old. Ask for a new one.'
    if email_code.tries > 5:
        return 'Too many tries. Ask for a new code.'
    if email_code.code != code:
        return 'Wrong code.'
    return ''


def register(request):
    errors = {}
    username = ''
    email = ''

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

        not_confirmed = User.objects.filter(is_active=False, last_login=None)
        not_confirmed.filter(username=username).delete()
        not_confirmed.filter(email=email).delete()

        if not username or '@' in username:
            errors['username'] = 'Write a username without @.'
        elif User.objects.filter(username=username).exists():
            errors['username'] = 'This username is taken.'

        try:
            validate_email(email)
        except ValidationError:
            errors['email'] = 'Write a correct email.'

        if User.objects.filter(email__iexact=email).exists():
            errors['email'] = 'This email is taken.'

        try:
            validate_password(password)
        except ValidationError as error:
            errors['password'] = ' '.join(error.messages)

        if password != password2:
            errors['password2'] = 'The passwords are different.'

        if not errors:
            user = User.objects.create_user(
                username=username, email=email, password=password, is_active=False
            )
            send_code(user)
            return redirect('verify-code', user.pk)

    return render(request, 'accounts/register.html', {
        'errors': errors,
        'username': username,
        'email': email,
    })


def verify_code(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=False, last_login=None)
    error = ''

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        error = check_code(user, code)
        if not error:
            user.is_active = True
            user.save()
            user.codes.all().delete()
            login(request, user)
            return redirect('home')

    return render(request, 'accounts/verify_code.html', {'error': error, 'pk': pk})


def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=False, last_login=None)
    if request.method == 'POST':
        send_code(user)
    return redirect('verify-code', pk)


def login_view(request):
    error = ''
    username = ''

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        error = 'Wrong data, or your email is not confirmed.'

    return render(request, 'accounts/login.html', {'error': error, 'username': username})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')


def password_reset(request):
    error = ''
    email = ''

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            send_code(user)
            return redirect('password-reset-confirm', user.pk)
        error = 'There is no active user with this email.'

    return render(request, 'accounts/password_reset.html', {'error': error, 'email': email})


def password_reset_confirm(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=True)
    errors = {}

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

        try:
            validate_password(password)
        except ValidationError as error:
            errors['password'] = ' '.join(error.messages)

        if password != password2:
            errors['password2'] = 'The passwords are different.'

        code_error = check_code(user, code)
        if code_error:
            errors['code'] = code_error

        if not errors:
            user.set_password(password)
            user.save()
            user.codes.all().delete()
            return redirect('login')

    return render(request, 'accounts/password_reset_confirm.html', {'errors': errors})


@login_required
def profile(request):
    done_orders = Order.objects.filter(service__freelancer=request.user, status='done')
    reviews = Review.objects.filter(service__freelancer=request.user)

    return render(request, 'accounts/profile.html', {
        'orders_count': request.user.orders.count(),
        'services_count': request.user.services.count(),
        'done_count': done_orders.count(),
        'money': done_orders.aggregate(total=Sum('price'))['total'] or 0,
        'avg_rating': reviews.aggregate(avg=Avg('rating'))['avg'],
    })


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})


def freelancer_detail(request, pk):
    freelancer = get_object_or_404(User, pk=pk, is_active=True)
    services = get_services().filter(freelancer=freelancer, is_active=True)
    done_orders = Order.objects.filter(service__freelancer=freelancer, status='done')
    reviews = Review.objects.filter(service__freelancer=freelancer)

    return render(request, 'accounts/freelancer_detail.html', {
        'freelancer': freelancer,
        'services': services.order_by('-created_at'),
        'services_count': services.count(),
        'done_count': done_orders.count(),
        'rating': reviews.aggregate(avg=Avg('rating'), count=Count('id')),
        'reviews': reviews.select_related('author', 'service').order_by('-created_at')[:5],
    })







class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        done_orders = Order.objects.filter(service__freelancer=user, status='done')
        reviews = Review.objects.filter(service__freelancer=user)

        context['orders_count'] = user.orders.count()
        context['services_count'] = user.services.count()
        context['done_count'] = done_orders.count()
        context['money'] = done_orders.aggregate(total=Sum('price'))['total'] or 0
        context['avg_rating'] = reviews.aggregate(avg=Avg('rating'))['avg']
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('cbv-profile')

    def get_object(self, queryset=None):
        return self.request.user
