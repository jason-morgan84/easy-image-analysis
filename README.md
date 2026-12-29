# EasyImageAnalysis

[![License: GPL v3](https://shields.io)](https://gnu.org)
[![Latest Release](https://shields.io)](https://github.com)
[![Platform: Windows x64](https://shields.io)](#quick-start-windows)

**A node-based desktop application for building, testing, and visualising reproducible 2D/3D microscopy image analysis pipelines with immediate visual feedback.**

![EasyImageAnalysis Main Workspace](docs/screenshots/workflow.png)
*Dual synchronized image canvases (showing a multi-channel fluorescence stack with a live segmentation boundary overlay on the left and labeled regions on the right) paired with a node-based pipeline editor and dynamic context menus.*

---

## Why EasyImageAnalysis?

Quantitative microscopy relies on multi-step image analysis pipelines, yet researchers face recurring friction when developing them, which creates a significant barrier to entry:
* **Destructive iteration in GUI tools (e.g., FIJI/ImageJ):** Tuning a simple pipeline, for example, duplicating channels, blurring, thresholding, and segmenting, creates multiple windows but still loses intermediate states. Comparing how a different Gaussian $\sigma$ or thresholding method alters the output forces users to repeat upstream steps manually (and repeatedly).
* **Scripting challenges:** Chaining functions across Python libraries frequently fails due to incompatible array shapes (`(Z, C, Y, X)` vs. `(C, Z, Y, X)`) and bit depths. These often require more programming knowledge to debug that would be required for the actual analysis.
**EasyImageAnalysis** bridges this gap by combining a visual directed acyclic graph (DAG) workflow editor with port-level intermediate caching, lockable dual comparison viewers and a sandboxed Python plugin system.

---

## Key Features & Engineering Highlights

* **Non-destructive dual-canvas comparison:** Inspect any node's output on the left or right `ImageCanvas`, scroll through Z-stacks, toggle real-time segmentation boundary overlays (`skimage.segmentation.find_boundaries`), pan/zoom at the server viewport level, and **lock** a baseline canvas to compare downstream parameter tweaks against a frozen reference.
* **Automatic tensor standardization and adaptation:** Enforces canonical 4D `(C, Z, Y, X)` tensors and strict `DataPolicy` rules for data transfer through the graph (`ImageInt`, `ImageFloat`, `ImageBinary`, `ImageSegmented`, `DataFrame`) and automatically handles axis transposition and type casting while surfacing user warnings on lossy conversions.
* **Dynamic UI & native multi-window inspection:** Node palettes, typed parameter dialogs (sliders, toggles, dropdowns, file pickers) and right-click context menus are generated dynamically and automatically from backend metadata. Quantitative `DataFrame` outputs open in detachable, OS-level native child windows via Flutter's desktop windowing API.
* **Sandboxed python plugin system (`ImageOperation`):** Scientists can add new analysis steps (and learn programmatic image analysis) by dropping standalone `.py` modules into `backend/image_operations/`. Plugins are validated at startup via **AST import allow-listing**, semantic version gating, input immutability checks and synthetic/biological sample dry runs. Command-line plugin testing and development documentation helps build and test image analysis functions without worrying about input/output image formats or shapes.
* **Responsive client–server architecture:** Built with a **Flutter (Dart)** frontend and a **FastAPI (Python)** backend featuring optimistic UI mutations with automatic rollback, `asyncio.Lock` request coalescing during rapid parameter adjustments, and Server-Sent Events (`StreamingResponse`) for real-time background execution updates.

![Dynamic Parameter Controls and Pop-Out Data Table](docs/screenshots/data_window.png)
*Dynamically generated parameter controls (`Edit Measure Morphology`) alongside a detached native multi-window `DataTable` displaying region measurements (`z`, `segment`, `area`, `perimeter`).*

---

## Quick Start (Windows x64)

1. Download the latest **`EasyImageAnalysis-vX.Y.Z-win64.zip`** archive from the [**Releases**](https://github.com) page.
2. Extract the archive to a folder with write permissions (e.g., Desktop or `C:\Tools\`).
3. Double-click **`EasyImageAnalysis.exe`** inside the `EasyImageAnalysis` folder (the bundled Python FastAPI server starts and shuts down automatically in the background).

### Adding Custom `ImageOperation` Plugins
Drop custom `.py` operation modules into `EasyImageAnalysis/backend/image_operations/<category>/` and restart the application. See the [**Plugin Developer Guide**](docs/image_operation.md) for templates and CLI testing instructions (`core/image_operation_tests.py`).

---

## Tech Stack

* **Backend:** Python, FastAPI, Uvicorn, NumPy, SciPy, scikit-image, OpenCV, pandas, Pillow, `tifffile`
* **Frontend:** Flutter (Dart), `node_program_editor`, Flutter Desktop Multi-Window API, `ChangeNotifier`
* **Testing & Packaging:** `pytest`, FastAPI `TestClient`, `flutter_test` (`MockClient`), `integration_test`, PyInstaller (`--onedir`), PowerShell (`build_release.ps1`)

---

## Documentation & Project Tracking

* [**System Architecture & Design Specification**](docs/architecture.md) — Detailed breakdown of the DAG engine, `DataPolicy` schema, error-handling architecture, REST/SSE API contract, and Flutter state management.
* [**Plugin Developer Guide**](docs/image_operation.md) — Step-by-step manual for authoring and testing custom `ImageOperation` plugins.
* [**Testing & QA Matrix**](docs/TESTING.md) — Four-tier testing strategy across Python unit/API tests, plugin diagnostics, Flutter widget tests, and end-to-end smoke tests.
* [**Changelog**](CHANGELOG.md) — Semantic version release history (`Keep a Changelog`).
* [**Roadmap & Milestones**](https://github.com) — Active feature development and release milestones tracked via GitHub Projects and Issues.

---

## License

Distributed under the **GNU General Public License v3.0**. See [`LICENSE`](LICENSE) for details.
