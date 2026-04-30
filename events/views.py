from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q, F
from django.utils import timezone
from django.http import JsonResponse

from .models import Event, Registration, SessionRecording, UserProfile
from .forms import UserRegisterForm, LoginForm, EventForm, FeedbackForm, RecordingForm
from .decorators import admin_required


# ─── Auth Views ───────────────────────────────────────────────────────────────

def register_view(request):
    """User registration with role selection."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.first_name}! Account created successfully.")
            return redirect('dashboard')
    else:
        form = UserRegisterForm()
    return render(request, 'events/register.html', {'form': form})


def login_view(request):
    """User login."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            messages.error(request, "Invalid credentials. Please try again.")
    else:
        form = LoginForm()
    return render(request, 'events/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# ─── Public Views ─────────────────────────────────────────────────────────────

def home_view(request):
    """Landing page with featured events."""
    upcoming_events = Event.objects.filter(
        status='upcoming',
        start_datetime__gt=timezone.now()
    ).select_related('organizer').order_by('start_datetime')[:6]

    stats = {
        'total_events': Event.objects.count(),
        'total_users': UserProfile.objects.filter(role='user').count(),
        'total_recordings': SessionRecording.objects.count(),
    }
    return render(request, 'events/home.html', {
        'upcoming_events': upcoming_events,
        'stats': stats
    })


def event_list_view(request):
    """Browse all events with search + filter."""
    events = Event.objects.select_related('organizer').annotate(
        confirmed_count=Count('registrations', filter=Q(registrations__status='confirmed'))
    )

    # Search
    query = request.GET.get('q', '')
    if query:
        events = events.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(tags__icontains=query)
        )

    # Filters
    event_type = request.GET.get('type', '')
    if event_type:
        events = events.filter(event_type=event_type)

    status = request.GET.get('status', '')
    if status:
        events = events.filter(status=status)

    return render(request, 'events/event_list.html', {
        'events': events,
        'query': query,
        'selected_type': event_type,
        'selected_status': status,
    })


def event_detail_view(request, pk):
    """Full event details with registration status."""
    event = get_object_or_404(Event.objects.select_related('organizer'), pk=pk)
    is_registered = False
    user_registration = None

    if request.user.is_authenticated:
        user_registration = Registration.objects.filter(
            participant=request.user, event=event
        ).first()
        is_registered = user_registration is not None

    recordings = event.recordings.filter(is_public=True) if is_registered else event.recordings.filter(is_public=True)[:0]

    return render(request, 'events/event_detail.html', {
        'event': event,
        'is_registered': is_registered,
        'user_registration': user_registration,
        'recordings': recordings,
        'tags': event.get_tags_list(),
    })


# ─── Dashboard Views ───────────────────────────────────────────────────────────

@login_required
def dashboard_view(request):
    """Role-based dashboard — Admin sees everything, User sees their events."""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, role='user')

    if profile.is_admin:
        context = {
            'total_events': Event.objects.count(),
            'upcoming_events_count': Event.objects.filter(status='upcoming').count(),
            'total_registrations': Registration.objects.count(),
            'total_users': UserProfile.objects.filter(role='user').count(),
            'recent_events': Event.objects.filter(organizer=request.user).order_by('-created_at')[:5],
            'recent_registrations': Registration.objects.select_related('participant', 'event').order_by('-registered_at')[:5],
        }
        return render(request, 'events/admin_dashboard.html', context)
    else:
        my_registrations = Registration.objects.filter(
            participant=request.user
        ).select_related('event').order_by('-registered_at')

        context = {
            'my_registrations': my_registrations,
            'upcoming_for_user': my_registrations.filter(event__status='upcoming').count(),
            'attended_count': my_registrations.filter(status='attended').count(),
            'upcoming_events': Event.objects.filter(
                status='upcoming', start_datetime__gt=timezone.now()
            ).exclude(registrations__participant=request.user).order_by('start_datetime')[:4],
        }
        return render(request, 'events/user_dashboard.html', context)


# ─── Registration List (Admin) ─────────────────────────────────────────────────

@login_required
@admin_required
def registration_list_view(request):
    """Admin view — table of all student registrations for events."""
    registrations = Registration.objects.select_related(
        'participant', 'event'
    ).order_by('-registered_at')

    # Search by participant name or event title
    query = request.GET.get('q', '')
    if query:
        registrations = registrations.filter(
            Q(participant__username__icontains=query)
            | Q(participant__first_name__icontains=query)
            | Q(participant__last_name__icontains=query)
            | Q(event__title__icontains=query)
        )

    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        registrations = registrations.filter(status=status_filter)

    # Filter by event
    event_filter = request.GET.get('event', '')
    if event_filter:
        registrations = registrations.filter(event_id=event_filter)

    events = Event.objects.all().order_by('title')

    # Summary stats
    total = registrations.count()
    confirmed = registrations.filter(status='confirmed').count()
    cancelled = registrations.filter(status='cancelled').count()
    attended = registrations.filter(status='attended').count()
    pending = registrations.filter(status='pending').count()

    context = {
        'registrations': registrations,
        'events': events,
        'query': query,
        'selected_status': status_filter,
        'selected_event': event_filter,
        'total': total,
        'confirmed': confirmed,
        'cancelled': cancelled,
        'attended': attended,
        'pending': pending,
    }
    return render(request, 'events/registration_list.html', context)


