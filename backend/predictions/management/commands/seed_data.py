import os
import pandas as pd
import numpy as np
from django.core.management.base import BaseCommand
from django.conf import settings
from predictions.models import TrainInfo, PredictionHistory

class Command(BaseCommand):
    help = 'Seeds TrainInfo and PredictionHistory from the cleaned CSV dataset'

    def handle(self, *args, **options):
        csv_path = os.path.join(settings.BASE_DIR, 'indian_railway_delay_dataset_cleaned.csv')
        
        if not os.path.exists(csv_path):
            self.stdout.write(self.style.ERROR(f"Dataset file not found at {csv_path}"))
            return

        self.stdout.write("Reading dataset CSV...")
        df = pd.read_csv(csv_path)

        # -------------------------------------------------------------
        # 1. Clear existing data
        # -------------------------------------------------------------
        self.stdout.write("Clearing existing database entries...")
        TrainInfo.objects.all().delete()
        PredictionHistory.objects.all().delete()

        # -------------------------------------------------------------
        # 2. Extract and seed unique trains (TrainInfo)
        # -------------------------------------------------------------
        self.stdout.write("Extracting unique trains...")
        
        # Deduplicate by train_no
        trains_df = df.groupby('train_no').first().reset_index()
        
        # Calculate mean of average_route_delay per train_no to seed it accurately
        avg_delays = df.groupby('train_no')['average_route_delay'].mean().to_dict()

        train_objects = []
        for _, row in trains_df.iterrows():
            train_no = str(row['train_no'])
            train_name = str(row['train_name'])
            source = str(row['source_station'])
            destination = str(row['destination_station'])
            zone = str(row['zone'])
            avg_delay = float(avg_delays.get(row['train_no'], 15.0))

            train_objects.append(
                TrainInfo(
                    train_no=train_no,
                    train_name=train_name,
                    source_station=source,
                    destination_station=destination,
                    zone=zone,
                    average_route_delay=avg_delay
                )
            )

        self.stdout.write(f"Seeding {len(train_objects)} unique trains...")
        TrainInfo.objects.bulk_create(train_objects)
        self.stdout.write(self.style.SUCCESS("✅ TrainInfo seeded successfully."))

        # -------------------------------------------------------------
        # 3. Seed prediction history from a random sample of dataset (PredictionHistory)
        # -------------------------------------------------------------
        self.stdout.write("Extracting sample predictions for dashboard history...")
        
        # Take a random sample of 500 rows to simulate historical queries
        sample_size = min(500, len(df))
        sample_df = df.sample(n=sample_size, random_state=42)

        history_objects = []
        for _, row in sample_df.iterrows():
            # Classify categories from original delay_minutes
            delay = float(row['delay_minutes'])
            if delay <= 5.0:
                cat = "On-time"
            elif delay <= 15.0:
                cat = "5 min delay"
            elif delay <= 30.0:
                cat = "15 min delay"
            else:
                cat = "30+ min delay"

            # Parse optional festival
            fest = str(row['festival']) if pd.notna(row['festival']) else 'nan'

            history_objects.append(
                PredictionHistory(
                    train_no=str(row['train_no']),
                    source_station=str(row['source_station']),
                    destination_station=str(row['destination_station']),
                    zone=str(row['zone']),
                    weather=str(row['weather']),
                    day_of_week=str(row['day_of_week']),
                    festival=fest,
                    station_congestion=str(row['station_congestion']),
                    temperature=float(row['temperature']),
                    humidity=float(row['humidity']),
                    previous_station_delay=int(row['previous_station_delay']),
                    average_route_delay=float(row['average_route_delay']),
                    predicted_delay_minutes=delay,
                    predicted_category=cat
                )
            )

        self.stdout.write(f"Seeding {len(history_objects)} history records...")
        PredictionHistory.objects.bulk_create(history_objects)
        self.stdout.write(self.style.SUCCESS(f"✅ PredictionHistory seeded successfully with {len(history_objects)} records."))
