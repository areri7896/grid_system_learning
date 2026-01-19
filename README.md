# Solar Smart Grid Analytics

A Python-based simulation and monitoring system for smart power grids, focusing on renewable integration (Solar PV), battery storage control, and optimal power flow.

## Project Structure

- **`grid_engine/`**: Core logic for power system modeling, power flow analysis, and control algorithms.
- **`dashboard/`**: Interactive Streamlit dashboard for real-time grid monitoring and simulation.
- **`api/`**: FastAPI backend for programmatic access to grid data and control.
- **`verify_system.py`**: Integration test script to validate all system components.

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/areri7896/grid_system_learning.git
    cd grid_system_learning
    ```

2.  Create and activate a virtual environment:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

4.  Set up environment variables:
    ```bash
    cp .env.example .env # If .env.example exists, otherwise just create .env
    # Current configuration does not strictly require .env for local demo
    ```

## Usage Guidelines

### 1. Verify System
Before running the dashboard, ensure the physics engine is working correctly:
```bash
python verify_system.py
```
*Expected Output*: "Verification Complete" with all checks passed.

### 2. Run Dashboard (UI)
Launch the interactive control center:
```bash
./run_dashboard.sh
```
Or manually:
```bash
streamlit run dashboard/app.py
```
Access the dashboard at `http://localhost:8501`.

### 3. Run API (Backend)
Start the REST API server:
```bash
python api/main.py
```
Access the API docs at `http://localhost:8000/docs`.

## Features
- **Power Flow Analysis**: Newton-Raphson solver via `pandapower`.
- **Optimal Power Flow (OPF)**: Economic dispatch to minimize losses/cost.
- **Storage Control**: Logic for battery charging/discharging based on solar availability.
- **Short Circuit Analysis**: Electrical safety validation.
