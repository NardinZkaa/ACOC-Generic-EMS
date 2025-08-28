from django.shortcuts import render
from .forms import AttendeeRegistrationForm, EventCreation, AddAttendee, AddEventAttendee, EventAttendanceForm, EventScheduleInlineForm
from .models import Event, EventAttendance, EventAttendee, EventSchedule, Attendees, EventPhotoMaterial, EventDocumentMaterial,EventVideoMaterial
from django.shortcuts import render, redirect
from .forms import EventCreation
from openpyxl import Workbook
import pandas as pd
from django.core.paginator import Paginator
from django.http import HttpResponse

# Home + filters + Event Creation Modal
def home_view(request):
    
    events = Event.objects.all()
    category = request.GET.get('category')
    status = request.GET.get('status')
    search = request.GET.get('search')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    if category and category != 'all':
        events = events.filter(eventType=category)
    if status and status != 'all':
        events = events.filter(eventStatus=status)
    if search:
        events = events.filter(eventName__icontains=search)
    if date_from:
        events = events.filter(eventStartDate__gte=date_from)
    if date_to:
        events = events.filter(eventEndDate__lte=date_to)
    
    if request.method == 'POST':
        form = EventCreation(request.POST)
        inlineEventScheduleForm = EventScheduleInlineForm(request.POST)
        if form.is_valid() and inlineEventScheduleForm.is_valid():
            event = form.save()
            schedules = form.save(commit=False)
            for s in schedules:
                s.event = event
                s.save()
    else:
        form = EventCreation()
        inlineEventScheduleForm = EventScheduleInlineForm()
    return render(request, 'home.html', {"events": events,
                                         'form':form,
                                         'inlineEventScheduleForm':inlineEventScheduleForm})



# Event Detail
def eventDetail(request, eventId):
    event =  Event.objects.get(id=eventId)
    eventSchedule = EventSchedule.objects.filter(event=event)
    eventAttendee = EventAttendee.objects.filter(event=event)
    
    # if we are creating an event Sechule
    if request.method == 'POST':
        inlineEventScheduleForm = EventScheduleInlineForm(request.POST, instance=event)
        if inlineEventScheduleForm.is_valid():
            inlineEventScheduleForm.save()
    # else if we are getting data:
    else:
        inlineEventScheduleForm =  EventScheduleInlineForm()
    return render(request, 'eventDetail.html', {"event": event, 
                                                "eventDateTimes": eventSchedule,
                                                'eventAttendee':eventAttendee,
                                                'inlineEventScheduleForm': inlineEventScheduleForm})

# Add event attendee
def addEventAttendee(request, eventId):
    #  if the user is sending data
    event = Event.objects.get(id=eventId)

    if request.method == "POST":
        form = AddEventAttendee(request.POST)

        if form.is_valid():
            excel_file = form.cleaned_data['excel_file']
            if excel_file:
                file = pd.read_excel(excel_file)
                for _, row in file.iterrows():
                    attendee_name = row['Name']
                    attendee_job = row['Job']
                    attendee_phone_number = row['Phone Number']
                    attendee, created = Attendees.objects.get_or_create(
                        attendeeName = attendee_name,
                        attendeeJob = attendee_job,
                        attendeePhoneNumber = attendee_phone_number
                    )
                    EventAttendee.objects.create(event=event, eventAttendee=attendee)
            else:
                attendee_name = form.cleaned_data['attendee_name']
                attendee_job = form.cleaned_data['attendee_job']
                attendee_phonenumber = form.cleaned_data['attendee_phone_number']
                attendee, created = Attendees.objects.get_or_create(attendeeName = attendee_name, attendeeJob = attendee_job, attendeePhoneNumber = attendee_phonenumber)
                event = Event.objects.get(id = eventId)
                EventAttendee.objects.create(event=event, eventAttendee=attendee)
                event_attendees = EventAttendee.objects.filter(event=event)
            
            return render(request, 'eventDetail.html', {'eventAttendee': event_attendees,
                                                           'form': form,
                                                           'event': event})
        else:
            return render(request, 'eventDetail.html', {'event':event,
                                                            'form': form})
            
    # else if the user is getting data
    else:
        form = AddEventAttendee()
        event = Event.objects.get(id=eventId)
        event_attendees = EventAttendee.objects.filter(event=event)
        return render(request, 'eventDetail.html', {'eventAttendee': event_attendees,
                                                       'form': form,
                                                       'event': event})



# # Track Attendance
def trackAttendanceView(request, eventId):
    event =  Event.objects.get(id=eventId)
    eventAttendees = EventAttendee.objects.filter(event=event)

    return render(request, 'trackAttendance.html', {'event': event,
                                                    'eventAttendees': eventAttendees})

# -------------------------------- Event Banner ------------------------------------
# Show event banner
def eventBanners(request, eventId):
    event = Event.objects.get(id=eventId)
    
    return render(request, 'eventBanner.html', {'event': event})

# edit eventBanner
def editEventBanner(request, eventId, eventBanner, verticalHorizontalFlag):
    event = Event.objects.get(id=eventId)
    if verticalHorizontalFlag == 0:
        event.eventBannerHorizontal = eventBanner
    else:
        event.eventBannerVertical = eventBanner
    event.save()
    return render(request, 'eventBanner.html')

# delete eventBanner
def deletEventBanner(request, eventId, verticalHorizontalFlag):
    event = Event.objects.get(id=eventId)
    if verticalHorizontalFlag == 0:
        event.eventBannerHorizontal = None
    else:
        event.eventBannerVertical = None
    event.save()
    
    return render(request, 'eventBanner.html')


