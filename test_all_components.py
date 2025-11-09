# test_all_components.py
"""
Complete System Test
Tests all components of the Smart City V2X simulation
"""

import os
import sys
import time
from datetime import datetime

def print_header(title):
    """Print a fancy header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def test_data_generation():
    """Test all data generators"""
    print_header("📊 TESTING DATA GENERATION")
    
    # Create directory
    os.makedirs('data_generation/generated_data', exist_ok=True)
    
    try:
        # Test traffic data generator
        print("🚗 Testing Traffic Data Generator...")
        sys.path.append('data_generation')
        from traffic_data_generator import generate_traffic_flow_data
        
        traffic_df = generate_traffic_flow_data(
            duration_hours=24,
            interval_minutes=5,
            num_intersections=10
        )
        print(f"✅ Generated {len(traffic_df)} traffic records\n")
        
        # Test accident data generator
        print("🚨 Testing Accident Data Generator...")
        from accident_data_generator import generate_accident_data
        
        accident_df = generate_accident_data(
            num_accidents=50,
            time_range_hours=168
        )
        print(f"✅ Generated {len(accident_df)} accident records\n")
        
        # Test sensor data generator
        print("🌍 Testing Air Quality Sensor Generator...")
        from sensor_data_generator import generate_air_quality_data
        
        air_df = generate_air_quality_data(
            duration_hours=24,
            interval_minutes=15,
            num_rsus=10
        )
        print(f"✅ Generated {len(air_df)} air quality records\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in data generation: {e}")
        return False

def test_ns3_communication():
    """Test NS-3 dummy communication"""
    print_header("📡 TESTING NS-3 V2X COMMUNICATION")
    
    # Create directory
    os.makedirs('ns3_dummy', exist_ok=True)
    
    try:
        # Test V2X simulator
        print("🔥 Testing V2X Simulator...")
        sys.path.append('ns3_dummy')
        from v2x_simulator import V2XSimulator
        
        simulator = V2XSimulator(protocol="802.11p")
        
        # Generate some test messages
        print("\n   Generating test V2V messages...")
        for i in range(5):
            simulator.simulate_v2v_communication(
                f"vehicle_{i}",
                f"vehicle_{i+1}",
                distance=100 + i*20
            )
        
        print("   Generating test V2I messages...")
        for i in range(5):
            simulator.simulate_v2i_communication(
                f"vehicle_{i}",
                f"RSU_{i%3}",
                distance=150 + i*30
            )
        
        simulator.print_statistics()
        print("✅ V2X Simulator working correctly\n")
        
        # Test CAM/DENM generator
        print("🚗 Testing CAM/DENM Generator...")
        from cam_denm_generator import CAMGenerator, DENMGenerator
        
        cam_gen = CAMGenerator()
        denm_gen = DENMGenerator()
        
        # Generate test CAM
        cam = cam_gen.generate_cam(
            vehicle_id="test_vehicle",
            position=(100.0, 200.0),
            speed=13.89,
            heading=45.0,
            vehicle_type="car"
        )
        print(f"   Generated CAM: {cam['message_type']} from {cam['station_id']}")
        
        # Generate test DENM
        denm = denm_gen.generate_denm(
            vehicle_id="test_vehicle",
            event_type="accident",
            position=(100.0, 200.0),
            severity=8
        )
        print(f"   Generated DENM: {denm['event_type']} with severity {denm['severity']}")
        
        print("✅ CAM/DENM Generator working correctly\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in NS-3 communication: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_analytics_engine():
    """Test central analytics engine"""
    print_header("🧠 TESTING ANALYTICS ENGINE")
    
    try:
        sys.path.append('central_system')
        from analytics_engine import AnalyticsEngine
        
        engine = AnalyticsEngine()
        
        # Load data
        print("📂 Loading data...")
        if engine.load_all_data():
            print("✅ Data loaded successfully\n")
            
            # Generate report
            print("📊 Generating analytics report...\n")
            kpis = engine.generate_report()
            
            print("\n✅ Analytics Engine working correctly")
            return True
        else:
            print("❌ Failed to load data")
            return False
            
    except Exception as e:
        print(f"❌ Error in analytics engine: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dashboard_import():
    """Test if dashboard can be imported"""
    print_header("🎨 TESTING DASHBOARD")
    
    try:
        print("📦 Checking dashboard dependencies...")
        
        import pandas
        print("   ✓ pandas")
        
        import plotly
        print("   ✓ plotly")
        
        import dash
        print("   ✓ dash")
        
        import dash_bootstrap_components
        print("   ✓ dash-bootstrap-components")
        
        print("\n✅ All dashboard dependencies available")
        print("   💡 Run 'python dashboard/app.py' to start dashboard")
        
        return True
        
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("\n   Install missing packages:")
        print("   pip install plotly dash dash-bootstrap-components")
        return False

def check_file_structure():
    """Check if all required files exist"""
    print_header("📁 CHECKING FILE STRUCTURE")
    
    required_files = {
        "Data Generation": [
            "data_generation/traffic_data_generator.py",
            "data_generation/accident_data_generator.py",
            "data_generation/sensor_data_generator.py"
        ],
        "NS-3 Dummy": [
            "ns3_dummy/v2x_simulator.py",
            "ns3_dummy/cam_denm_generator.py"
        ],
        "Central System": [
            "central_system/analytics_engine.py"
        ],
        "Dashboard": [
            "dashboard/app.py"
        ]
    }
    
    all_exist = True
    
    for category, files in required_files.items():
        print(f"📂 {category}:")
        for file_path in files:
            if os.path.exists(file_path):
                print(f"   ✓ {file_path}")
            else:
                print(f"   ✗ {file_path} [MISSING]")
                all_exist = False
        print()
    
    if all_exist:
        print("✅ All required files present")
    else:
        print("⚠️  Some files are missing")
    
    return all_exist

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*80)
    print("🚀 SMART CITY V2X SIMULATION - COMPLETE SYSTEM TEST")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    results = {}
    
    # Test 1: File structure
    results['file_structure'] = check_file_structure()
    
    # Test 2: Data generation
    results['data_generation'] = test_data_generation()
    
    # Test 3: NS-3 communication
    results['ns3_communication'] = test_ns3_communication()
    
    # Test 4: Analytics engine
    results['analytics_engine'] = test_analytics_engine()
    
    # Test 5: Dashboard
    results['dashboard'] = test_dashboard_import()
    
    # Summary
    print_header("📋 TEST SUMMARY")
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"   {status} - {test_name.replace('_', ' ').title()}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*80)
    if all_passed:
        print("🎉 ALL TESTS PASSED - System Ready!")
        print("\nNext Steps:")
        print("  1. Start Dashboard: python dashboard/app.py")
        print("  2. Open Browser: http://localhost:8050")
        print("  3. (Optional) Run SUMO: python run_simulation.py --gui")
    else:
        print("⚠️  SOME TESTS FAILED - Please fix issues above")
    print("="*80 + "\n")
    
    return all_passed

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)