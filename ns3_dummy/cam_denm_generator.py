# ns3_dummy/cam_denm_generator.py
"""
CAM and DENM Message Generator
Generates Cooperative Awareness Messages and Decentralized Environmental Notification Messages
"""

import random
import json
from datetime import datetime
import os

class CAMGenerator:
    """
    Cooperative Awareness Message (CAM) Generator
    CAMs are broadcast periodically (typically 10 Hz) to share vehicle status
    """
    
    def __init__(self):
        self.cam_count = 0
        self.frequency_hz = 10  # Standard CAM frequency
        
    def generate_cam(self, vehicle_id, position, speed, heading, vehicle_type="car"):
        """
        Generate a CAM message
        
        Args:
            vehicle_id: Unique vehicle identifier
            position: Tuple of (x, y) coordinates in meters
            speed: Speed in m/s
            heading: Heading in degrees (0-360)
            vehicle_type: Type of vehicle (car, bus, truck, emergency)
        
        Returns:
            Dictionary containing CAM message
        """
        
        # Vehicle dimensions based on type
        dimensions = {
            "car": {"length": 5.0, "width": 2.0, "height": 1.5},
            "bus": {"length": 12.0, "width": 2.5, "height": 3.0},
            "truck": {"length": 10.0, "width": 2.5, "height": 3.5},
            "emergency": {"length": 6.0, "width": 2.2, "height": 2.0}
        }
        
        dims = dimensions.get(vehicle_type, dimensions["car"])
        
        # Calculate additional parameters
        acceleration = random.uniform(-2.5, 2.5)  # m/s²
        yaw_rate = random.uniform(-30, 30)  # degrees/s
        
        # Position accuracy
        position_accuracy = random.uniform(0.5, 2.0)  # meters
        
        # Confidence levels (0-100%)
        speed_confidence = random.randint(90, 100)
        heading_confidence = random.randint(85, 100)
        
        cam = {
            "message_type": "CAM",
            "message_id": self.cam_count,
            "generation_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            "protocol_version": 2,
            
            # Station data
            "station_id": vehicle_id,
            "station_type": self._get_station_type(vehicle_type),
            
            # Position data
            "latitude": position[0],
            "longitude": position[1],
            "altitude_m": random.uniform(0, 50),
            "position_accuracy_m": round(position_accuracy, 2),
            
            # Movement data
            "speed_ms": round(speed, 2),
            "heading_deg": round(heading % 360, 2),
            "acceleration_ms2": round(acceleration, 2),
            "yaw_rate_deg_s": round(yaw_rate, 2),
            
            # Confidence levels
            "speed_confidence_%": speed_confidence,
            "heading_confidence_%": heading_confidence,
            
            # Vehicle dimensions
            "vehicle_length_m": dims["length"],
            "vehicle_width_m": dims["width"],
            "vehicle_height_m": dims["height"],
            
            # Additional info
            "transmission_interval_ms": 100,  # 10 Hz = 100 ms
        }
        
        self.cam_count += 1
        self._log_message(cam)
        
        return cam
    
    def _get_station_type(self, vehicle_type):
        """Map vehicle type to ETSI station type"""
        mapping = {
            "car": "passenger_car",
            "bus": "bus",
            "truck": "light_truck",
            "emergency": "emergency_vehicle"
        }
        return mapping.get(vehicle_type, "passenger_car")
    
    def _log_message(self, message):
        """Log CAM message"""
        os.makedirs('ns3_dummy', exist_ok=True)
        log_file = 'ns3_dummy/communication_logs.txt'
        with open(log_file, 'a') as f:
            f.write(f"[CAM] {json.dumps(message)}\n")


