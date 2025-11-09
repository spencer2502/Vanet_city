# data_generation/sensor_data_generator.py
"""
Air Quality Sensor Data Generator
Generates realistic environmental sensor data from RSUs
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_air_quality_data(duration_hours=24, interval_minutes=15, num_rsus=10):
    """
    Generate realistic air quality sensor data
    
    Args:
        duration_hours: Duration of data to generate
        interval_minutes: Measurement interval (default: 15 minutes)
        num_rsus: Number of RSUs with air quality sensors
    
    Returns:
        DataFrame with air quality data
    """
    
    print(f"🌍 Generating air quality data...")
    print(f"   Duration: {duration_hours} hours")
    print(f"   Interval: {interval_minutes} minutes")
    print(f"   RSUs with sensors: {num_rsus}")
    
    # Create timestamps
    start_time = datetime.now() - timedelta(hours=duration_hours)
    timestamps = pd.date_range(
        start=start_time,
        periods=duration_hours * (60 // interval_minutes),
        freq=f'{interval_minutes}min'
    )
    
    data = []
    
    for rsu_id in range(num_rsus):
        for ts in timestamps:
            hour = ts.hour
            
            # Pollution patterns based on time of day
            # Higher pollution during rush hours due to traffic
            if 7 <= hour <= 9 or 17 <= hour <= 19:  # Rush hours
                pm25_base = random.uniform(45, 65)
                pm10_base = random.uniform(65, 90)
                no2_base = random.uniform(60, 90)
                co_base = random.uniform(2.0, 4.0)
            elif 12 <= hour <= 14:  # Lunch time
                pm25_base = random.uniform(38, 50)
                pm10_base = random.uniform(55, 75)
                no2_base = random.uniform(45, 70)
                co_base = random.uniform(1.5, 2.5)
            elif 22 <= hour or hour <= 5:  # Night time
                pm25_base = random.uniform(20, 35)
                pm10_base = random.uniform(35, 50)
                no2_base = random.uniform(20, 40)
                co_base = random.uniform(0.5, 1.5)
            else:  # Normal daytime
                pm25_base = random.uniform(30, 45)
                pm10_base = random.uniform(45, 65)
                no2_base = random.uniform(35, 60)
                co_base = random.uniform(1.0, 2.5)
            
            # Add location-specific variation
            location_factor = 1.0 + (rsu_id % 3) * 0.2
            
            # Add random noise
            pm25 = pm25_base * location_factor + random.uniform(-8, 8)
            pm10 = pm10_base * location_factor + random.uniform(-12, 12)
            no2 = no2_base * location_factor + random.uniform(-10, 10)
            co = co_base * location_factor + random.uniform(-0.5, 0.5)
            
            # Ensure non-negative values
            pm25 = max(5, pm25)
            pm10 = max(10, pm10)
            no2 = max(5, no2)
            co = max(0.1, co)
            
            # Temperature and humidity
            if 10 <= hour <= 16:
                temp_base = random.uniform(22, 32)
            elif 6 <= hour <= 9 or 17 <= hour <= 20:
                temp_base = random.uniform(18, 25)
            else:
                temp_base = random.uniform(12, 20)
            
            temperature = temp_base + random.uniform(-3, 3)
            
            # Humidity (inverse relationship with temperature)
            humidity = 100 - (temperature * 2) + random.uniform(-15, 15)
            humidity = max(30, min(95, humidity))
            
            # Calculate AQI based on PM2.5
            if pm25 <= 12:
                aqi = (50 / 12) * pm25
                aqi_category = 'Good'
            elif pm25 <= 35.4:
                aqi = 50 + ((100 - 50) / (35.4 - 12)) * (pm25 - 12)
                aqi_category = 'Moderate'
            elif pm25 <= 55.4:
                aqi = 100 + ((150 - 100) / (55.4 - 35.4)) * (pm25 - 35.4)
                aqi_category = 'Unhealthy for Sensitive Groups'
            elif pm25 <= 150.4:
                aqi = 150 + ((200 - 150) / (150.4 - 55.4)) * (pm25 - 55.4)
                aqi_category = 'Unhealthy'
            else:
                aqi = 200 + ((300 - 200) / (250.4 - 150.4)) * min(pm25 - 150.4, 100)
                aqi_category = 'Very Unhealthy'
            
            record = {
                'timestamp': ts,
                'rsu_id': f'RSU_{rsu_id}',
                'pm25_ugm3': round(pm25, 2),
                'pm10_ugm3': round(pm10, 2),
                'no2_ppb': round(no2, 2),
                'co_ppm': round(co, 2),
                'o3_ppb': round(random.uniform(20, 60), 2),
                'so2_ppb': round(random.uniform(5, 25), 2),
                'temperature_c': round(temperature, 2),
                'humidity_%': round(humidity, 2),
                'pressure_hpa': round(random.uniform(1005, 1025), 2),
                'wind_speed_ms': round(random.uniform(0, 8), 2),
                'aqi': int(aqi),
                'aqi_category': aqi_category,
                'sensor_status': random.choice(['Normal', 'Normal', 'Normal', 'Calibrating']),
                'data_quality': random.choice(['Good', 'Good', 'Good', 'Fair'])
            }
            
            data.append(record)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    df = df.sort_values(['rsu_id', 'timestamp']).reset_index(drop=True)
    
    # Ensure output directory exists
    os.makedirs('data_generation/generated_data', exist_ok=True)
    
    # Save to CSV
    output_file = 'data_generation/generated_data/air_quality.csv'
    df.to_csv(output_file, index=False)
    
    print(f"✅ Generated {len(df)} air quality records")
    print(f"   Saved to: {output_file}")
    
    # Print summary statistics
    print("\n📊 Summary Statistics:")
    print(f"   Average PM2.5: {df['pm25_ugm3'].mean():.2f} μg/m³")
    print(f"   Average PM10: {df['pm10_ugm3'].mean():.2f} μg/m³")
    print(f"   Average NO2: {df['no2_ppb'].mean():.2f} ppb")
    print(f"   Average CO: {df['co_ppm'].mean():.2f} ppm")
    print(f"   Average Temperature: {df['temperature_c'].mean():.2f}°C")
    print(f"   Average Humidity: {df['humidity_%'].mean():.2f}%")
    print(f"   Average AQI: {df['aqi'].mean():.0f}")
    
    print(f"\n   AQI Category Distribution:")
    for category, count in df['aqi_category'].value_counts().items():
        print(f"      - {category}: {count} ({count/len(df)*100:.1f}%)")
    
    # WHO Guideline comparisons
    pm25_exceeds = (df['pm25_ugm3'] > 25).sum()
    pm10_exceeds = (df['pm10_ugm3'] > 50).sum()
    
    print(f"\n   WHO Guideline Exceedances:")
    print(f"      - PM2.5 > 25 μg/m³: {pm25_exceeds} ({pm25_exceeds/len(df)*100:.1f}%)")
    print(f"      - PM10 > 50 μg/m³: {pm10_exceeds} ({pm10_exceeds/len(df)*100:.1f}%)")
    
    return df


if __name__ == "__main__":
    # Generate 24 hours of data with 15-minute intervals
    df = generate_air_quality_data(
        duration_hours=24,
        interval_minutes=15,
        num_rsus=10
    )
    
    print("\n✅ Air quality data generation complete!")
    print(f"📁 Check file: data_generation/generated_data/air_quality.csv")