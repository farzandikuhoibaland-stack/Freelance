import secrets
from datetime import timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .models import EmailCode, User


def home(request):
    return render(request, 'base.html')


def send_code(user):
    code = str(secrets.randbelow(900000) + 100000)   
    EmailCode.objects.create(user=user, code=code)
    send_mail(
        subject='Your code for FreelanceHub',
        message=f'Hello, {user.username}! Your code: {code}',
        from_email=None,   
        recipient_list=[user.email],
    )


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

        if not email.endswith('@gmail.com'):
            errors['email'] = 'The email must end with @gmail.com.'
        elif User.objects.filter(email__iexact=email).exists():
            errors['email'] = 'This email is taken.'

        try:
            validate_password(password)
        except ValidationError as error:
            errors['password'] = error.messages[0]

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
        email_code = user.codes.last()
        email_code.tries += 1
        email_code.save()

        if timezone.now() - email_code.created_at > timedelta(minutes=10):
            error = 'This code is too old. Ask for a new one.'
        elif email_code.tries > 5:
            error = 'Too many tries. Ask for a new code.'
        elif email_code.code != code:
            error = 'Wrong code.'
        else:
            user.is_active = True
            user.save()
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
