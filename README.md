# Double-Slit Experiment Simulation (Assignment 0)

2D/3D desktop simulation of wave-particle duality for the Advanced Problem Solving course (UBB).

## Architecture
- `src/math_framework/` — from-scratch math modules (complex numbers, linear algebra, wave/PDE equations)
- `src/services/` — input validation and simulation orchestration
- `src/gui/` — graphical user interface and visualization
- `tests/` — unit and integration tests
- `reports/coverage/` — code coverage reports
- `docs/` — generated API documentation and user manual with screenshots

## Setup & Installation
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
