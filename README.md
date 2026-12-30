# Double-Slit Experiment Simulation (Assignment 0)

2D/3D desktop simulation illustrating the wave-particle duality of light for the Advanced Problem Solving course (UBB).
## Features
- 2D interference/intensity diagrams and schematic view
- Interactive 3D optical bench (`Scene3DCanvas`): drag to rotate, scroll to zoom, source/slit/detector planes, diffraction cones, particle hits, and classical comparison overlay
- Which-path detector toggle and wave/particle/combined display modes
## Architecture (3-Tier Layered)
Enforced unidirectional dependency flow: `math_framework` → `services` → `gui`.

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
pip install -e ".[dev]"
```

## Running the GUI
```powershell
.\.venv\Scripts\python.exe -m src.main
```

## Documentation
- User manual & screenshots: [docs/user_manual/README.md](docs/user_manual/README.md)
- Generated API reference: `docs/`

## Tests & Coverage
```powershell
$env:QT_QPA_PLATFORM="offscreen"
.\.venv\Scripts\python.exe -m pytest --cov=src --cov-report=term-missing -v
Remove-Item Env:QT_QPA_PLATFORM
```

- Verified coverage: 99%