# run_simulation.py - Master Control Script
"""
Smart City V2X Simulation - Complete Integration
Orchestrates SUMO, NS-3 (dummy), data generation, and dashboard
"""

import os
import sys
import subprocess
import threading
import time
from datetime import datetime
import json

class SmartCitySimulation:
    """Master controller for entire simulation"""
    
    def __init__(self):
        self.sumo_process = None
        self.dashboard_process = None
        self.ns3_process = None
        self.running = False
        
    def print_header(self):
        """Print fancy header"""
        print("\n" + "="*80)
        print("🌆 SMART CITY V2X SIMULATION SYSTEM")
        print("="*80)
        print("📡 Components:")
        print("   ✓ SUMO Traffic Simulator")
        print("   ✓ NS-3 V2X Communication Layer (Dummy)")
        print("   ✓ Central Traffic Management System")
        print("   ✓ Real-Time Analytics Dashboard")
        print("="*80 + "\n")
    
    def check_prerequisites(self):
        """Check if all requirements are met"""
        print("🔍 Checking prerequisites...")
        
        checks = {
            "SUMO": self._check_sumo(),
            "Python Packages": self._check_python_packages(),
            "Data Files": self._check_data_files(),
            "SUMO Config": self._check_sumo_config()
        }
        
        all_ok = all(checks.values())
        
        for component, status in checks.items():
            status_icon = "✅" if status else "❌"
            print(f"   {status_icon} {component}")
        
        if not all_ok:
            print("\n⚠️  Some prerequisites are missing. Run setup first!")
            return False
        
        print("✅ All prerequisites met!\n")
        return True
    
    def _check_sumo(self):
        """Check if SUMO is installed"""
        try:
            result = subprocess.run(['sumo', '--version'], 
                                  capture_output=True, 
                                  timeout=5)
            return result.returncode == 0
        except:
            return False
    
    def _check_python_packages(self):
        """Check Python dependencies"""
        required = ['pandas', 'dash', 'plotly', 'traci']
        try:
            for pkg in required:
                __import__(pkg)
            return True
        except ImportError:
            return False
    
    def _check_data_files(self):
        """Check if data directory exists"""
        return os.path.exists('data_generation/generated_data')
    
    def _check_sumo_config(self):
        """Check if SUMO config exists"""
        return os.path.exists('sumo_simulation/config.sumocfg')
    
    def generate_all_data(self):
        """Generate all dummy data"""
        print("📊 Generating dummy data...")
        
        # Create data directory
        os.makedirs('data_generation/generated_data', exist_ok=True)
        
        # Import and run generators
        try:
            sys.path.append('data_generation')
            from traffic_data_generator import generate_traffic_flow_data
            from accident_data_generator import generate_accident_data
            from sensor_data_generator import generate_air_quality_data
            
            print("   → Generating traffic flow data...")
            generate_traffic_flow_data(duration_hours=24)
            
            print("   → Generating accident data...")
            generate_accident_data(num_accidents=50)
            
            print("   → Generating air quality data...")
            generate_air_quality_data(duration_hours=24)
            
            print("✅ Data generation complete!\n")
            return True
        except Exception as e:
            print(f"❌ Data generation failed: {e}")
            return False
    
    def start_ns3_dummy(self):
        """Start dummy NS-3 communication simulator"""
        print("📡 Starting NS-3 V2X Communication Layer (Dummy)...")
        
        def run_ns3_dummy():
            """Run NS-3 dummy in background"""
            while self.running:
                # Simulate V2X communication
                timestamp = datetime.now().strftime("%H:%M:%S")
                
                # Generate fake V2V messages
                v2v_msg = {
                    "timestamp": timestamp,
                    "type": "V2V",
                    "protocol": "802.11p",
                    "from": f"vehicle_{np.random.randint(1, 100)}",
                    "to": f"vehicle_{np.random.randint(1, 100)}",
                    "latency_ms": round(np.random.uniform(5, 20), 2),
                    "packet_loss_%": round(np.random.uniform(0, 5), 2)
                }
                
                # Generate fake V2I messages
                v2i_msg = {
                    "timestamp": timestamp,
                    "type": "V2I",
                    "protocol": "802.11p",
                    "from": f"vehicle_{np.random.randint(1, 100)}",
                    "to": f"RSU_{np.random.randint(0, 9)}",
                    "latency_ms": round(np.random.uniform(8, 15), 2),
                    "throughput_mbps": round(np.random.uniform(3, 8), 2)
                }
                
                # Log to file
                with open('ns3_dummy/communication_logs.txt', 'a') as f:
                    f.write(f"[NS-3] {json.dumps(v2v_msg)}\n")
                    f.write(f"[NS-3] {json.dumps(v2i_msg)}\n")
                
                time.sleep(1)  # Log every second
        
        # Start in background thread
        import numpy as np
        self.ns3_thread = threading.Thread(target=run_ns3_dummy, daemon=True)
        self.ns3_thread.start()
        
        print("✅ NS-3 simulator running (generating V2V/V2I messages)")
        print(f"   📝 Logs: ns3_dummy/communication_logs.txt\n")
    
    def start_sumo(self, gui=True):
        """Start SUMO simulation"""
        print("🚗 Starting SUMO Traffic Simulation...")
        
        cmd = []
        if gui:
            cmd = ['sumo-gui', '-c', 'sumo_simulation/config.sumocfg']
            print("   🖥️  GUI Mode: Visual simulation window will open")
        else:
            cmd = ['sumo', '-c', 'sumo_simulation/config.sumocfg']
            print("   ⚡ Headless Mode: Running in background")
        
        try:
            if gui:
                # GUI mode - run in foreground (blocking)
                print("✅ SUMO GUI started - Close window to continue\n")
                self.sumo_process = subprocess.Popen(cmd)
                self.sumo_process.wait()
            else:
                # Headless mode - run in background
                self.sumo_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                print("✅ SUMO running in background\n")
                
        except Exception as e:
            print(f"❌ SUMO failed to start: {e}")
            return False
        
        return True
    
    def start_traci_integration(self):
        """Start TraCI to extract real-time SUMO data"""
        print("🔗 Starting TraCI integration...")
        
        def extract_sumo_data():
            """Extract data from running SUMO simulation"""
            try:
                import traci
                traci.start(['sumo', '-c', 'sumo_simulation/config.sumocfg'])
                
                print("✅ TraCI connected to SUMO\n")
                
                while self.running:
                    step = traci.simulation.getTime()
                    
                    # Get vehicle data
                    vehicle_ids = traci.vehicle.getIDList()
                    vehicle_count = len(vehicle_ids)
                    
                    # Get some vehicle speeds
                    speeds = [traci.vehicle.getSpeed(vid) for vid in vehicle_ids[:10]]
                    avg_speed = sum(speeds) / len(speeds) if speeds else 0
                    
                    # Log data
                    data = {
                        "timestamp": datetime.now().isoformat(),
                        "simulation_step": step,
                        "vehicle_count": vehicle_count,
                        "avg_speed_ms": round(avg_speed, 2)
                    }
                    
                    with open('sumo_simulation/live_data.json', 'w') as f:
                        json.dump(data, f)
                    
                    traci.simulationStep()
                    time.sleep(0.1)
                    
                traci.close()
                
            except Exception as e:
                print(f"⚠️  TraCI connection error: {e}")
        
        # Run in background
        self.traci_thread = threading.Thread(target=extract_sumo_data, daemon=True)
        self.traci_thread.start()
    
    def start_analytics_engine(self):
        """Start central analytics engine"""
        print("🧠 Starting Analytics Engine...")
        
        def run_analytics():
            """Run analytics in background"""
            sys.path.append('central_system')
            from analytics_engine import AnalyticsEngine
            from control_module import ControlModule
            
            analytics = AnalyticsEngine()
            control = ControlModule()
            
            print("✅ Analytics Engine processing data\n")
            
            while self.running:
                # Load latest data
                try:
                    import pandas as pd
                    traffic_df = pd.read_csv('data_generation/generated_data/traffic_flow.csv')
                    
                    # Detect congestion
                    congested = analytics.detect_congestion(traffic_df)
                    if len(congested) > 0:
                        alert = control.generate_rerouting_alert(
                            congested.iloc[0]['intersection_id']
                        )
                        print(f"   🚨 Alert: {alert['message']}")
                    
                except Exception as e:
                    pass
                
                time.sleep(10)  # Analyze every 10 seconds
        
        self.analytics_thread = threading.Thread(target=run_analytics, daemon=True)
        self.analytics_thread.start()
    
    def start_dashboard(self):
        """Start interactive dashboard"""
        print("🎨 Starting Interactive Dashboard...")
        print("   🌐 Dashboard will be available at: http://localhost:8050")
        print("   ⏳ Initializing (this may take a moment)...\n")
        
        def run_dashboard():
            """Run dashboard in background"""
            try:
                subprocess.run([
                    sys.executable,
                    'dashboard/app.py'
                ])
            except Exception as e:
                print(f"❌ Dashboard error: {e}")
        
        self.dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
        self.dashboard_thread.start()
        
        # Wait a bit for dashboard to start
        time.sleep(3)
        print("✅ Dashboard is running!")
        print("   👉 Open browser: http://localhost:8050\n")
    
    def run_full_simulation(self, sumo_gui=False):
        """Run complete simulation pipeline"""
        self.print_header()
        
        # Step 1: Check prerequisites
        if not self.check_prerequisites():
            print("❌ Setup incomplete. Please install requirements first.")
            return
        
        # Step 2: Generate data
        if not self.generate_all_data():
            print("❌ Data generation failed.")
            return
        
        # Step 3: Start NS-3 dummy
        self.running = True
        self.start_ns3_dummy()
        
        # Step 4: Start Analytics Engine
        self.start_analytics_engine()
        
        # Step 5: Start Dashboard
        self.start_dashboard()
        
        # Step 6: Start SUMO
        if sumo_gui:
            print("="*80)
            print("🎮 STARTING SUMO GUI...")
            print("="*80)
            self.start_sumo(gui=True)
        else:
            self.start_sumo(gui=False)
            self.start_traci_integration()
        
        # Keep running
        print("\n" + "="*80)
        print("🎉 SIMULATION RUNNING")
        print("="*80)
        print("📊 Dashboard: http://localhost:8050")
        print("📝 NS-3 Logs: ns3_dummy/communication_logs.txt")
        print("🚗 SUMO: " + ("GUI Running" if sumo_gui else "Headless"))
        print("\n💡 Press Ctrl+C to stop simulation")
        print("="*80 + "\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping simulation...")
            self.stop()
    
    def stop(self):
        """Stop all components"""
        self.running = False
        
        if self.sumo_process:
            self.sumo_process.terminate()
        
        print("✅ Simulation stopped")
        print("📊 Check generated data in: data_generation/generated_data/")
        print("📝 Check NS-3 logs in: ns3_dummy/communication_logs.txt")

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Smart City V2X Simulation')
    parser.add_argument('--gui', action='store_true', 
                       help='Run SUMO with GUI (default: headless)')
    parser.add_argument('--setup', action='store_true',
                       help='Run setup and generate data only')
    
    args = parser.parse_args()
    
    sim = SmartCitySimulation()
    
    if args.setup:
        sim.print_header()
        sim.generate_all_data()
        print("✅ Setup complete! Run again without --setup to start simulation.")
    else:
        sim.run_full_simulation(sumo_gui=args.gui)

if __name__ == "__main__":
    main()