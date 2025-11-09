# extract_osm_map.py
"""
OpenStreetMap Data Extractor
Downloads OSM data and converts it to SUMO network
"""

import os
import subprocess
import requests
import sys

def download_osm_area(lat, lon, radius, output_file="city_map.osm"):
    """
    Download OSM data for a specific area using Overpass API
    
    Args:
        lat: Latitude of center point
        lon: Longitude of center point
        radius: Radius in meters
        output_file: Output filename
    """
    print(f"🌍 Downloading OSM data...")
    print(f"   Center: ({lat}, {lon})")
    print(f"   Radius: {radius}m")
    
    overpass_url = "http://overpass-api.de/api/interpreter"
    
    # Overpass query to get road network
    overpass_query = f"""
    [out:xml][timeout:60];
    (
      way["highway"](around:{radius},{lat},{lon});
      node(w);
    );
    out body;
    >;
    out skel qt;
    """
    
    try:
        print("   Querying Overpass API...")
        response = requests.post(
            overpass_url,
            data=overpass_query,
            timeout=120
        )
        
        if response.status_code == 200:
            with open(output_file, 'wb') as f:
                f.write(response.content)
            
            file_size = os.path.getsize(output_file) / 1024  # KB
            print(f"✅ Downloaded OSM data: {output_file} ({file_size:.1f} KB)")
            return True
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out. Try a smaller radius.")
        return False
    except Exception as e:
        print(f"❌ Error downloading data: {e}")
        return False

def convert_osm_to_sumo(osm_file, output_prefix="area"):
    """
    Convert OSM file to SUMO network
    
    Args:
        osm_file: Input OSM file
        output_prefix: Prefix for output files
    """
    print(f"\n🔧 Converting OSM to SUMO network...")
    
    output_net = f"sumo_simulation/{output_prefix}.net.xml"
    
    # Ensure output directory exists
    os.makedirs('sumo_simulation', exist_ok=True)
    
    cmd = [
        "netconvert",
        "--osm-files", osm_file,
        "--output-file", output_net,
        "--geometry.remove",             # Remove geometry points
        "--ramps.guess",                 # Guess highway ramps
        "--junctions.join",              # Join close junctions
        "--tls.guess-signals",           # Guess traffic light signals
        "--tls.discard-simple",          # Discard simple traffic lights
        "--tls.join",                    # Join traffic lights
        "--remove-edges.isolated",       # Remove isolated edges
        "--keep-edges.by-vclass", "passenger,bus,truck,emergency",
        "--remove-edges.by-vclass", "rail_fast,rail_urban,ship"
    ]
    
    try:
        print(f"   Running netconvert...")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0:
            print(f"✅ Created SUMO network: {output_net}")
            
            # Print some info
            if os.path.exists(output_net):
                file_size = os.path.getsize(output_net) / 1024
                print(f"   Network file size: {file_size:.1f} KB")
            
            return True
        else:
            print(f"❌ netconvert failed:")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ netconvert timed out")
        return False
    except FileNotFoundError:
        print("❌ netconvert not found. Is SUMO installed?")
        print("   Install SUMO: https://sumo.dlr.de/docs/Downloads.php")
        return False
    except Exception as e:
        print(f"❌ Error converting: {e}")
        return False

def create_sumo_config(net_file="area.net.xml", route_file="routes.rou.xml"):
    """
    Create SUMO configuration file
    """
    print(f"\n📝 Creating SUMO configuration...")
    
    config_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<configuration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
    <input>
        <net-file value="{net_file}"/>
        <route-files value="{route_file}"/>
    </input>
    
    <time>
        <begin value="0"/>
        <end value="3600"/>
        <step-length value="1"/>
    </time>
    
    <processing>
        <time-to-teleport value="-1"/>
    </processing>
    
    <report>
        <verbose value="false"/>
        <no-step-log value="true"/>
    </report>
</configuration>
"""
    
    config_file = "sumo_simulation/config.sumocfg"
    with open(config_file, 'w') as f:
        f.write(config_content)
    
    print(f"✅ Created configuration: {config_file}")

def main():
    """Main function"""
    print("\n" + "="*80)
    print("🗺️  OPENSTREETMAP TO SUMO CONVERTER")
    print("="*80 + "\n")
    
    # City presets
    city_presets = {
        "1": {"name": "New York City", "lat": 40.7128, "lon": -74.0060},
        "2": {"name": "Los Angeles", "lat": 34.0522, "lon": -118.2437},
        "3": {"name": "London", "lat": 51.5074, "lon": -0.1278},
        "4": {"name": "Tokyo", "lat": 35.6762, "lon": 139.6503},
        "5": {"name": "Paris", "lat": 48.8566, "lon": 2.3522},
        "6": {"name": "Delhi", "lat": 28.6139, "lon": 77.2090},
        "7": {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777},
        "8": {"name": "Chennai", "lat": 13.0827, "lon": 80.2707}
    }
    
    print("📍 Select a city or enter custom coordinates:")
    print()
    for key, city in city_presets.items():
        print(f"   {key}. {city['name']}")
    print("   9. Custom coordinates")
    print()
    
    choice = input("Enter choice (1-9): ").strip()
    
    if choice in city_presets:
        city = city_presets[choice]
        lat = city['lat']
        lon = city['lon']
        print(f"\n✓ Selected: {city['name']}")
    elif choice == "9":
        try:
            lat = float(input("Enter latitude: "))
            lon = float(input("Enter longitude: "))
        except ValueError:
            print("❌ Invalid coordinates")
            sys.exit(1)
    else:
        print("❌ Invalid choice")
        sys.exit(1)
    
    # Get radius
    print("\n📏 Select area size:")
    print("   1. Small (500m radius)")
    print("   2. Medium (1000m radius)")
    print("   3. Large (2000m radius)")
    print()
    
    size_choice = input("Enter choice (1-3): ").strip()
    
    radius_map = {"1": 500, "2": 1000, "3": 2000}
    radius = radius_map.get(size_choice, 1000)
    
    print(f"\n✓ Radius: {radius}m")
    
    # Download OSM data
    print("\n" + "-"*80)
    osm_file = "city_map.osm"
    if not download_osm_area(lat, lon, radius, osm_file):
        print("\n❌ Failed to download OSM data")
        sys.exit(1)
    
    # Convert to SUMO
    print("-"*80)
    if not convert_osm_to_sumo(osm_file, "area"):
        print("\n❌ Failed to convert to SUMO network")
        sys.exit(1)
    
    # Create config
    print("-"*80)
    create_sumo_config()
    
    # Summary
    print("\n" + "="*80)
    print("✅ CONVERSION COMPLETE!")
    print("="*80)
    print("\nGenerated Files:")
    print(f"   📄 sumo_simulation/area.net.xml - SUMO network")
    print(f"   📄 sumo_simulation/config.sumocfg - SUMO configuration")
    print(f"   📄 {osm_file} - Original OSM data")
    
    print("\nNext Steps:")
    print("   1. Generate routes: python generate_routes.py")
    print("   2. Test SUMO: sumo-gui -c sumo_simulation/config.sumocfg")
    print("   3. Run full simulation: python run_simulation.py")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()