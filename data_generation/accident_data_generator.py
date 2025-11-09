# data_generation/accident_data_generator.py
"""
Accident/Incident Data Generator
Generates realistic accident and incident scenarios
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_accident_data(num_accidents=50, time_range_hours=168):
    """
    Generate realistic accident and incident data
    
    Args:
        num_accidents: Number of incidents to generate
        time_range_hours: Time range for incidents (default: 168 = 1 week)
    
    Returns:
        DataFrame with accident data
    """
    
    print(f"🚨 Generating accident data...")
    print(f"   Number of incidents: {num_accidents}")
    print(f"   Time range: {time_range_hours} hours ({time_range_hours/24:.1f} days)")
    
    # Incident types and their probabilities
    incident_types = {
        'Collision': 0.35,
        'Breakdown': 0.25,
        'Road Hazard': 0.15,
        'Severe Weather': 0.10,
        'Road Work': 0.10,
        'Animal on Road': 0.05
    }
    
    severity_levels = ['Minor', 'Moderate', 'Severe', 'Critical']
    
    # Base coordinates (you can change these to your city)
    base_lat = 40.7128  # New York City
    base_lon = -74.0060
    
    data = []
    
    for i in range(num_accidents):
        # Random timestamp within range
        incident_time = datetime.now() - timedelta(hours=random.randint(0, time_range_hours))
        
        # Select incident type based on probabilities
        incident_type = random.choices(
            list(incident_types.keys()),
            weights=list(incident_types.values())
        )[0]
        
        # Severity based on incident type
        if incident_type == 'Collision':
            severity = random.choices(
                severity_levels,
                weights=[0.4, 0.35, 0.20, 0.05]  # More likely to be minor/moderate
            )[0]
            vehicles_involved = random.randint(2, 4)
            injuries = random.randint(0, vehicles_involved * 2) if severity in ['Severe', 'Critical'] else random.randint(0, 1)
        elif incident_type == 'Breakdown':
            severity = random.choice(['Minor', 'Moderate'])
            vehicles_involved = 1
            injuries = 0
        elif incident_type == 'Severe Weather':
            severity = random.choice(['Moderate', 'Severe'])
            vehicles_involved = random.randint(0, 5)
            injuries = 0
        else:
            severity = random.choice(['Minor', 'Moderate'])
            vehicles_involved = random.randint(0, 2)
            injuries = 0
        
        # Emergency response time (varies by severity)
        if severity == 'Critical':
            response_time = random.uniform(3, 8)
        elif severity == 'Severe':
            response_time = random.uniform(5, 15)
        elif severity == 'Moderate':
            response_time = random.uniform(10, 25)
        else:
            response_time = random.uniform(15, 40)
        
        # Clearance time
        if severity == 'Critical':
            clearance_time = random.uniform(90, 240)
        elif severity == 'Severe':
            clearance_time = random.uniform(45, 120)
        elif severity == 'Moderate':
            clearance_time = random.uniform(20, 60)
        else:
            clearance_time = random.uniform(10, 30)
        
        # Road closure (more likely for severe incidents)
        road_closure = severity in ['Severe', 'Critical'] and random.random() > 0.3
        
        # Location
        junction_id = random.randint(1, 50)
        latitude = base_lat + random.uniform(-0.05, 0.05)
        longitude = base_lon + random.uniform(-0.05, 0.05)
        
        # Weather conditions
        weather_conditions = random.choice([
            'Clear', 'Clear', 'Clear', 'Cloudy', 'Rain', 'Rain', 'Fog', 'Snow'
        ])
        
        # Road conditions
        road_conditions = random.choice([
            'Dry', 'Dry', 'Dry', 'Wet', 'Wet', 'Icy', 'Slippery'
        ])
        
        # Traffic density at time of incident
        traffic_density = random.choice([
            'Light', 'Light', 'Moderate', 'Moderate', 'Heavy', 'Heavy'
        ])
        
        record = {
            'incident_id': f'INC_{i+1:04d}',
            'timestamp': incident_time,
            'location': f'Junction_{junction_id}',
            'latitude': round(latitude, 6),
            'longitude': round(longitude, 6),
            'incident_type': incident_type,
            'severity': severity,
            'vehicles_involved': vehicles_involved,
            'injuries': injuries,
            'fatalities': 1 if (severity == 'Critical' and random.random() > 0.7) else 0,
            'emergency_response_time_min': round(response_time, 2),
            'clearance_time_min': round(clearance_time, 2),
            'road_closure': road_closure,
            'lanes_blocked': random.randint(1, 3) if road_closure else 0,
            'weather_conditions': weather_conditions,
            'road_conditions': road_conditions,
            'traffic_density': traffic_density,
            'estimated_delay_min': round(clearance_time * random.uniform(0.5, 2), 2),
            'police_dispatched': severity in ['Moderate', 'Severe', 'Critical'],
            'ambulance_dispatched': injuries > 0,
            'fire_service_dispatched': severity == 'Critical' and random.random() > 0.5,
            'status': random.choice(['Active', 'Cleared', 'Under Investigation'])
        }
        
        data.append(record)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    df = df.sort_values('timestamp', ascending=False).reset_index(drop=True)
    
    # Ensure output directory exists
    os.makedirs('data_generation/generated_data', exist_ok=True)
    
    # Save to CSV
    output_file = 'data_generation/generated_data/accidents.csv'
    df.to_csv(output_file, index=False)
    
    print(f"✅ Generated {len(df)} incident records")
    print(f"   Saved to: {output_file}")
    
    # Print summary statistics
    print("\n📊 Summary Statistics:")
    print(f"   By Type:")
    for inc_type, count in df['incident_type'].value_counts().items():
        print(f"      - {inc_type}: {count}")
    
    print(f"\n   By Severity:")
    for severity, count in df['severity'].value_counts().items():
        print(f"      - {severity}: {count}")
    
    print(f"\n   Total injuries: {df['injuries'].sum()}")
    print(f"   Total fatalities: {df['fatalities'].sum()}")
    print(f"   Road closures: {df['road_closure'].sum()}")
    print(f"   Average response time: {df['emergency_response_time_min'].mean():.2f} min")
    print(f"   Average clearance time: {df['clearance_time_min'].mean():.2f} min")
    
    return df


if __name__ == "__main__":
    # Generate 50 incidents over the past week
    df = generate_accident_data(
        num_accidents=50,
        time_range_hours=168  # 1 week
    )
    
    print("\n✅ Accident data generation complete!")
    print(f"📁 Check file: data_generation/generated_data/accidents.csv")