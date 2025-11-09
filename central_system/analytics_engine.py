# central_system/analytics_engine.py
"""
Central Analytics Engine
Processes traffic, accident, and environmental data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

class AnalyticsEngine:
    """
    Central analytics engine for processing all data streams
    """
    
    def __init__(self):
        self.traffic_data = None
        self.accident_data = None
        self.air_quality_data = None
        
        print("🧠 Analytics Engine Initialized")
    
    def load_all_data(self):
        """Load all generated data"""
        try:
            self.traffic_data = pd.read_csv('data_generation/generated_data/traffic_flow.csv')
            self.traffic_data['timestamp'] = pd.to_datetime(self.traffic_data['timestamp'])
            
            self.accident_data = pd.read_csv('data_generation/generated_data/accidents.csv')
            self.accident_data['timestamp'] = pd.to_datetime(self.accident_data['timestamp'])
            
            self.air_quality_data = pd.read_csv('data_generation/generated_data/air_quality.csv')
            self.air_quality_data['timestamp'] = pd.to_datetime(self.air_quality_data['timestamp'])
            
            print("✅ All data loaded successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def detect_congestion(self, threshold_speed=20, threshold_occupancy=70):
        """
        Detect congested intersections
        
        Args:
            threshold_speed: Speed below which area is considered congested (km/h)
            threshold_occupancy: Lane occupancy above which area is congested (%)
        
        Returns:
            DataFrame of congested areas
        """
        if self.traffic_data is None:
            print("⚠️  Traffic data not loaded")
            return pd.DataFrame()
        
        # Get recent data (last hour)
        recent_cutoff = self.traffic_data['timestamp'].max() - timedelta(hours=1)
        recent_traffic = self.traffic_data[self.traffic_data['timestamp'] > recent_cutoff]
        
        # Detect congestion
        congested = recent_traffic[
            (recent_traffic['average_speed_kmh'] < threshold_speed) |
            (recent_traffic['lane_occupancy_%'] > threshold_occupancy) |
            (recent_traffic['congestion_level'] == 'High')
        ]
        
        if len(congested) > 0:
            print(f"\n🚨 Congestion Detected:")
            for _, row in congested.head(5).iterrows():
                print(f"   {row['intersection_id']}: {row['average_speed_kmh']:.1f} km/h, " 
                      f"Queue: {row['queue_length_m']:.0f}m")
        
        return congested
    
    def predict_incidents(self, risk_threshold=60):
        """
        Predict potential incident hotspots
        Simple rule-based prediction
        
        Args:
            risk_threshold: Risk score above which area is flagged (0-100)
        
        Returns:
            DataFrame of risky areas
        """
        if self.traffic_data is None:
            return pd.DataFrame()
        
        recent_cutoff = self.traffic_data['timestamp'].max() - timedelta(hours=1)
        recent_traffic = self.traffic_data[self.traffic_data['timestamp'] > recent_cutoff]
        
        # Calculate risk score
        recent_traffic['risk_score'] = (
            (recent_traffic['average_speed_kmh'] > 70).astype(int) * 30 +  # High speed
            (recent_traffic['queue_length_m'] > 100).astype(int) * 25 +     # Long queues
            (recent_traffic['congestion_level'] == 'High').astype(int) * 20 +  # Congestion
            (recent_traffic['waiting_time_s'] > 120).astype(int) * 25       # Long waits
        )
        
        risky_areas = recent_traffic[recent_traffic['risk_score'] >= risk_threshold]
        
        if len(risky_areas) > 0:
            print(f"\n⚠️  High-Risk Areas Detected:")
            for _, row in risky_areas.head(5).iterrows():
                print(f"   {row['intersection_id']}: Risk Score = {row['risk_score']}")
        
        return risky_areas
    
    def analyze_air_quality(self):
        """
        Analyze air quality and generate alerts
        
        Returns:
            List of air quality alerts
        """
        if self.air_quality_data is None:
            return []
        
        alerts = []
        
        # Get latest readings for each RSU
        latest_readings = self.air_quality_data.sort_values('timestamp').groupby('rsu_id').last()
        
        for rsu_id, row in latest_readings.iterrows():
            # Check PM2.5 (WHO guideline: 25 μg/m³ for 24-hour mean)
            if row['pm25_ugm3'] > 50:
                alerts.append({
                    'type': 'AIR_QUALITY_CRITICAL',
                    'severity': 'HIGH',
                    'rsu_id': rsu_id,
                    'parameter': 'PM2.5',
                    'value': row['pm25_ugm3'],
                    'threshold': 50,
                    'message': f"PM2.5 critically high at {rsu_id}: {row['pm25_ugm3']:.1f} μg/m³",
                    'aqi': row['aqi'],
                    'aqi_category': row['aqi_category']
                })
            elif row['pm25_ugm3'] > 25:
                alerts.append({
                    'type': 'AIR_QUALITY_WARNING',
                    'severity': 'MEDIUM',
                    'rsu_id': rsu_id,
                    'parameter': 'PM2.5',
                    'value': row['pm25_ugm3'],
                    'threshold': 25,
                    'message': f"PM2.5 above WHO guideline at {rsu_id}: {row['pm25_ugm3']:.1f} μg/m³",
                    'aqi': row['aqi'],
                    'aqi_category': row['aqi_category']
                })
            
            # Check PM10 (WHO guideline: 50 μg/m³)
            if row['pm10_ugm3'] > 100:
                alerts.append({
                    'type': 'AIR_QUALITY_CRITICAL',
                    'severity': 'HIGH',
                    'rsu_id': rsu_id,
                    'parameter': 'PM10',
                    'value': row['pm10_ugm3'],
                    'threshold': 100,
                    'message': f"PM10 critically high at {rsu_id}: {row['pm10_ugm3']:.1f} μg/m³"
                })
        
        if alerts:
            print(f"\n🌍 Air Quality Alerts ({len(alerts)}):")
            for alert in alerts[:5]:
                print(f"   [{alert['severity']}] {alert['message']}")
        
        return alerts
    
    def calculate_kpis(self):
        """
        Calculate key performance indicators
        
        Returns:
            Dictionary of KPIs
        """
        kpis = {}
        
        if self.traffic_data is not None:
            kpis['total_vehicles'] = int(self.traffic_data['vehicle_count'].sum())
            kpis['avg_speed_kmh'] = round(self.traffic_data['average_speed_kmh'].mean(), 2)
            kpis['total_intersections'] = self.traffic_data['intersection_id'].nunique()
            
            congestion_rate = (self.traffic_data['congestion_level'] == 'High').sum() / len(self.traffic_data) * 100
            kpis['congestion_rate_%'] = round(congestion_rate, 2)
            
            kpis['avg_waiting_time_s'] = round(self.traffic_data['waiting_time_s'].mean(), 2)
            kpis['avg_queue_length_m'] = round(self.traffic_data['queue_length_m'].mean(), 2)
        
        if self.accident_data is not None:
            kpis['total_incidents'] = len(self.accident_data)
            kpis['active_incidents'] = (self.accident_data['status'] == 'Active').sum()
            kpis['severe_incidents'] = (self.accident_data['severity'].isin(['Severe', 'Critical'])).sum()
            kpis['total_injuries'] = int(self.accident_data['injuries'].sum())
            kpis['avg_response_time_min'] = round(self.accident_data['emergency_response_time_min'].mean(), 2)
        
        if self.air_quality_data is not None:
            latest_air = self.air_quality_data.sort_values('timestamp').groupby('rsu_id').last()
            kpis['avg_aqi'] = int(latest_air['aqi'].mean())
            kpis['poor_air_quality_rsus'] = (latest_air['aqi'] > 100).sum()
            kpis['avg_pm25'] = round(latest_air['pm25_ugm3'].mean(), 2)
        
        return kpis
    
    def generate_report(self):
        """Generate comprehensive analytics report"""
        print("\n" + "="*80)
        print("📊 SMART CITY ANALYTICS REPORT")
        print("="*80)
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        # Load data if not already loaded
        if self.traffic_data is None:
            self.load_all_data()
        
        # Calculate KPIs
        kpis = self.calculate_kpis()
        
        print("\n🎯 KEY PERFORMANCE INDICATORS:")
        if 'total_vehicles' in kpis:
            print(f"   Total Vehicles Tracked: {kpis['total_vehicles']:,}")
            print(f"   Average Speed: {kpis['avg_speed_kmh']} km/h")
            print(f"   Congestion Rate: {kpis['congestion_rate_%']:.1f}%")
            print(f"   Average Waiting Time: {kpis['avg_waiting_time_s']:.1f} seconds")
        
        if 'total_incidents' in kpis:
            print(f"\n   Total Incidents: {kpis['total_incidents']}")
            print(f"   Active Incidents: {kpis['active_incidents']}")
            print(f"   Severe Incidents: {kpis['severe_incidents']}")
            print(f"   Average Response Time: {kpis['avg_response_time_min']:.1f} minutes")
        
        if 'avg_aqi' in kpis:
            print(f"\n   Average AQI: {kpis['avg_aqi']}")
            print(f"   Average PM2.5: {kpis['avg_pm25']} μg/m³")
            print(f"   RSUs with Poor Air Quality: {kpis['poor_air_quality_rsus']}")
        
        # Detect issues
        print("\n🔍 ISSUE DETECTION:")
        congested = self.detect_congestion()
        print(f"   Congested Areas: {len(congested)}")
        
        risky = self.predict_incidents()
        print(f"   High-Risk Areas: {len(risky)}")
        
        air_alerts = self.analyze_air_quality()
        print(f"   Air Quality Alerts: {len(air_alerts)}")
        
        print("\n" + "="*80)
        print("✅ Report generation complete")
        print("="*80 + "\n")
        
        return kpis


if __name__ == "__main__":
    # Test the analytics engine
    engine = AnalyticsEngine()
    engine.load_all_data()
    engine.generate_report()