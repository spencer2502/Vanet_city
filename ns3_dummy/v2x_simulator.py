# ns3_dummy/v2x_simulator.py
"""
Dummy NS-3 V2X Communication Simulator
Simulates V2V and V2I communication with realistic metrics
"""

import time
import random
import json
from datetime import datetime
import os
import math

class V2XSimulator:
    """
    Simulates NS-3 V2X communication layer
    Generates realistic-looking V2V and V2I messages
    """
    
    def __init__(self, protocol="802.11p"):
        self.protocol = protocol
        self.frequency = 5.9  # GHz
        self.tx_power = 20  # dBm
        self.active_connections = {}
        self.message_count = {
            'V2V': 0,
            'V2I': 0,
            'CAM': 0,
            'DENM': 0
        }
        
        print("🔥 NS-3 V2X Simulator Initialized")
        print(f"   Protocol: {self.protocol}")
        print(f"   Frequency: {self.frequency} GHz")
        print(f"   TX Power: {self.tx_power} dBm")
        
        # Ensure log directory exists
        os.makedirs('ns3_dummy', exist_ok=True)
        
        # Clear previous logs
        log_file = 'ns3_dummy/communication_logs.txt'
        if os.path.exists(log_file):
            os.remove(log_file)
    
    def calculate_distance(self, pos1, pos2):
        """Calculate Euclidean distance between two positions"""
        return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)
    
    def calculate_pathloss(self, distance, frequency=5.9):
        """
        Calculate path loss using simplified model
        Based on ITU-R P.1411 model for urban areas
        """
        if distance < 1:
            distance = 1
        
        # Path loss exponent for urban area
        n = 3.0
        # Reference distance (1 meter)
        d0 = 1.0
        # Path loss at reference distance
        PL_d0 = 20 * math.log10((4 * math.pi * d0 * frequency * 1e9) / (3e8))
        
        # Path loss
        PL = PL_d0 + 10 * n * math.log10(distance / d0)
        
        return PL
    
    def simulate_v2v_communication(self, vehicle1_id, vehicle2_id, distance):
        """
        Simulate V2V message exchange between two vehicles
        """
        # Calculate realistic latency based on distance and protocol
        base_latency = 10 if self.protocol == "802.11p" else 15  # ms
        distance_latency = distance * 0.1
        processing_delay = random.uniform(2, 5)
        latency = base_latency + distance_latency + processing_delay
        
        # Calculate packet loss based on distance
        # 802.11p has ~300m range, loss increases with distance
        if distance < 150:
            packet_loss = random.uniform(0, 3)
        elif distance < 250:
            packet_loss = random.uniform(2, 8)
        elif distance < 350:
            packet_loss = random.uniform(5, 15)
        else:
            packet_loss = random.uniform(10, 30)
        
        # Calculate throughput (decreases with distance)
        max_throughput = 6  # Mbps for 802.11p
        throughput = max(0.5, max_throughput * (1 - distance / 400))
        
        # Calculate RSSI (Received Signal Strength Indicator)
        pathloss = self.calculate_pathloss(distance)
        rssi = self.tx_power - pathloss + random.uniform(-3, 3)
        
        # Calculate SNR (Signal-to-Noise Ratio)
        noise_floor = -95  # dBm
        snr = rssi - noise_floor
        
        message = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            "type": "V2V",
            "protocol": self.protocol,
            "from": vehicle1_id,
            "to": vehicle2_id,
            "distance_m": round(distance, 2),
            "latency_ms": round(latency, 2),
            "packet_loss_%": round(packet_loss, 2),
            "throughput_mbps": round(throughput, 2),
            "rssi_dbm": round(rssi, 2),
            "snr_db": round(snr, 2),
            "channel_busy_%": round(random.uniform(20, 70), 2),
            "retransmissions": random.randint(0, 3)
        }
        
        self.message_count['V2V'] += 1
        self._log_communication(message)
        return message
    
    def simulate_v2i_communication(self, vehicle_id, rsu_id, distance):
        """
        Simulate V2I message exchange between vehicle and RSU
        """
        # V2I typically has better connectivity than V2V
        base_latency = 8 if self.protocol == "802.11p" else 12  # ms
        distance_latency = distance * 0.05
        processing_delay = random.uniform(1, 3)
        latency = base_latency + distance_latency + processing_delay
        
        # Packet loss (RSUs have better antennas)
        if distance < 200:
            packet_loss = random.uniform(0, 2)
        elif distance < 300:
            packet_loss = random.uniform(1, 5)
        else:
            packet_loss = random.uniform(3, 12)
        
        # Throughput
        max_throughput = 10  # Mbps
        throughput = max(1, max_throughput * (1 - distance / 500))
        
        # RSSI
        pathloss = self.calculate_pathloss(distance)
        rssi = (self.tx_power + 5) - pathloss + random.uniform(-2, 2)  # RSU has better antenna
        
        # SNR
        noise_floor = -95
        snr = rssi - noise_floor
        
        message = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            "type": "V2I",
            "protocol": self.protocol,
            "from": vehicle_id,
            "to": rsu_id,
            "distance_m": round(distance, 2),
            "latency_ms": round(latency, 2),
            "packet_loss_%": round(packet_loss, 2),
            "throughput_mbps": round(throughput, 2),
            "rssi_dbm": round(rssi, 2),
            "snr_db": round(snr, 2),
            "handover_count": random.randint(0, 2),
            "connection_quality": self._get_quality_level(rssi)
        }
        
        self.message_count['V2I'] += 1
        self._log_communication(message)
        return message
    
    def _get_quality_level(self, rssi):
        """Determine connection quality based on RSSI"""
        if rssi > -60:
            return "Excellent"
        elif rssi > -70:
            return "Good"
        elif rssi > -80:
            return "Fair"
        else:
            return "Poor"
    
    def _log_communication(self, message):
        """Log communication message to file"""
        log_file = 'ns3_dummy/communication_logs.txt'
        with open(log_file, 'a') as f:
            f.write(f"[NS-3] {json.dumps(message)}\n")
    
    def get_statistics(self):
        """Get current communication statistics"""
        return {
            "total_messages": sum(self.message_count.values()),
            "v2v_messages": self.message_count['V2V'],
            "v2i_messages": self.message_count['V2I'],
            "cam_messages": self.message_count['CAM'],
            "denm_messages": self.message_count['DENM'],
            "protocol": self.protocol,
            "frequency_ghz": self.frequency
        }
    
    def print_statistics(self):
        """Print communication statistics"""
        stats = self.get_statistics()
        print("\n📊 V2X Communication Statistics:")
        print(f"   Total Messages: {stats['total_messages']}")
        print(f"   V2V Messages: {stats['v2v_messages']}")
        print(f"   V2I Messages: {stats['v2i_messages']}")
        print(f"   CAM Messages: {stats['cam_messages']}")
        print(f"   DENM Messages: {stats['denm_messages']}")


