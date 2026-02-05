from django.urls import path
from . import views

app_name = 'withdrawals'

urlpatterns = [
    path('', views.withdrawals_view, name='withdrawals'),
    path('request/', views.request_withdrawal, name='request'),
]
