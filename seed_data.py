"""
Seed script — creates admin, test user, and sample events.
Run: python manage.py shell < seed_data.py
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webinar_system.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from events.models import UserProfile, Event, Registration

print("🌱 Seeding database...")

# ── Admin ──────────────────────────────────────────────
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin', 'admin@webinarhub.com', 'admin123')
    UserProfile.objects.create(user=admin, role='admin', phone='9999999999')
    print("✅ Admin created  | username: admin | password: admin123")
else:
    admin = User.objects.get(username='admin')
    print("ℹ️  Admin already exists")

# ── Test user ──────────────────────────────────────────
if not User.objects.filter(username='student1').exists():
    student = User.objects.create_user('student1', 'student1@webinarhub.com', 'student123',
                                        first_name='Arjun', last_name='Sharma')
    UserProfile.objects.create(user=student, role='user', phone='8888888888')
    print("✅ Student user  | username: student1 | password: student123")
else:
    student = User.objects.get(username='student1')
    print("ℹ️  Student already exists")

# ── Events ─────────────────────────────────────────────
events_data = [
    {
        'title': 'Introduction to Django REST Framework',
        'description': 'Learn how to build powerful REST APIs with Django. Covers serializers, viewsets, authentication, and permissions. Ideal for Python developers moving to backend API development.',
        'event_type': 'webinar',
        'status': 'upcoming',
        'start_datetime': timezone.now() + timedelta(days=3),
        'end_datetime':   timezone.now() + timedelta(days=3, hours=2),
        'max_participants': 80,
        'meeting_link': 'https://meet.google.com/abc-defg-hij',
        'is_free': True,
        'tags': 'Django, REST API, Python, Backend',
    },
    {
        'title': 'Bootstrap 5 & UI/UX Workshop',
        'description': 'Hands-on workshop building responsive interfaces with Bootstrap 5. Covers grid system, components, utilities, and best UI design practices for modern web apps.',
        'event_type': 'workshop',
        'status': 'upcoming',
        'start_datetime': timezone.now() + timedelta(days=7),
        'end_datetime':   timezone.now() + timedelta(days=7, hours=3),
        'max_participants': 50,
        'meeting_link': 'https://meet.google.com/xyz-uvwx-yz',
        'is_free': False,
        'price': 199.00,
        'tags': 'Bootstrap, UI, CSS, Frontend',
    },
    {
        'title': 'Python for Data Science',
        'description': 'A deep dive into data analysis using Python. Topics include NumPy, Pandas, Matplotlib, and Scikit-learn with hands-on exercises using real datasets.',
        'event_type': 'webinar',
        'status': 'completed',
        'start_datetime': timezone.now() - timedelta(days=5),
        'end_datetime':   timezone.now() - timedelta(days=5) + timedelta(hours=2),
        'max_participants': 100,
        'is_free': True,
        'tags': 'Python, Data Science, ML, NumPy',
    },
]

for data in events_data:
    if not Event.objects.filter(title=data['title']).exists():
        event = Event.objects.create(organizer=admin, **data)
        print(f"✅ Event created: {event.title}")

# ── Registration ───────────────────────────────────────
first_event = Event.objects.filter(status='upcoming').first()
if first_event and not Registration.objects.filter(participant=student, event=first_event).exists():
    Registration.objects.create(participant=student, event=first_event, status='confirmed')
    print(f"✅ Registered student1 → {first_event.title}")

print("\n🎉 Seeding complete!")
print("─" * 40)
print("🔗 Run server:  python manage.py runserver")
print("🔐 Admin:       http://127.0.0.1:8000/admin/")
print("🌐 Site:        http://127.0.0.1:8000/")
