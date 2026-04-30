from django.contrib import admin
from django.utils.html import format_html
from .models import UserProfile, Event, Registration, SessionRecording

admin.site.site_header = "Webinar Management System"
admin.site.site_title = "WMS Admin"
admin.site.index_title = "Dashboard"


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'created_at']
    list_filter = ['role']
    search_fields = ['user__username', 'user__email']
    raw_id_fields = ['user']


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_type', 'status', 'organizer', 'start_datetime', 'registered_count', 'seats_available']
    list_filter = ['event_type', 'status', 'is_free']
    search_fields = ['title', 'description', 'tags']
    date_hierarchy = 'start_datetime'
    raw_id_fields = ['organizer']
    readonly_fields = ['created_at', 'updated_at']

    def registered_count(self, obj):
        return obj.registered_count
    registered_count.short_description = "Registered"

    def seats_available(self, obj):
        count = obj.seats_available
        color = 'green' if count > 10 else ('orange' if count > 0 else 'red')
        return format_html('<span style="color: {};">{}</span>', color, count)
    seats_available.short_description = "Seats Left"


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['participant', 'event', 'status', 'registered_at', 'rating', 'certificate_issued']
    list_filter = ['status', 'certificate_issued']
    search_fields = ['participant__username', 'event__title']
    date_hierarchy = 'registered_at'
    actions = ['mark_attended', 'issue_certificates']

    def mark_attended(self, request, queryset):
        queryset.update(status='attended')
        self.message_user(request, f"{queryset.count()} registrations marked as attended.")
    mark_attended.short_description = "Mark selected as Attended"

    def issue_certificates(self, request, queryset):
        queryset.filter(status='attended').update(certificate_issued=True)
        self.message_user(request, "Certificates issued to attended participants.")
    issue_certificates.short_description = "Issue Certificates"


@admin.register(SessionRecording)
class SessionRecordingAdmin(admin.ModelAdmin):
    list_display = ['title', 'event', 'duration_minutes', 'is_public', 'view_count', 'uploaded_at']
    list_filter = ['is_public']
    search_fields = ['title', 'event__title']