def run_continuous_simulation(duration_seconds=60):
    """
    Run continuous V2X simulation
    """
    simulator = V2XSimulator(protocol="802.11p")
    
    print(f"\n🚀 Starting continuous simulation for {duration_seconds} seconds...")
    print("   Generating V2V and V2I messages...\n")
    
    start_time = time.time()
    
    try:
        while (time.time() - start_time) < duration_seconds:
            # Simulate random V2V communication
            vehicle1 = f"vehicle_{random.randint(1, 100)}"
            vehicle2 = f"vehicle_{random.randint(1, 100)}"
            distance = random.uniform(10, 300)
            
            simulator.simulate_v2v_communication(vehicle1, vehicle2, distance)
            
            # Simulate random V2I communication
            vehicle = f"vehicle_{random.randint(1, 100)}"
            rsu = f"RSU_{random.randint(0, 9)}"
            distance = random.uniform(20, 400)
            
            simulator.simulate_v2i_communication(vehicle, rsu, distance)
            
            # Small delay between messages
            time.sleep(0.5)
            
            # Print progress every 10 seconds
            elapsed = time.time() - start_time
            if int(elapsed) % 10 == 0 and int(elapsed) > 0:
                print(f"   [{int(elapsed)}s] Generated {sum(simulator.message_count.values())} messages")
    
    except KeyboardInterrupt:
        print("\n⚠️  Simulation interrupted by user")
    
    # Print final statistics
    simulator.print_statistics()
    print(f"\n✅ Simulation complete!")
    print(f"📝 Logs saved to: ns3_dummy/communication_logs.txt")


if __name__ == "__main__":
    # Run simulation for 60 seconds
    run_continuous_simulation(duration_seconds=60)