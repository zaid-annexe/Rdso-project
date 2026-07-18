from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from predictions.models import TrainInfo, PredictionHistory
from predictions.ml_loader import predict_train_delay, get_ml_assets

class MLModelTests(TestCase):
    def test_model_loading(self):
        """Verify that the XGBoost Booster and Joblib label encoders load successfully."""
        booster, encoders = get_ml_assets()
        self.assertIsNotNone(booster)
        self.assertIn('zone', encoders)
        self.assertIn('weather', encoders)

    def test_delay_prediction(self):
        """Test prediction output format and mapping thresholds."""
        test_payload = {
            'zone': 'NR',
            'weather': 'Clear',
            'day_of_week': 'Monday',
            'festival': 'nan',
            'station_congestion': 'Low',
            'temperature': 28.5,
            'humidity': 60.0,
            'previous_station_delay': 10,
            'average_route_delay': 15.0
        }
        res = predict_train_delay(test_payload)
        self.assertIn('predicted_delay_minutes', res)
        self.assertIn('predicted_category', res)
        self.assertIsInstance(res['predicted_delay_minutes'], float)
        self.assertIn(res['predicted_category'], ["On-time", "5 min delay", "15 min delay", "30+ min delay"])


class APIEndpointTests(APITestCase):
    def setUp(self):
        # Create a sample train profile
        self.train = TrainInfo.objects.create(
            train_no="12301",
            train_name="Howrah Rajdhani",
            source_station="Howrah Jn",
            destination_station="New Delhi",
            zone="ER",
            average_route_delay=20.5
        )

    def test_predict_delay_endpoint(self):
        """Test POST request to predict/ endpoint with valid inputs."""
        url = reverse('predict-delay')
        data = {
            "train_no": "12301",
            "current_station": "CNB",
            "weather": "Rain",
            "day_of_week": "Friday",
            "temperature": 22.0,
            "humidity": 85.0,
            "previous_station_delay": 5
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['train_no'], "12301")
        self.assertEqual(response.data['train_name'], "Howrah Rajdhani")
        self.assertIn('predicted_delay_minutes', response.data)
        self.assertIn('predicted_category', response.data)
        
        # Verify it was logged to history
        self.assertEqual(PredictionHistory.objects.count(), 1)
        record = PredictionHistory.objects.first()
        self.assertEqual(record.train_no, "12301")
        self.assertEqual(record.weather, "Rain")

    def test_dashboard_stats_endpoint(self):
        """Test GET request to dashboard/ endpoint aggregates stats."""
        # Create some prediction history records
        PredictionHistory.objects.create(
            train_no="12301", source_station="A", destination_station="B",
            zone="ER", weather="Clear", day_of_week="Monday", festival="nan",
            station_congestion="Low", temperature=25.0, humidity=50.0,
            previous_station_delay=0, average_route_delay=10.0,
            predicted_delay_minutes=4.2, predicted_category="On-time"
        )
        PredictionHistory.objects.create(
            train_no="12622", source_station="C", destination_station="D",
            zone="SR", weather="Storm", day_of_week="Tuesday", festival="nan",
            station_congestion="High", temperature=29.0, humidity=90.0,
            previous_station_delay=45, average_route_delay=35.0,
            predicted_delay_minutes=55.0, predicted_category="30+ min delay"
        )

        url = reverse('dashboard-stats')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_predictions'], 2)
        self.assertEqual(response.data['average_delay'], 29.6)
        self.assertIn('On-time', response.data['delay_categories'])
        self.assertIn('30+ min delay', response.data['delay_categories'])
        self.assertEqual(len(response.data['zone_delay_heatmap']), 2)
        self.assertEqual(len(response.data['most_delayed_routes']), 2)

    def test_train_search_endpoint(self):
        """Test GET request to trains/ autocomplete endpoint."""
        url = reverse('train-search')
        
        # Search by number
        response = self.client.get(url, {'q': '123'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['train_name'], "Howrah Rajdhani")

        # Search by name (case-insensitive)
        response = self.client.get(url, {'q': 'rajdhani'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        
        # Empty query
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
