from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render

from .models import User


def home(request):
    return render(request, 'base.html')


def register(request):
    errors = {}
    username = ''
    email = ''

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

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
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            return redirect('home')

    return render(request, 'accounts/register.html', {
        'errors': errors,
        'username': username,
        'email': email,
    })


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
        error = 'Wrong username, email or password.'

    return render(request, 'accounts/login.html', {'error': error, 'username': username})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')