class DENMGenerator:
    """
    Decentralized Environmental Notification Message (DENM) Generator
    DENMs are event-triggered messages for hazardous situations
    """
    
    def __init__(self):
        self.denm_count = 0
        
    def generate_denm(self, vehicle_id, event_type, position, severity, 
                     cause_code=None, sub_cause_code=None):
        """
        Generate a DENM message
        
        Args:
            vehicle_id: Vehicle detecting the event
            event_type: Type of event (accident, hazard, congestion, etc.)
            position: Tuple of (x, y) coordinates
            severity: Severity level (1-10, where 10 is most severe)
            cause_code: ETSI cause code (optional)
            sub_cause_code: ETSI sub-cause code (optional)
        
        Returns:
            Dictionary containing DENM message
        """
        
        # Event type to ETSI cause code mapping
        cause_codes = {
            "accident": 2,
            "hazard": 9,
            "congestion": 1,
            "roadwork": 3,
            "adverse_weather": 17,
            "vehicle_breakdown": 91,
            "emergency_vehicle": 95
        }
        
        if cause_code is None:
            cause_code = cause_codes.get(event_type, 99)  # 99 = other
        
        # Calculate relevant area radius based on severity
        if severity >= 8:
            relevant_area_radius = 1000  # meters
            validity_duration = 1800  # 30 minutes
        elif severity >= 5:
            relevant_area_radius = 500
            validity_duration = 900  # 15 minutes
        else:
            relevant_area_radius = 300
            validity_duration = 600  # 10 minutes
        
        denm = {
            "message_type": "DENM",
            "message_id": self.denm_count,
            "generation_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            "protocol_version": 2,
            
            # Station data
            "station_id": vehicle_id,
            "originating_station": vehicle_id,
            
            # Event data
            "event_type": event_type,
            "cause_code": cause_code,
            "sub_cause_code": sub_cause_code or 0,
            
            # Position data
            "event_latitude": position[0],
            "event_longitude": position[1],
            "position_accuracy_m": round(random.uniform(1, 5), 2),
            
            # Severity and impact
            "severity": severity,
            "information_quality": random.randint(6, 10),
            
            # Relevant area
            "relevant_area_radius_m": relevant_area_radius,
            "relevant_traffic_direction": random.choice(["all", "upstream", "downstream"]),
            
            # Timing
            "detection_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            "validity_duration_s": validity_duration,
            "transmission_interval_ms": 1000,
            
            # Additional attributes
            "information_reliability": random.randint(70, 100),
            "situation_severity": self._severity_to_text(severity)
        }
        
        self.denm_count += 1
        self._log_message(denm)
        
        return denm
    
    def _severity_to_text(self, severity):
        """Convert numeric severity to text"""
        if severity >= 8:
            return "Critical"
        elif severity >= 6:
            return "Severe"
        elif severity >= 4:
            return "Moderate"
        else:
            return "Minor"
    
    def _log_message(self, message):
        """Log DENM message"""
        os.makedirs('ns3_dummy', exist_ok=True)
        log_file = 'ns3_dummy/communication_logs.txt'
        with open(log_file, 'a') as f:
            f.write(f"[DENM] {json.dumps(message)}\n")


def demo_cam_denm_generation():
    """Demo function to generate sample CAM and DENM messages"""
    print("🚗 Demonstrating CAM and DENM Generation\n")
    
    # Initialize generators
    cam_gen = CAMGenerator()
    denm_gen = DENMGenerator()
    
    # Generate sample CAMs
    print("📡 Generating CAM messages...")
    
    vehicles = [
        {"id": "car_001", "type": "car", "pos": (100.5, 200.3), "speed": 13.89, "heading": 45},
        {"id": "bus_042", "type": "bus", "pos": (150.2, 180.7), "speed": 8.33, "heading": 90},
        {"id": "emergency_999", "type": "emergency", "pos": (200.8, 220.1), "speed": 22.22, "heading": 180}
    ]
    
    for vehicle in vehicles:
        cam = cam_gen.generate_cam(
            vehicle_id=vehicle["id"],
            position=vehicle["pos"],
            speed=vehicle["speed"],
            heading=vehicle["heading"],
            vehicle_type=vehicle["type"]
        )
        print(f"   ✓ CAM from {vehicle['id']}: speed={cam['speed_ms']:.2f} m/s, heading={cam['heading_deg']:.1f}°")
    
    # Generate sample DENMs
    print("\n🚨 Generating DENM messages...")
    
    events = [
        {"vehicle": "car_001", "type": "accident", "pos": (100.5, 200.3), "severity": 8},
        {"vehicle": "bus_042", "type": "congestion", "pos": (150.2, 180.7), "severity": 5},
        {"vehicle": "car_055", "type": "hazard", "pos": (180.5, 190.2), "severity": 6}
    ]
    
    for event in events:
        denm = denm_gen.generate_denm(
            vehicle_id=event["vehicle"],
            event_type=event["type"],
            position=event["pos"],
            severity=event["severity"]
        )
        print(f"   ✓ DENM from {event['vehicle']}: {event['type']} (severity: {denm['situation_severity']})")
    
    print(f"\n✅ Generated {cam_gen.cam_count} CAM messages and {denm_gen.denm_count} DENM messages")
    print(f"📝 Logged to: ns3_dummy/communication_logs.txt")


if __name__ == "__main__":
    demo_cam_denm_generation()