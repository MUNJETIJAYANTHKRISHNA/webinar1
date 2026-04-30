from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    """Decorator to restrict views to admin users only."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        try:
            if request.user.profile.is_admin:
                return view_func(request, *args, **kwargs)
        except Exception:
            pass
        messages.error(request, "Access denied. Admin privileges required.")
        return redirect('dashboard')
    return _wrapped_view
