from django.db import models
from django.core.validators import FileExtensionValidator
from django.core import validators
from django.core.exceptions import ValidationError
import qrcode
from django.core.files import File
from io import BytesIO
from django.utils import timezone

# Create your models here.
class Event(models.Model):
    eventTypes = [
        ("Commodity", "Commodity"),
        ("Board Meeting", "Board Meeting"),
        ("Others", "Others")
                  ]
    eventStatus = [
        ('Open', 'Open'), # Can be scanned
        ('Ended', 'Ended'), # Ended
    ]
    location = models.CharField(max_length=50)
    eventName = models.CharField(max_length=50)
    eventBannerHorizontal = models.ImageField(upload_to='EventBanners', blank=True, null=True)
    eventBannerVertical = models.ImageField(upload_to='EventBanners', blank=True, null=True)
    eventType = models.CharField(max_length=50, choices=eventTypes)
    eventDescription = models.TextField()
    eventStartDate = models.DateTimeField()
    eventEndDate = models.DateTimeField()
    eventInvitationPromoContent = models.TextField()
    eventStatus = models.CharField(default='Open', choices= eventStatus, max_length=50)

    def __str__(self):
        return f'{self.eventName} - {self.eventStartDate} - {self.eventEndDate}'


class EventBanners(models.Model):
    event =  models.ForeignKey(Event, on_delete=models.CASCADE)
    banner = models.FileField(
        validators=[FileExtensionValidator(allowed_extensions=['jpg','png'])]
    )
    
    def __str__(self):
        return f'{self.event.eventName} - {self.banner}'


class EventSchedule(models.Model):
    event =  models.ForeignKey(Event, on_delete=models.CASCADE)
    dateTime = models.DateTimeField(default=timezone.now())

    def clean(self):

        existing_dates = EventSchedule.objects.filter(event=self.event).order_by("dateTime")
        
        if existing_dates.exists():
            last_date = existing_dates.last().dateTime
            if self.dateTime <= last_date:
                 raise ValidationError(f"Schedule date/time must be after the last scheduled event - {last_date}.")
            
    def __str__(self):
        return f'{self.event.eventName} - {self.dateTime}'

class EventPhotoMaterial(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    eventPhoto = models.ImageField()

    class Meta:
        unique_together = ('event', 'eventPhoto')

    def __str__(self):
        return f'{self.eventPhoto}'

class EventDocumentMaterial(models.Model):
    event =  models.ForeignKey(Event, on_delete=models.CASCADE)
    eventDoc = models.FileField()

    class Meta:
        unique_together = ('event', 'eventDoc')
    
    def __str__(self):
        return f'{self.eventDoc}'

class EventVideoMaterial(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    eventVideo = models.FileField(
        validators=[FileExtensionValidator(
            allowed_extensions=['mp4', 'mov', 'avi', 'webm', 'mkv']
        )]
    )

    class Meta:
        unique_together = ('event', 'eventVideo')

    def __str__(self):
        return f'{self.eventVideo}'

class Attendees(models.Model):
    attendeeName = models.CharField(max_length=50)
    attendeeJob = models.CharField(max_length=50)
    attendeePhoneNumber = models.CharField(max_length=50)

    def __str__(self):
        return f'{self.attendeeName} - {self.attendeeJob} - {self.attendeePhoneNumber}'

class TicketTypes(models.Model):
    ticketName = models.CharField(max_length=50, default='Regular')
    ticketCode = models.CharField(max_length=50, null=True, blank=True, default= 'R')

    def save(self, *args, **kwargs):
        self.ticketCode = self.ticketName[0].upper()
        
        super().save( *args, **kwargs)

    def __str__(self):
        return f'{self.ticketName}'

class EventAttendee(models.Model):
    eventAttendee = models.ForeignKey(Attendees, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    attendeeQrCode = models.CharField(max_length=50, null=True, blank=True)
    attendeeQrCodeImage =  models.ImageField(null=True, blank=True, upload_to='qr_codes')
    ticketId = models.CharField(max_length=50, null=True,blank=True)
    ticketType = models.ForeignKey(TicketTypes, on_delete=models.CASCADE, blank=True, null=True)

    def generate_ticket_id(self):
        return f'{self.ticketType.ticketCode}-{self.event.id}-{self.eventAttendee.id}'

    def save(self, *args, **kwargs):
        self.ticketId = self.generate_ticket_id()
        qr_data = f'{self.event.id} - {self.eventAttendee.id}'
        qr_img = qrcode.make(qr_data)
        # Create an in memory file object
        buffer = BytesIO()
        qr_img.save(buffer, format='PNG')
        file_name = f'qr_{self.event.eventName}_{self.eventAttendee.attendeeName}.png'
        self.attendeeQrCodeImage.save(file_name, File(buffer), save=False)
        self.attendeeQrCode = qr_data
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.event.eventName} - {self.eventAttendee.attendeeName} - {self.ticketId}'

class EventAttendance(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    attendee = models.ForeignKey(Attendees, on_delete=models.CASCADE)
    entryTime =  models.TimeField(default=timezone.now())

    def __str__(self):
        return f'{self.event.eventName} - {self.attendee.attendeeName}'


class BoardMeeting(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(eventType = 'Board Meeting')
    
    
class BoardMeetingManager(Event):
    objects = BoardMeeting()

    class Meta:
        proxy = True

class MoM(models.Model):
    event = models.ForeignKey(BoardMeetingManager, on_delete=models.CASCADE)
    momTitle =  models.CharField(max_length=50)
    meetingConclusion = models.TextField(max_length=500, default='No Conclusion')



class MoMSubjects(models.Model):
    mom = models.ForeignKey(MoM, on_delete=models.CASCADE)
    momSubjectContent =  models.TextField(max_length=50)
    momSubjectConclusion = models.TextField()

    class Meta:
        unique_together = ('mom', 'momSubjectContent', 'momSubjectConclusion')

    # get the default values of the MoM
    def __init__(self, *args, **kwargs):
        self.momSubjectConclusion = f"Subject-{self.id}"
        self.momSubjectConclusion = f"Conclusion of Subject-{self.id}"



    
