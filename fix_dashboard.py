"""Fix user_dashboard.html - replace the entire file with clean content"""
content = """\
{% extends 'base.html' %}
{% block title %}My Dashboard - WebinarHub{% endblock %}

{% block content %}
<div class="dashboard-wrapper">
  <div class="container">
    <div class="page-header">
      <h1 class="page-title">My Dashboard</h1>
      <p class="page-subtitle">Welcome back, {{ user.first_name|default:user.username }} \U0001f44b</p>
    </div>

    <div class="row g-4 mb-5">
      <div class="col-md-4 col-6">
        <div class="stat-card">
          <div class="stat-icon purple"><i class="bi bi-bookmark-check"></i></div>
          <div class="stat-number">{{ my_registrations.count }}</div>
          <div class="stat-label">Registered Events</div>
        </div>
      </div>
      <div class="col-md-4 col-6">
        <div class="stat-card">
          <div class="stat-icon teal"><i class="bi bi-calendar-event"></i></div>
          <div class="stat-number">{{ upcoming_for_user }}</div>
          <div class="stat-label">Upcoming</div>
        </div>
      </div>
      <div class="col-md-4 col-6">
        <div class="stat-card">
          <div class="stat-icon blue"><i class="bi bi-patch-check"></i></div>
          <div class="stat-number">{{ attended_count }}</div>
          <div class="stat-label">Attended</div>
        </div>
      </div>
    </div>

    <div class="row g-4">
      <div class="col-lg-8">
        <div class="card">
          <div class="card-header"><i class="bi bi-bookmark me-2"></i>My Registrations</div>
          {% if my_registrations %}
          <div class="table-responsive">
            <table class="table mb-0">
              <thead>
                <tr>
                  <th>Event</th>
                  <th>Date</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {% for reg in my_registrations %}
                <tr>
                  <td>
                    <div class="fw-600">{{ reg.event.title|truncatechars:35 }}</div>
                    <div class="text-muted" style="font-size:.78rem;">{{ reg.event.get_event_type_display }}</div>
                  </td>
                  <td class="text-muted small">{{ reg.event.start_datetime|date:"M d, Y" }}</td>
                  <td><span class="status-badge status-{{ reg.status }}">{{ reg.get_status_display }}</span></td>
                  <td class="d-flex gap-1">
                    <a href="{% url 'event_detail' reg.event.pk %}" class="btn btn-sm btn-secondary"><i class="bi bi-eye"></i></a>
                    {% if reg.status == "attended" %}
                    <a href="{% url 'submit_feedback' reg.pk %}" class="btn btn-sm btn-outline-primary"><i class="bi bi-star"></i></a>
                    {% endif %}
                  </td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
          {% else %}
          <div class="text-center py-5">
            <div style="font-size:4rem;">\U0001f4c5</div>
            <p class="text-muted mt-3">No registrations yet.</p>
            <a href="{% url 'event_list' %}" class="btn btn-primary btn-sm">Browse Events</a>
          </div>
          {% endif %}
        </div>
      </div>

      <div class="col-lg-4">
        <div class="card">
          <div class="card-header"><i class="bi bi-compass me-2"></i>Discover Events</div>
          <div class="card-body">
            {% for event in upcoming_events %}
            <div class="mb-3 pb-3 border-bottom border-secondary">
              <div class="fw-600 small mb-1">{{ event.title|truncatechars:40 }}</div>
              <div class="text-muted" style="font-size:.78rem;">{{ event.start_datetime|date:"M d, g:i A" }}</div>
              <a href="{% url 'event_detail' event.pk %}" class="btn btn-outline-primary btn-sm mt-2">Register</a>
            </div>
            {% empty %}
            <p class="text-muted small">No new events to discover.</p>
            {% endfor %}
            <a href="{% url 'event_list' %}" class="btn btn-outline-primary btn-sm w-100 mt-2">View All Events</a>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
"""

with open('templates/events/user_dashboard.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(content)

# Verify — print ALL lines with template vars
lines = content.splitlines()
for i, line in enumerate(lines, 1):
    if '{{' in line:
        print(f"OK line {i}: {line.strip()[:80]}")

print("\\nDONE - file written successfully")
