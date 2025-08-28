# from django.db import models
# from django.contrib.auth.models import Group, Permission, User, AbstractUser
# from eventManagement.models import Event

# organizers_group, _ = Group.objects.get_or_create(name='Organizers')
# admin_group, _ = Group.objects.get_or_create(name='Admins')
# board_secretary_group, _ = Group.objects.get_or_create(name='Board Secretary')

# class CustomUser(AbstractUser):
#     USER_TYPES = (
#         ('organizer', 'Organizer'),
#         ('admin', 'Admin'),
#         ('board_secretary', 'Board Secretary')
#     )

#     user_type = models.CharField(max_length=50, choices= USER_TYPES)

# # Custom Model 
# class OrganizerManager(models.Manager):
#     def get_queryset(self):
#         return super().get_queryset().filter(user_type='organizer')
    
# class Organizer(CustomUser):
#     objects = OrganizerManager()

#     class Meta:
#         proxy = True
    
# # Oragnizers --> get assigned to events
# class EventOragnizers(models.Model):
#     event =  models.ForeignKey(Event, on_delete=models.CASCADE)
#     organizer = models.ForeignKey(Organizer, on_delete=models.CASCADE)


