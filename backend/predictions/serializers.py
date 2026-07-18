from rest_framework import serializers
from .models import PredictionHistory, TrainInfo

class PredictRequestSerializer(serializers.Serializer):
    train_no = serializers.CharField(max_length=20)
    source_station = serializers.CharField(max_length=100, required=False, allow_blank=True, default='')
    destination_station = serializers.CharField(max_length=100, required=False, allow_blank=True, default='')
    day_of_week = serializers.CharField(max_length=20, required=False, default='Monday')
    festival = serializers.CharField(max_length=50, required=False, allow_blank=True, default='nan')
    temperature = serializers.FloatField(required=False, default=25.0)
    humidity = serializers.FloatField(required=False, default=50.0)
    previous_station_delay = serializers.IntegerField(required=False, default=0)
    average_route_delay = serializers.FloatField(required=False, allow_null=True, default=None)
    journey_date = serializers.CharField(max_length=20, required=False, allow_blank=True, default='')


class PredictionHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictionHistory
        fields = '__all__'


class TrainInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainInfo
        fields = '__all__'