# -------------------------------- Attendees ------------------------------------
def attendeesDB(request):
    attendees = Attendees.objects.all()
    paginator = Paginator(attendees, 10)

    return render(request,'attendeesDB.html', {'attendees': attendees})

def addAttendee(request):

    if request.method == "POST":
        form =  AddAttendee(request.POST)
        if form.is_valid():
            form.save()
    else:
        form = AddAttendee()
    return render(request, 'addAttendeeForm.html', {'form':form})

def deleteAttendee(request, attendeeId):
    attendee =  Attendees.objects.get(id=attendeeId)
    attendee.delete()
    return render(request, 'attendeeDB.html')

def editAttendee(request, attendeeId, attendeeName, attendeeJob, attendeePhoneNumber):
    attendee = Attendees.objects.get(id=attendeeId)
    if attendee.attendeeName != attendeeName:
        attendee.attendeeName = attendeeName
    if attendee.attendeeJob != attendeeJob:
        attendee.attendeeJob = attendeeJob
    if attendee.attendeePhoneNumber != attendeePhoneNumber:
        attendee.attendeePhoneNumber = attendeePhoneNumber
    attendee.save()
    return render(request, 'attendeeDB.html')

def attendeesExcelDownload(request):
    # create a workbook to
    wb = Workbook()
    ws =  wb.active
    ws.title = "ACOC Contact DB"

    ws.append(['Attendee Name', 'Attendee Job/Commodity', 'Phone Number'])

    for obj in Attendees.objects.all():
        ws.append(obj.attendeeName, obj.attendeeJob, obj.attendeePhoneNumber)
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response['Content-Disposition'] = 'attachment; filename="ACOC_Contact_List.xlsx"'

    wb.save(response)
    return response


# -------------------------------- Event Attendees  ------------------------------------
def eventAttendees(request, eventId):
    event = EventAttendee.objects.get(id=eventId)
    eventattendee = EventAttendee.objects.filter(event=event)
    return render(request, 'eventAttendees.html', {'event':eventattendee})


# -------------------------------- Event Attendance ------------------------------------
def eventAttendeeAttendance(request, eventId):
    event = Event.objects.get(id=eventId)
    # posting data = creating the attendance of an attendee
    if request.method == "POST":
        form =  EventAttendanceForm(request.POST, event=event)
        if form.is_valid():
            attendee = form.cleaned_data['attendee']
            attendee, created = EventAttendance.objects.get_or_create(eventAttendee=attendee, event=event)
    # getting data from the event attendance form
    else:
        form = EventAttendanceForm(event=event)
    eventAttendees_ = EventAttendee.objects.filter(event=event)
    return render(request, 'tracAttendance.html', {'eventAttendees':eventAttendees_,
                                                    'form': form})


# -------------------------------- Event Material ------------------------------------
# Event Material - View Event Material
def eventMaterialView(request, eventId):
    eventPhotos = EventPhotoMaterial.objects.filter(id=eventId)
    eventDocs = EventDocumentMaterial.objects.filter(id=eventId)
    eventVideos = EventVideoMaterial.objects.filter(id=eventId)
    return render(request, 'eventMaterials.html', {'eventImages': eventPhotos,
                                                   'eventDocs': eventDocs,
                                                   'eventVideos': eventVideos})
# delete Event Material
def eventDeletPhoto(request, eventId, photoId):
    event = Event.objects.get(id=eventId)
    eventPhoto_obj = EventPhotoMaterial.objects.get(event=eventId, eventPhoto=photoId)
    eventPhoto_obj.delete()
    return render(request, 'eventMaterials.html')

def eventDeletVideo(request, eventId, videoId):
    event = Event.objects.get(id=eventId)
    videoObject = EventVideoMaterial.objects.get(event=event, eventVideo=videoId)
    videoObject.delete()
    return render(request, 'eventMaterials.html')

def eventDeletDoc(request, eventId, docId):
    event = Event.objects.get(id=eventId)
    docObject = EventDocumentMaterial.objects.get(event=event, eventDoc=docId)
    docObject.delete()
    return render(request, 'eventMaterials.html')




# send invitations
def viewInvitation(request, eventId, attendeeId):
    event = Event.objects.get(id=eventId)
    attendee = Attendees.objects.get(id=attendeeId)
    invitation = EventAttendee.objects.get(event = event, eventAttendee=attendee)

    return render(request, 'invitation.html', {'invitation': invitation})

# event report page
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Event, EventAttendance

def report(request):
    # Get all events for the dropdown
    events = Event.objects.all()
    
    if request.method == "POST":
        event_name = request.POST.get('eventSelect')
        
        if event_name:
            # Use get_object_or_404 for better error handling
            event = get_object_or_404(Event, eventName=event_name)
            attendees = EventAttendance.objects.filter(event=event)
            
            # Calculate analytics data
            total_attendees = attendees.count()
            
            # You can add more calculations here based on your models
            # For example:
            # total_revenue = sum(ticket.price for ticket in event.tickets.all())
            # satisfaction_score = attendees.aggregate(Avg('satisfaction_rating'))
            
            context = {
                'events': events,
                'selected_event': event,
                'attendees': attendees,
                'total_attendees': total_attendees,
                # Add more context variables as needed
            }
            
            return render(request, 'report.html', context)
    
    # For GET requests or if no event is selected
    context = {
        'events': events,
    }
    
    return render(request, 'report.html', context)



def printPDF(request):
    attendees = Attendees.objects.all()

def manageOrganizers(request):
    return render(request, 'manageOrganizers.html', {})
