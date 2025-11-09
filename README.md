# Smart City V2X Simulation

Comprehensive simulation stack integrating SUMO traffic simulation, a dummy NS-3 V2X communication layer, data generators, analytics engine, and a Dash-based control center dashboard. This repository provides tools to generate realistic traffic, incident, and environmental sensor data, simulate V2X communications, and visualize analytics in real time.

---

## Key Features

- Traffic flow generator with realistic rush-hour patterns (data_generation/traffic_data_generator.py)
- Accident/incident scenario generator (data_generation/accident_data_generator.py)
- Air quality sensor (RSU) data generator with AQI calculation (data_generation/sensor_data_generator.py)
- Dummy NS-3 V2X components: V2X simulator and CAM/DENM generators (ns3_dummy/)
- SUMO map extraction and conversion utilities + route generation (sumo_simulation/)
- Central analytics engine for KPI calculation and alerts (central_system/analytics_engine.py)
- Dash dashboard for real-time visualization (dashboard/app.py)
- Orchestrator script to run the full stack (run_simulation.py)
- Full-system tester (test_all_components.py)

---

## Repo Layout (important files)

- data_generation/
  - traffic_data_generator.py
  - accident_data_generator.py
  - sensor_data_generator.py
  - generated_data/ (CSV output)
- ns3_dummy/
  - v2x_simulator.py
  - cam_denm_generator.py
  - communication_logs.txt (runtime)
- sumo_simulation/
  - extract_osm_map.py
  - generate_routes.py
  - area.net.xml, config.sumocfg, routes.rou.xml (generated)
- central_system/
  - analytics_engine.py
- dashboard/
  - app.py
- run_simulation.py
- test_all_components.py

---

## Prerequisites

1. Python 3.8+
2. pip
3. SUMO (optional for map/traffic sim): install from https://sumo.dlr.de/  
   - Ensure SUMO binaries are on PATH, and set `SUMO_HOME` environment variable if required by tools.
     Example (bash):
     - export SUMO_HOME="/path/to/sumo"
     - export PATH="$SUMO_HOME/bin:$PATH"

4. Python packages (install globally or in a venv):
   - pandas, numpy, dash, plotly, dash-bootstrap-components, traci (if using TraCI), requests
   - Install example:
     - python -m pip install pandas numpy dash plotly dash-bootstrap-components requests

(You may create a requirements.txt from imports and install in a virtualenv.)

---

## Quick Start — Generate Data & Smoke Test

1. Create generated_data folder (scripts will create it automatically):
   - mkdir -p data_generation/generated_data

2. Run the integrated test to generate sample data and verify components:
   - python test_all_components.py

This script runs the data generators, exercises NS-3 dummy components, runs the analytics engine, and checks dashboard imports. It saves CSVs to data_generation/generated_data and logs to ns3_dummy/communication_logs.txt.

---

## Create SUMO Network from OpenStreetMap

1. Download and convert OSM to SUMO network:
   - python sumo_simulation/extract_osm_map.py
   - Follow prompts to select a city or provide coordinates and size.

2. If conversion succeeds, net file will be at:
   - sumo_simulation/area.net.xml
   - SUMO config: sumo_simulation/config.sumocfg

Notes:
- netconvert (from SUMO) is required. If not installed, install SUMO first.
- If netconvert fails due to size/timeouts, try smaller radius.

---

## Generate Routes for SUMO

1. Use SUMO's randomTrips tool (requires SUMO_HOME to be set):
   - python sumo_simulation/generate_routes.py
   - Follow prompts to choose number of vehicles.

2. If randomTrips is unavailable or fails, the script will fallback to creating simplified placeholder routes at sumo_simulation/routes.rou.xml. Inspect and adjust edges if needed.

---

## Run Full Integrated Simulation

The provided orchestrator manages components and threads for a local demo:

- Headless SUMO + TraCI integration + NS-3 dummy + analytics + dashboard:
  - python run_simulation.py

- SUMO GUI (visual):
  - python run_simulation.py --gui

- To perform setup/data-only (generate CSVs without starting services):
  - python run_simulation.py --setup

Important:
- run_simulation.py expects SUMO config at sumo_simulation/config.sumocfg and generated_data present (create via test_all_components.py or generate scripts).
- Logs for NS-3 dummy communications are written to: ns3_dummy/communication_logs.txt

---

## Run Dashboard Only

Start the Dash web UI (default port 8050):

- python dashboard/app.py

Open a browser at:
- http://localhost:8050

Notes:
- Dashboard imports data from data_generation/generated_data by default; ensure CSVs exist or the app's load_data() path is adjusted.
- Dashboard requires dash-bootstrap-components and plotly.

---

## Run NS-3 Dummy Components Individually

- V2X simulator (continuous demo):
  - python ns3_dummy/v2x_simulator.py
- CAM/DENM demo:
  - python ns3_dummy/cam_denm_generator.py

These write logs to ns3_dummy/communication_logs.txt and are useful for reproducing V2X messages without the orchestrator.

---

## Analytics Engine

- Run analytics manually:
  - python central_system/analytics_engine.py

The engine reads:
- data_generation/generated_data/traffic_flow.csv
- data_generation/generated_data/accidents.csv
- data_generation/generated_data/air_quality.csv

It prints KPIs, detects congestion and risky areas, and lists air quality alerts.

---

## Files & Logs

- Generated CSVs: data_generation/generated_data/
  - traffic_flow.csv
  - accidents.csv
  - air_quality.csv
- NS-3 logs: ns3_dummy/communication_logs.txt
- SUMO network & config: sumo_simulation/

---

## Troubleshooting

- Missing SUMO / netconvert:
  - Install SUMO and set SUMO_HOME; ensure `netconvert` is on PATH.
- randomTrips.py not found:
  - Ensure SUMO tools are available in $SUMO_HOME/tools.
- Dashboard errors importing dash or plotly:
  - pip install dash plotly dash-bootstrap-components
- File not found errors:
  - Run test_all_components.py or run the data_generation scripts to create CSVs first.
- Permissions/timeouts during OSM download:
  - Reduce radius and retry.

---

## Development Tips

- Use a Python virtual environment to isolate dependencies.
- Use test_all_components.py as a quick integration check after changes.
- Logs under ns3_dummy/ and generated CSVs are useful for debugging analytics and dashboard visualizations.

---

## License & Credits

This project is intended as an educational/demo framework. Inspect each script header for usage notes. Use and adapt code for research or local demo purposes.

---

If you need a minimal requirements.txt or a sample Dockerfile to containerize the stack, run tests, or CI hints, add a follow-up request.