from django.contrib import admin

# Register your models here.
from .models import State, Venue, Event, User, Subscription

@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'state', 'address')
    list_filter = ('state',)
    search_fields = ('name', 'address')

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'venue', 'start_datetime', 'is_special')
    list_filter = ('venue__state', 'is_special')
    search_fields = ('title', 'notes')
    date_hierarchy = 'start_datetime'

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'msisdn', 'city', 'is_verified', 'created_at')
    search_fields = ('msisdn', 'city')

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'state', 'venue', 'types')
    list_filter = ('types', 'state')