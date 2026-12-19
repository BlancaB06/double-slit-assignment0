# Double-Slit Experiment Simulation (Assignment 0)

2D/3D desktop simulation illustrating the wave-particle duality of light for the Advanced Problem Solving course (UBB).

## Architecture (3-Tier Layered)
- `src/math_framework/` — custom math modules implemented from scratch (complex numbers, linear algebra, wave optics)
- `src/services/` — input validation and simulation orchestration
- `src/gui/` — PySide6/PyQt6 desktop GUI and 2D/3D visualization
- `tests/` — unit and integration tests
- `reports/coverage/` — code coverage reports
- `docs/` — generated API documentation and step-by-step user manual with screenshots

## Setup & Installation
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install pytest pytest-cov pdoc

