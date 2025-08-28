from django.contrib import admin
from .models import Event, EventAttendance, EventAttendee, EventSchedule, Attendees, TicketTypes

admin.site.register(Event)
admin.site.register(EventAttendance)
admin.site.register(EventAttendee)
admin.site.register(EventSchedule)
admin.site.register(Attendees)
admin.site.register(TicketTypes)
