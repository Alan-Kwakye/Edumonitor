from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .utils import get_role


def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if get_role(request.user) != 'Admin':
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('signin')

        return view_func(request, *args, **kwargs)

    return wrapper


def lecturer_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if get_role(request.user) != 'Lecturer':
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('signin')

        return view_func(request, *args, **kwargs)

    return wrapper


def student_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if get_role(request.user) != 'Student':
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('signin')

        return view_func(request, *args, **kwargs)

    return wrapper