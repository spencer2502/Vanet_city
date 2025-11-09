# data_generation/traffic_data_generator.py
"""
Traffic Flow Data Generator
Generates realistic traffic flow data with rush hour patterns
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_traffic_flow_data(duration_hours=24, interval_minutes=5, num_intersections=10):
    """
    Generate realistic traffic flow data
    
    Args:
        duration_hours: How many hours of data to generate
        interval_minutes: Data point interval (default: 5 minutes)
        num_intersections: Number of intersections to simulate
    
    Returns:
        DataFrame with traffic flow data
    """
    
    print(f"🚗 Generating traffic flow data...")
    print(f"   Duration: {duration_hours} hours")
    print(f"   Interval: {interval_minutes} minutes")
    print(f"   Intersections: {num_intersections}")
    
    # Create timestamps
    start_time = datetime.now() - timedelta(hours=duration_hours)
    timestamps = pd.date_range(
        start=start_time,
        periods=duration_hours * (60 // interval_minutes),
        freq=f'{interval_minutes}min'
    )
    
    data = []
    
    for ts in timestamps:
        hour = ts.hour
        day_of_week = ts.weekday()  # 0=Monday, 6=Sunday
        
        # Generate data for each intersection
        for intersection_id in range(1, num_intersections + 1):
            
            # Rush hour patterns
            if 7 <= hour <= 9:  # Morning rush
                base_volume = random.randint(800, 1200)
                congestion_level = random.choice(['High', 'High', 'Medium'])
                avg_speed = random.uniform(15, 30)
            elif 17 <= hour <= 19:  # Evening rush
                base_volume = random.randint(900, 1300)
                congestion_level = random.choice(['High', 'High', 'Medium'])
                avg_speed = random.uniform(12, 28)
            elif 12 <= hour <= 14:  # Lunch time
                base_volume = random.randint(500, 800)
                congestion_level = random.choice(['Medium', 'Medium', 'Low'])
                avg_speed = random.uniform(30, 45)
            elif 22 <= hour or hour <= 5:  # Night time
                base_volume = random.randint(50, 200)
                congestion_level = 'Low'
                avg_speed = random.uniform(50, 70)
            else:  # Normal hours
                base_volume = random.randint(300, 600)
                congestion_level = random.choice(['Low', 'Medium'])
                avg_speed = random.uniform(35, 55)
            
            # Weekend adjustment
            if day_of_week >= 5:  # Saturday or Sunday
                base_volume = int(base_volume * 0.7)
                avg_speed *= 1.2
            
            # Add randomness
            vehicle_count = max(0, base_volume + random.randint(-100, 100))
            
            # Calculate queue length based on congestion
            if congestion_level == 'High':
                queue_length = random.uniform(80, 150)
                waiting_time = random.uniform(60, 180)
            elif congestion_level == 'Medium':
                queue_length = random.uniform(30, 80)
                waiting_time = random.uniform(30, 90)
            else:
                queue_length = random.uniform(0, 30)
                waiting_time = random.uniform(5, 40)
            
            # Create record
            record = {
                'timestamp': ts,
                'intersection_id': f'INT_{intersection_id}',
                'vehicle_count': vehicle_count,
                'average_speed_kmh': round(avg_speed, 2),
                'congestion_level': congestion_level,
                'queue_length_m': round(queue_length, 2),
                'waiting_time_s': round(waiting_time, 2),
                'lane_occupancy_%': round(random.uniform(20, 95), 2),
                'throughput_veh_per_hour': int(vehicle_count * (60 / interval_minutes))
            }
            
            data.append(record)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Ensure output directory exists
    os.makedirs('data_generation/generated_data', exist_ok=True)
    
    # Save to CSV
    output_file = 'data_generation/generated_data/traffic_flow.csv'
    df.to_csv(output_file, index=False)
    
    print(f"✅ Generated {len(df)} traffic flow records")
    print(f"   Saved to: {output_file}")
    print(f"   Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    
    # Print summary statistics
    print("\n📊 Summary Statistics:")
    print(f"   Total vehicles: {df['vehicle_count'].sum():,}")
    print(f"   Average speed: {df['average_speed_kmh'].mean():.2f} km/h")
    print(f"   Congestion breakdown:")
    print(f"      - High: {(df['congestion_level'] == 'High').sum()} records")
    print(f"      - Medium: {(df['congestion_level'] == 'Medium').sum()} records")
    print(f"      - Low: {(df['congestion_level'] == 'Low').sum()} records")
    
    return df


if __name__ == "__main__":
    # Generate 24 hours of data with 5-minute intervals
    df = generate_traffic_flow_data(
        duration_hours=24,
        interval_minutes=5,
        num_intersections=10
    )
    
    print("\n✅ Traffic data generation complete!")
    print(f"📁 Check file: data_generation/generated_data/traffic_flow.csv")