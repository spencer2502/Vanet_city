# generate_routes.py
"""
Route Generator for SUMO
Generates random routes for various vehicle types
"""

import random
import subprocess
import os
import sys

def generate_random_trips(net_file, output_file, num_vehicles=200, begin_time=0, end_time=3600):
    """
    Generate random trips using SUMO's randomTrips.py tool
    
    Args:
        net_file: SUMO network file
        output_file: Output route file
        num_vehicles: Number of vehicles to generate
        begin_time: Start time in seconds
        end_time: End time in seconds
    """
    print(f"🚗 Generating random trips...")
    print(f"   Vehicles: {num_vehicles}")
    print(f"   Time range: {begin_time}-{end_time}s")
    
    # Find SUMO tools directory
    sumo_home = os.environ.get('SUMO_HOME')
    if not sumo_home:
        print("❌ SUMO_HOME environment variable not set")
        print("   Set it to your SUMO installation directory")
        return False
    
    randomtrips_tool = os.path.join(sumo_home, 'tools', 'randomTrips.py')
    
    if not os.path.exists(randomtrips_tool):
        print(f"❌ randomTrips.py not found at: {randomtrips_tool}")
        return False
    
    # Generate trips
    try:
        cmd = [
            sys.executable,
            randomtrips_tool,
            '-n', net_file,
            '-o', output_file,
            '-b', str(begin_time),
            '-e', str(end_time),
            '--trip-attributes', 'departLane="best" departSpeed="max"',
            '--fringe-factor', '10',
            '--random'
        ]
        
        print("   Running randomTrips.py...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print(f"✅ Generated trips: {output_file}")
            return True
        else:
            print(f"❌ Error generating trips:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_vehicle_types_and_routes(num_vehicles=200):
    """
    Create a routes file with multiple vehicle types
    """
    print(f"\n🚙 Creating route file with vehicle types...")
    
    # Vehicle type definitions
    vehicle_types = """<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">
    
    <!-- Vehicle Type Definitions -->
    <vType id="car" vClass="passenger" color="1,1,0" maxSpeed="50" accel="2.6" decel="4.5" sigma="0.5" length="5" minGap="2.5"/>
    <vType id="bus" vClass="bus" color="0,1,0" maxSpeed="30" accel="1.2" decel="4.0" sigma="0.5" length="12" minGap="3" personCapacity="85"/>
    <vType id="truck" vClass="truck" color="0.5,0.5,0.5" maxSpeed="40" accel="1.5" decel="4.0" sigma="0.5" length="10" minGap="3"/>
    <vType id="emergency" vClass="emergency" color="1,0,0" maxSpeed="70" accel="3.5" decel="5.0" sigma="0" length="6" minGap="2" speedFactor="1.3"/>
    <vType id="motorcycle" vClass="motorcycle" color="0,0,1" maxSpeed="60" accel="3.0" decel="5.0" sigma="0.3" length="2.5" minGap="1.5"/>
    
"""
    
    # Read the network to get available edges
    net_file = "sumo_simulation/area.net.xml"
    if not os.path.exists(net_file):
        print(f"❌ Network file not found: {net_file}")
        print("   Please run extract_osm_map.py first")
        return False
    
    # Use randomTrips to get valid routes, then we'll customize them
    trips_file = "sumo_simulation/trips.xml"
    
    if generate_random_trips(net_file, trips_file, num_vehicles):
        # Now convert trips to routes with vehicle types
        print("\n   Adding vehicle types to routes...")
        
        try:
            # Read the generated trips
            with open(trips_file, 'r') as f:
                content = f.read()
            
            # Extract trip definitions and convert to vehicles with types
            import re
            trips = re.findall(r'<trip id="([^"]*)"[^>]*fromTao="([^"]*)" to="([^"]*)" depart="([^"]*)"', content)
            
            vehicle_id = 0
            for trip_id, from_edge, to_edge, depart in trips:
                # Randomly select vehicle type
                vtype = random.choices(
                    ['car', 'bus', 'truck', 'emergency', 'motorcycle'],
                    weights=[0.65, 0.15, 0.10, 0.05, 0.05]
                )[0]
                
                vehicle_types += f'    <trip id="{vtype}_{vehicle_id}" type="{vtype}" depart="{depart}" from="{from_edge}" to="{to_edge}"/>\n'
                vehicle_id += 1
            
            vehicle_types += "\n</routes>"
            
            # Write final routes file
            routes_file = "sumo_simulation/routes.rou.xml"
            with open(routes_file, 'w') as f:
                f.write(vehicle_types)
            
            print(f"✅ Created routes file: {routes_file}")
            print(f"   Total vehicles: {vehicle_id}")
            
            # Clean up trips file
            os.remove(trips_file)
            
            return True
            
        except Exception as e:
            print(f"❌ Error processing trips: {e}")
            return False
    
    return False

def create_simple_routes(num_vehicles=50):
    """
    Create a simple routes file when randomTrips fails
    This creates vehicles on a simple loop pattern
    """
    print(f"\n🔧 Creating simplified route file...")
    
    routes_xml = """<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">
    
    <!-- Vehicle Type Definitions -->
    <vType id="car" vClass="passenger" color="1,1,0" maxSpeed="50" accel="2.6" decel="4.5" sigma="0.5" length="5" minGap="2.5"/>
    <vType id="bus" vClass="bus" color="0,1,0" maxSpeed="30" accel="1.2" decel="4.0" sigma="0.5" length="12" minGap="3"/>
    <vType id="truck" vClass="truck" color="0.5,0.5,0.5" maxSpeed="40" accel="1.5" decel="4.0" sigma="0.5" length="10" minGap="3"/>
    <vType id="emergency" vClass="emergency" color="1,0,0" maxSpeed="70" accel="3.5" decel="5.0" sigma="0" length="6" minGap="2"/>
    
    <!-- Routes - You'll need to update these with actual edge IDs from your network -->
    <route id="route0" edges="gneE0 gneE1 gneE2"/>
    <route id="route1" edges="gneE1 gneE2 gneE3"/>
    <route id="route2" edges="gneE2 gneE3 gneE0"/>
    
"""
    
    vehicle_id = 0
    for i in range(num_vehicles):
        # Randomly select vehicle type
        vtype = random.choices(
            ['car', 'bus', 'truck', 'emergency'],
            weights=[0.70, 0.15, 0.10, 0.05]
        )[0]
        
        # Random depart time
        depart = random.uniform(0, 3600)
        
        # Random route
        route = f"route{random.randint(0, 2)}"
        
        routes_xml += f'    <vehicle id="{vtype}_{vehicle_id}" type="{vtype}" route="{route}" depart="{depart:.1f}"/>\n'
        vehicle_id += 1
    
    routes_xml += "\n</routes>"
    
    routes_file = "sumo_simulation/routes.rou.xml"
    with open(routes_file, 'w') as f:
        f.write(routes_xml)
    
    print(f"✅ Created simplified routes: {routes_file}")
    print(f"   ⚠️  NOTE: Routes use placeholder edge IDs (gneE0, gneE1, etc.)")
    print(f"   You may need to update these with actual edge IDs from your network")
    
    return True

def main():
    """Main function"""
    print("\n" + "="*80)
    print("🚗 SUMO ROUTE GENERATOR")
    print("="*80 + "\n")
    
    # Check if network exists
    net_file = "sumo_simulation/area.net.xml"
    if not os.path.exists(net_file):
        print(f"❌ Network file not found: {net_file}")
        print("\nPlease run 'python extract_osm_map.py' first to create the network.")
        sys.exit(1)
    
    # Get number of vehicles
    print("How many vehicles to generate?")
    print("   1. Small (50 vehicles)")
    print("   2. Medium (200 vehicles)")
    print("   3. Large (500 vehicles)")
    print("   4. Custom")
    print()
    
    choice = input("Enter choice (1-4): ").strip()
    
    num_vehicles_map = {"1": 50, "2": 200, "3": 500}
    
    if choice in num_vehicles_map:
        num_vehicles = num_vehicles_map[choice]
    elif choice == "4":
        try:
            num_vehicles = int(input("Enter number of vehicles: "))
        except ValueError:
            print("❌ Invalid number")
            sys.exit(1)
    else:
        print("❌ Invalid choice")
        sys.exit(1)
    
    print(f"\n✓ Generating {num_vehicles} vehicles")
    
    # Try to generate routes
    print("\n" + "-"*80)
    success = create_vehicle_types_and_routes(num_vehicles)
    
    if not success:
        print("\n⚠️  Automatic route generation failed")
        print("Creating simplified routes instead...")
        success = create_simple_routes(num_vehicles)
    
    # Summary
    if success:
        print("\n" + "="*80)
        print("✅ ROUTE GENERATION COMPLETE!")
        print("="*80)
        print("\nGenerated Files:")
        print("   📄 sumo_simulation/routes.rou.xml - Vehicle routes")
        
        print("\nNext Steps:")
        print("   1. Test SUMO: sumo-gui -c sumo_simulation/config.sumocfg")
        print("   2. Generate data: python test_all_components.py")
        print("   3. Run simulation: python run_simulation.py")
        print("="*80 + "\n")
    else:
        print("\n❌ Route generation failed")
        sys.exit(1)

if __name__ == "__main__":
    main()