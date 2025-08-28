from django.contrib import admin
from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home_view, name='home_page'),
    # path('create_event', views.create_event_view, name='create_event'),
    path('event-materials/<int:eventId>', views.eventMaterialView, name='event-materials'),
    path('attendees', views.attendeesDB, name='attendees'),
    path('add-attendee', views.addAttendee, name='add_attendee'),
    path('add-event-attendee/<int:eventId>', views.addEventAttendee, name='add-event-attendee'),
    path('event-attendee-attendance/<int:eventId>', views.eventAttendeeAttendance, name='event-attendee-attendance'),
    path('event-detail/<int:eventId>', views.eventDetail, name="event-detail"),
    path('track-attendance/<int:eventId>', views.trackAttendanceView, name='track-attendance'),
    path('invitation/<int:eventId>/<int:attendeeId>/', views.viewInvitation, name='invitation'),
    path('report', views.report, name='report'),
    path('oraganize-event/', views.manageOrganizers, name='oraganize-event')
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)