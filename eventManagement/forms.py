from django import forms
from .models import Attendees, EventAttendee, Event, EventSchedule
from .models import EventDocumentMaterial, EventAttendance, EventVideoMaterial, EventPhotoMaterial, MoMSubjects, MoM
from django.forms import inlineformset_factory

# Create event
class EventCreation(forms.ModelForm):
    attendees_file = forms.FileField(
        required=False,
        label = "Upload Attendees (Excel)",
        help_text = "Upload an excel file with attendee data"
    )

    class Meta:
        model =  Event
        fields = '__all__'
        widgets = {
            'eventStartDate': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'eventEndDate': forms.DateTimeInput(attrs={'type': 'datetime-local'})
        }

# Event Schedule Inline form that will be connected to the event
class EventScheduleForm(forms.ModelForm):
    
    class Meta:
        model = EventSchedule
        fields = ['dateTime']
        widgets = {
            'dateTime': forms.DateTimeInput(attrs={'type':'datetime-local'})
        }

EventScheduleInlineForm = inlineformset_factory(
    Event, EventSchedule, form=EventScheduleForm, extra=2,can_delete=True
)

class UploadEventPhotos(forms.ModelForm):
    class Meta:
        model = EventPhotoMaterial
        fields = ['event','eventPhoto']

# upload event Videos
class UploadEventVideos(forms.ModelForm):
    class Meta:
        model = EventVideoMaterial
        fields = ['event', 'eventVideo']

# upload event Documents

class AddEventAttendee(forms.Form):
    attendee_name = forms.ModelChoiceField(
        queryset=Attendees.objects.all(),
        empty_label="Select Attendee",
        label="Attendee"
    )
    attendee_job = forms.CharField(max_length=50)
    attendee_phone_number = forms.CharField(max_length=50)
    excel_file = forms.FileField(required=False, label='upload excel file')



class UploadEventDoc(forms.ModelForm):
    class Meta:
        model = EventDocumentMaterial
        fields = ['event', 'eventDoc']

class AddAttendee(forms.ModelForm):
    class Meta:
        model = Attendees
        fields = ['attendeeName', 'attendeeJob', 'attendeePhoneNumber']

# Register attendee
class AttendeeRegistrationForm(forms.ModelForm):
    class Meta:
        model = Attendees
        fields = ['attendeeName', 'attendeeJob', 'attendeePhoneNumber']
    
class EventAttendanceForm(forms.Form):
    attendee = forms.ModelChoiceField(queryset=EventAttendee.objects.none())

    # Show only the attendees that havent attended yet
    def __init__(self, *args, **kwargs):
        event = kwargs.pop('event', None)
        super().__init__(*args, **kwargs) # initialize the form nornal
        
        eventObj = Event.objects.get(id=event)
        eventAttendees = EventAttendee.objects.filter(event=eventObj).values_list('attendees_id', flat=True)
        attendedAttendees = EventAttendance.objects.filter(event=event)
        requireAttendance = eventAttendees.exclude(id__in=attendedAttendees)




class MOM(forms.ModelForm):
    class Meta:
        model = MoM
        fields = '__all__'

class BoardMeetingMinutesForm(forms.ModelForm):  
    class Meta:
        model = MoMSubjects
        fields = ['momSubjectContent', 'momSubjectConclusion']

MoMInlineForm = inlineformset_factory(MoM, MoMSubjects, form=BoardMeetingMinutesForm, extra=2)