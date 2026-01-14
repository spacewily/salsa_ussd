from django.db import models

# Create your models here.
class State(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Venue(models.Model):
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='venues')
    name = models.CharField(max_length=150)
    address = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        unique_together = ('state', 'name')

    def __str__(self):
        return f'{self.name} ({self.state.name})'

class Event(models.Model):
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name='events')
    title = models.CharField(max_length=200)
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField(null=True, blank=True)
    is_special = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f'{self.title} @ {self.venue.name}'

class User(models.Model):
    msisdn = models.CharField(max_length=20, unique=True)  # phone number
    name = models.CharField(max_length=120, blank=True)
    city = models.CharField(max_length=120, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.msisdn

class Subscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions')
    state = models.ForeignKey(State, on_delete=models.CASCADE, null=True, blank=True)
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, null=True, blank=True)
    types = models.CharField(max_length=100, default='events,news')  # comma-separated

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'state', 'venue'], name='uniq_user_state_venue'
            )
        ]

    def __str__(self):
        target = self.venue.name if self.venue else (self.state.name if self.state else 'All')
        return f'{self.user.msisdn} -> {target} ({self.types})'