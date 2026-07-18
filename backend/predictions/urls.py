from django.urls import path
from .views import PredictDelayView, DashboardStatsView, TrainSearchView

urlpatterns = [
    path('predict/', PredictDelayView.as_view(), name='predict-delay'),
    path('dashboard/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('trains/', TrainSearchView.as_view(), name='train-search'),
]