# ─── Event CRUD (Admin Only) ───────────────────────────────────────────────────

@login_required
@admin_required
def event_create_view(request):
    """Create a new event."""
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, f"Event '{event.title}' created successfully!")
            return redirect('event_detail', pk=event.pk)
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Create'})


@login_required
@admin_required
def event_edit_view(request, pk):
    """Edit an existing event."""
    event = get_object_or_404(Event, pk=pk, organizer=request.user)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, "Event updated successfully!")
            return redirect('event_detail', pk=event.pk)
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Edit', 'event': event})


@login_required
@admin_required
def event_delete_view(request, pk):
    """Delete an event."""
    event = get_object_or_404(Event, pk=pk, organizer=request.user)
    if request.method == 'POST':
        title = event.title
        event.delete()
        messages.success(request, f"Event '{title}' deleted.")
        return redirect('dashboard')
    return render(request, 'events/event_confirm_delete.html', {'event': event})


# ─── Registration Views ────────────────────────────────────────────────────────

@login_required
def register_for_event(request, pk):
    """Register the current user for an event (with payment simulated for paid events)."""
    event = get_object_or_404(Event, pk=pk)

    if event.is_full:
        messages.error(request, "Sorry, this event is fully booked.")
        return redirect('event_detail', pk=pk)

    # If event is paid and this is not a POST request (simulated success), show payment page
    if not event.is_free and request.method != 'POST':
        return render(request, 'events/payment.html', {
            'event': event,
            'upi_id': '7981196937@axl'
        })

    registration, created = Registration.objects.get_or_create(
        participant=request.user,
        event=event,
        defaults={'status': 'confirmed'}
    )

    if created:
        messages.success(request, f"You're successfully registered for '{event.title}'!")
    else:
        messages.info(request, "You are already registered for this event.")

    return redirect('event_detail', pk=pk)


@login_required
def cancel_registration(request, pk):
    """Cancel a user's registration."""
    registration = get_object_or_404(Registration, pk=pk, participant=request.user)
    if request.method == 'POST':
        registration.status = 'cancelled'
        registration.save()
        messages.success(request, "Your registration has been cancelled.")
        return redirect('dashboard')
    return render(request, 'events/cancel_confirm.html', {'registration': registration})


@login_required
def submit_feedback(request, pk):
    """Submit feedback for an attended event."""
    registration = get_object_or_404(Registration, pk=pk, participant=request.user)
    if request.method == 'POST':
        form = FeedbackForm(request.POST, instance=registration)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for your feedback!")
            return redirect('dashboard')
    else:
        form = FeedbackForm(instance=registration)
    return render(request, 'events/feedback_form.html', {'form': form, 'registration': registration})


# ─── Recording Views ───────────────────────────────────────────────────────────

@login_required
@admin_required
def add_recording(request, event_pk):
    """Admin uploads a recording for an event."""
    event = get_object_or_404(Event, pk=event_pk, organizer=request.user)
    if request.method == 'POST':
        form = RecordingForm(request.POST, request.FILES)
        if form.is_valid():
            recording = form.save(commit=False)
            recording.event = event
            recording.uploaded_by = request.user
            recording.save()
            messages.success(request, "Recording added successfully!")
            return redirect('event_detail', pk=event.pk)
    else:
        form = RecordingForm()
    return render(request, 'events/recording_form.html', {'form': form, 'event': event})


@login_required
def view_recordings(request, event_pk):
    """Participants view recordings for events they registered for."""
    event = get_object_or_404(Event, pk=event_pk)
    is_registered = Registration.objects.filter(
        participant=request.user, event=event, status__in=['confirmed', 'attended']
    ).exists()

    if not is_registered:
        messages.error(request, "You must be registered to view recordings.")
        return redirect('event_detail', pk=event_pk)

    recordings = event.recordings.all()
    for rec in recordings:
        rec.view_count = F('view_count') + 1
        rec.save(update_fields=['view_count'])

    recordings = event.recordings.all()  # re-fetch with updated counts

    return render(request, 'events/recordings.html', {'event': event, 'recordings': recordings})
