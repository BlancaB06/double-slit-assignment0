# User Manual — Double-Slit Experiment Simulation

## Overview
Desktop simulation of the double-slit experiment enforcing a unidirectional 3-layer architecture (`math_framework` → `services` → `gui`), keeping math and validation isolated from the GUI.

## Prerequisites & Launch
Run from the repository root (`C:\medote_assignments`) with the virtual environment activated:

```powershell
.\.venv\Scripts\python.exe -m src.main
```

## Step-by-Step Workflow
1. Adjust the simulation parameters (such as wavelength, slit spacing, screen half-width, sample count, or screen distance) in the control panel.
2. Click **Run Simulation** to compute the interference pattern through `SimulationService` (`SimulationConfig` + `compute_profile()`).
3. Switch between **Intensity Profile (1D)** and **Wave Diagram** tabs to inspect the output.
4. Check the status bar for summary metrics.

## Input Validation & Edge Cases
- Spinboxes and UI validators block zero and negative values before a simulation runs.
- `SimulationConfig` also validates parameters (such as sample count and positive physical dimensions) before sampling.
- To compare contrasting regimes (for example, narrower vs. wider slit spacing or shorter vs. longer wavelength), capture separate valid runs rather than relying on an error dialog.

## Screenshots
- Main window & 1D intensity profile: ![Main Window](intensity_profile.png)
- Interference peaks / wave diagram: ![Wave Diagram](wave_diagram.png)
- Contrasting configuration: ![Edge Config](edge_config.png)