from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Public
    path('', views.home_view, name='home'),
    path('events/', views.event_list_view, name='event_list'),
    path('events/<int:pk>/', views.event_detail_view, name='event_detail'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Event CRUD (Admin)
    path('events/create/', views.event_create_view, name='event_create'),
    path('events/<int:pk>/edit/', views.event_edit_view, name='event_edit'),
    path('events/<int:pk>/delete/', views.event_delete_view, name='event_delete'),

    # Registration
    path('events/<int:pk>/register/', views.register_for_event, name='register_event'),
    path('registration/<int:pk>/cancel/', views.cancel_registration, name='cancel_registration'),
    path('registration/<int:pk>/feedback/', views.submit_feedback, name='submit_feedback'),
    path('registrations/', views.registration_list_view, name='registration_list'),

    # Recordings
    path('events/<int:event_pk>/recordings/add/', views.add_recording, name='add_recording'),
    path('events/<int:event_pk>/recordings/', views.view_recordings, name='view_recordings'),
]
