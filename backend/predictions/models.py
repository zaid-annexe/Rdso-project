from django.db import models

class TrainInfo(models.Model):
    train_no = models.CharField(max_length=20, unique=True)
    train_name = models.CharField(max_length=100)
    source_station = models.CharField(max_length=100)
    destination_station = models.CharField(max_length=100)
    zone = models.CharField(max_length=20)
    average_route_delay = models.FloatField(default=0.0)

    def __str__(self):
        return f"{self.train_no} - {self.train_name}"


class PredictionHistory(models.Model):
    train_no = models.CharField(max_length=20)
    source_station = models.CharField(max_length=100)
    destination_station = models.CharField(max_length=100)
    zone = models.CharField(max_length=20)
    weather = models.CharField(max_length=20)
    day_of_week = models.CharField(max_length=20)
    festival = models.CharField(max_length=50, null=True, blank=True)
    station_congestion = models.CharField(max_length=20)
    temperature = models.FloatField()
    humidity = models.FloatField()
    previous_station_delay = models.IntegerField()
    average_route_delay = models.FloatField()
    predicted_delay_minutes = models.FloatField()
    predicted_category = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.train_no} -> {self.predicted_category} ({self.predicted_delay_minutes:.1f} mins)"
