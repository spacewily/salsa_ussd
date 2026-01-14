from django.urls import path
from .views import ussd_handler, news_view

urlpatterns = [
    path('ussd/', ussd_handler, name='ussd'),
    path('news/', news_view, name='news'),  # optional web endpoint
]