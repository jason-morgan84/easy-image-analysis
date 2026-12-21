# Table of Contents

- [1. Document Changelog](#1-document-changelog)
- [2. Premise and Aims](#2-premise-and-aims)
  - [2.1 Educational](#21-educational)
  - [2.2 Intuitive](#22-intuitive)
  - [2.3 Expandable](#23-expandable)
- [3. System Backend Architecture and Class Structure](#3-system-backend-architecture--class-structure)
  - [3.1 Interaction between backend classes and frontend UI](#31-interaction-between-backend-classes-and-frontend-ui)
  - [3.2 Class Hierarchy](#32-class-hierarchy)
  - [3.3 Foundation Classes](#33-foundation-classes)
    - [3.3.1 DataType classes](#331-datatype-classes)
    - [3.3.2 Shape class](#332-shape-class)
  - [3.4 Composition classes](#34-composition-classes)
    - [3.3.1 Image Class](#331-image-class)
    - [3.3.2 Parameters Class](#332-parameters-class)
  - [3.4 Execution Classes](#34-execution-classes)
    - [3.4.1 ImageOperation Class](#341-imageoperation-class)
    - [3.4.2 ImagePackage](#342-imagepackage)
    - [3.4.3 ParameterPackage](#343-parameterpackage)
    - [3.4.4 ImageOperationDirectory Class](#344-imageoperationdirectory-class)
  - [3.5 Interface Classes](#35-interface-classes)
    - [3.5.1 Port Class](#351-port-class)
    - [3.5.2 Node Class](#352-node-class)
    - [3.5.3 Connection Class](#353-connection-class)
  - [3.6 WorkFlow Class](#36-workflow-class)
  - [3.7 Error Handling](#37-error-handling)
- [4 System Frontend and UI](#4-system-frontend-and-ui)
- [5 Development Plan](#5-development-plan)
  - [Stage 0 - Planning](#stage-0---planning)
  - [Stage 1 - Backend](#stage-1---backend)
  - [Stage 2 - Frontend](#stage-2---frontend)
- [6 Testing](#6-testing)
  - [6.1 – Backend Foundation Classes](#61--backend-foundation-classes)
    - [6.1.1 DataType](#611-datatype)
    - [6.1.2 Shape](#612-shape)
  - [6.2 – Backend Composition Classes](#62--backend-composition-classes)
    - [6.2.1 Image](#621-image)
    - [6.2.2 Parameters](#622-parameters)
  - [Stage 6.3 – Backend Execution Classes](#stage-63--backend-excecution-classes)
    - [6.3.1 ImageOperation](#631-imageoperation)
    - [6.3.2 ImageOperationDirectory](#632-imageoperationdirectory)
  - [6.4 Backend Interface Classes](#64-backend-interface-classes)
    - [6.4.1 Port Class](#641-port-class)
- [Versioning](#versioning)
- [8 Other Notes](#8-other-notes)
  - [7.1 Class design notes](#71-class-design-notes)
  - [7.2 Node design notes](#72-node-design-notes)

# 1 Overview
## 1.1 Problem Statement

Over the last 10 years, a lot of my research has been based on image analysis. In microscopy, generating quantifiable results relies on reproducible, multi-step image analysis pipelines. However, while both image processing tools (such as FIJI) and programming tools (such as Python) are extremely powerful powerful, there are three key barriers to entry for researchers:

1. Limited visual feedback: In multi-step pipelines, it is difficult to compare how intermediate states or final outputs change when varying pipeline methods or parameters. When changing a single parameter requires repeating all unrelated pipeline steps, this can prove intimidating to beginners.

2. Tool discovery: Identifying the right classical image processing operation—or understanding how parameters alter its output—often requires significant trial and error.

3. Data type and dimension mismatches: When it comes to programming tools, connecting functions from different libraries libraries frequently breaks due to incompatible array shapes (e.g., (Z, C, Y, X) vs. (C, Z, Y, X)), bit depths, or unbinarised inputs.

EasyImageAnalysis addresses these challenges with a node-based desktop application that combines a visual workflow editor with dual synchronised image viewers. Users construct pipelines via drag-and-drop nodes and receive immediate visual feedback as operations and parameters change.

## 1.2 Goals

* Reduce unnecessary complication: Routine boilerplate, such as compatible bit-depth conversions and array transposition, is handled automatically behind the scenes. Where this is not possible (for example, where thresholding is required to convert an 8-bit image to binary, or Z-projection is required to flatten a z-stack), the system provides guidance rather than failing silently.
* Intuitive and immediate: The interface centers on three main views: a node graph workspace and two independent, lockable image canvases for side-by-side comparison. Any parameter or graph change triggers downstream execution and updates active views.
* Modular and extendable: Image analysis operations are decoupled from the API and UI. New functions are implemented as self-contained Python modules (ImageOperation) dropped into a plugin directory, where they are validated, sandboxed, tested and dynamically rendered in the UI without modifying base application code.

## 1.3 Scope

* Supported image types: Targeted at 2D and 3D multi-channel images, standardised internally as 4D (C, Z, Y, X) tensors (with size 1 for singleton dimensions).
* Intentional exclusions: Time-lapse microscopy and videos are intentionally excluded, in order to focus on the tools required for image analysis (with the caveat that, to a certain extent, a z-stack and t-stack image are interchangeable). This is explicitly not image processing software, tools such as FIJI are already extremely capable for adjusting individual image properties, cropping, changing image metadata etc.
* Future plans: Planned long-term extensions include Markdown workflow documentation export, proprietary microscopy format readers (e.g., .czi), documented Python script generation and a simplified RGB mode for general science education (e.g., Foldscope microscopy).

## 1.4 Technology

* Backend engine (Python, FastAPI, NumPy, SciPy, scikit-image, Pillow, tifffile): Python has been chosen to make use of it's broad scientific imaging ecosystem, which is the standard starting point for quantitative microscopy. This is exposed by a local REST API (FastAPI) to decouple it from the UI.
* Desktop frontend (Flutter / Dart with node_program_editor): Flutter was chosen over Python GUI toolkits (such as PyQt) because of its access to powerful, customisable flow-chart canvas tools (node_program_editor) and simple, reactive state management (ChangeNotifier) that can handle rapid UI updates quickly and cleanly.
* Standalone distribution: Packaged as a self-contained Windows x64 release combining the compiled Flutter runner with a PyInstaller-bundled FastAPI server and an external image_operations/LUT plugin folder.

# 2. Architecture and Data Flow

![System Class Structure](/docs/class_structure.svg)

## 2.1 Backend Architecture

The image analysis pipeline is modeled as a directed acyclic graph (DAG) managed by the WorkFlow class, where Node instances are linked by Connection edges:
* ImageOperation (execution): Self-contained Python modules imported at startup into an ImageOperationDirectory. Each operation wraps a specific image analysis function (using NumPy, SciPy, scikit-image, or custom logic) alongside metadata declarations defining expected input/output data, tensor shapes and UI parameters.
* Node and Port (state and caching): Each Node wraps an ImageOperation and instantiates input and output Port objects. Every Port holds two attributes:
	- metadata (ImageMetadata or ParameterMetadata): Immutable constraints on data policy, dimensions, axis mapping and UI input.
	- data: Cached data (of a type described by a policy defined in the metadata)either transferred by an upstream Connection or generated as UI input. Caching at the port level, rather than in connections or shared operations, reduces data duplication and allows instant inspection of any intermediate step.
* Connection (validation and adaptation): Links an output Port of a source node to an input Port of a target node. Before data is transferred, Connections validate compatibility against target port metadata and applies automatic axis transposition or permitted type casting.

## 2.2 Frontend–Backend Interaction

The Flutter UI communicates with the Python backend over a local REST API (FastAPI), keeping graph state and heavy array computation on the backend while keeping UI interactions responsive:
1. Dynamic UI generation: On startup, the frontend fetches available ImageOperation and DataPolicy definitions from the API, automatically building the node palette and generating typed parameter input dialogs (text fields, sliders, dropdowns, checkboxes) without hardcoded UI per operation.
2. Optimistic graph editing, rollback and streaming: When a user adds, edits, connects, or deletes nodes, the frontend updates its canvas state immediately for responsive interaction and dispatches the mutation to WorkFlow. WorkFlow synchronously validates graph topology (preventing cycles and duplicate input connections) and shape/type compatibility; if rejected, the frontend automatically rolls back the local state change and surfaces a modal alert (ErrorDialogController). When a valid change triggers downstream graph execution, WorkFlow processes the pipeline asynchronously and streams any runtime execution errors back to the UI via FastAPI's StreamingResponse.
3. Live image generation: Selecting a node output routes a /image request to the backend, which slices the cached Port tensor at the requested Z-plane, applies channel LUTs and streams back a base64-encoded PNG for immediate comparison in the left or right image viewer (with optional canvas locking to freeze a reference output).

## 2.3 Classes

### 2.3.1 DataPolicy Classes

Data flows through WorkFlow as standard NumPy arrays and Python scalars. DataPolicy classes define the structural, numerical and conversion rules for each data category, ensuring reliable transfer between nodes.

**Enum (DataPolicy)**

All policies are registered in the DataPolicy Enum (constants.py). Using a __getattr__ dunder on the Enum, attribute and method lookups on an enum member (e.g., DataPolicy.ImageInt.type or DataPolicy.ImageInt.validate(...)) resolve to its backing policy class in type_policies.py without circular imports.

**BasePolicy Class**

Every policy inherits from BasePolicy, which defines:
* Core attributes:
	- policy_reference: Corresponding member in the DataPolicy Enum.
	- format: Broad structural category ("image", "array", "value", or "table").
	- dtype: Expected underlying data type (np.uint8, np.float64, np.int64, str, etc.).
  - dcontainer: Where dtype is contained within another data type (list, np.ndarray, pandas.DataFrame etc)
	- min_value / max_value: Optional inclusive numerical bounds enforced during validation.
	- description: Human-readable summary of the policy's purpose.
* Conversion Rules:
	- permitted_conversions: Target policies that allow silent, automatic casting by WorkFlow (e.g., ImageInt to ImageFloat).
	- warned_conversions: Conversions are still automatic, but also warn the user due to potential semantic loss (e.g., ImageBinary to ImageInt).
* Frontend Presentation Metadata:
	- id and colour: Human-readable label and hex port color sent to the Flutter UI.
	- default_lut_id: Optional default lookup table applied when rendering (e.g., "Binary", "Segmented").

BasePolicy also has three @classmethod utilities:
* validate(cls, val): Verifies container type (np.ndarray vs. scalar), dtype and min_value/max_value constraints.
* to(cls, value, dtype): Validates the input, checks permitted_conversions/warned_conversions then invokes _convert and re-validates the converted output.
* _convert(cls, value, dtype): Implemented by subclasses to execute policy-specific casting.

**Built-In Policies**

| Category (`format`) | Policy | Underlying `type` | Constraints and Conversion Notes |
| :--- | :--- | :--- | :--- |
| **Image** (`"image"`) | `ImageInt` | `np.uint8` | Range `0–255` (inclusive); auto-converts to `ImageFloat` |
| | `ImageFloat` | `np.float64` | Range `0.0–1.0` (inclusive); auto-converts to `ImageInt` |
| | `ImageBinary` | `np.uint8` | Values `{0, 1}`; auto-converts to `ImageSegmented`; warns on `ImageInt`/`ImageFloat` |
| | `ImageSegmented` | `np.uint8` | Integer region labels `0–255`; warns on `ImageInt`/`ImageFloat` |
| **Scalar** (`"value"`) | `ValueInt` | `np.int64` | Scalar integer; auto-converts to `ValueFloat` |
| | `ValueFloat` | `np.float64` | Scalar float; auto-converts to `ValueInt` |
| | `ValueString` | `str` | Scalar text value (e.g., file paths or channel names) |
| **Array** (`"array"`) | `ArrayInt` | `np.int64` | Multi-dimensional integer array; auto-converts to `ArrayFloat` |
| | `ArrayFloat` | `np.float64` | Multi-dimensional float array; auto-converts to `ArrayInt` |
| **Table** (`"table"`) | `Table` | `pandas.DataFrame` | Multi-dimensional table holding quantified data for output |

### 2.3.2 Shape Class and Dimension Transposition

Shape provides a standardised and validated representation of 4D microscopy dimensions across channels (c), depth (z), height (y) and width (x).

**Structure and Constraints**

* Enforced as 4 dimensions: This is defined by attributes *min_image_dimensions* = 4, *max_image_dimensions* = 4 and tuple *dimensions* = ('c', 'z', 'y', 'x'). Where dimensions are not required (such as 2D images or single-channel stacks), they have size 1 so downstream operations always receive predictable 4D arrays. Attributes defining min and max dimensions exist in case of future need.
* Strict validation: __init__(**kwargs) requires all members of _dimensions_ attribute and rejects missing or unexpected arguments. Property setters require int / np.integer values on every dimension.
• Pythonic class dunders: Implements __iter__, __getitem__, __setitem__ (accepting either string axis names like 'z' or integer indices 0–3), __copy__ / copy() and @classmethod helpers to_name(index) and to_index(name).

**Dual Roles**

Depending on context, Shape represents either size constraints or how image dimensions map to data array dimensions:
1. Dimension size constraints (ImageMetadata.image_shape_constraints): Used in metadata to define the required shape of an associated image. For example, Shape(c=1, z=-1, y=-1, x=-1) defines a single channel while accepting any Z/Y/X size (-1 indicates no constraint).
2. Dimension array mappings (ImageMetadata.image_map): Maps defined image dimensions (c, z, y, x) to NumPy array dimensions 0–3 (e.g., (C, Z, Y, X) vs. (Z, C, Y, X)), allowing Connections to automatically detect and fix mismatches.

**Dimension Transposition (transpose)**

transpose(value, current_shape, new_shape) reorders a 4D np.ndarray (*value*) from its source dimension mapping (*current_shape*) to a target dimension mapping (*new_shape*) using np.transpose. This allows quick, automatic adjustment of images during data transfer between connected operations.

## 2.3.3 Metadata Definitions (metadata.py)

Metadata classes define the structural and UI expectations for every Port on a Node, separating data definitions and requirements from actual values.

### 2.3.3.1 ImageMetadata

Defines expectations for image inputs and outputs on an ImageOperation:
* allowed_formats: List of the DataPolicy formats permitted in ImageMetadata (["image"])
* dtype: A DataPolicy member whose format is in allowed_formats (any of ImageInt, ImageFloat, ImageBinary, or ImageSegmented).
* image_shape_constraints: A copy of a Shape instance specifying the expected image dimension sizes (where -1 indicates any size is permitted, e.g., Shape(c=1, z=-1, y=-1, x=-1) for single-channel operations).
* image_map: A copy of a Shape instance mapping image dimensions (c, z, y, x) to NumPy array dimensions 0–3, to allow automatic transposition and checking that the pixel array matches image_shape_constraints.
* user_input: Fixed to False for image. Provides consistency alongside ParameterMetadata.

### 2.3.3.2 ParameterMetadata

Defines expectations for non-image inputs and outputs and, where necessary, contains instructions for the Flutter UI to automatically create parameter user inputs without operation-specific UI code:
* allowed_formats = List of the DataPolicy formats permitted in ParameterMetadata (["value", "array", "table"])
* data_policy: A DataPolicy member whose format is in allowed_formats (ValueInt, ValueFloat, ValueString, ArrayInt, ArrayFloat, or Table).
* user_input (bool, default False): When False, the parameter is supplied via a graph connection from an upstream node; when True, the value is configured directly by the user in the node's UI dialog.
* ui_element: Required string identifier when user_input=True specifying the Flutter input widget (e.g., text box, slider, dropdown, checkbox).
* ui_element_options (dict): Configuration dictionary for the UI control (e.g., slider min/max bounds or dropdown options). When user_input=True, a "default" key castable to dtype.dtype is enforced at instantiation.

## 2.3.4 Execution and Plugin Classes

Plugin execution and discovery are separated into two classes:
1. ImageOperation (runtime execution safety)
2. ImageOperationDirectory (discovery, sandboxing and import validation)

This separation allows trusted, hardcoded I/O operations such as load_image and save_image, which require file-system access and lack either an image input or output (both of which break rules on imported ImageOperations) to coexist with strictly sandboxed user plugins.

For a complete guide and sample code on writing custom plugins, see image_operation.md.

### 2.3.4.1 ImageOperation (image_operation.py)

Each ImageOperation holds a single image analysis algorithm, along with its metadata contracts and code to be execute. Because multiple Node instances in a workflow can reference the same ImageOperation, the class resets inputs and outputs on every run:

* Identification and description:
  - id and name: code-facing and user-facing identifiers
  - version and category: populated on import based on version in module file and file location
  - docs and alerts: User-facing documentation and optional usage warnings shown to user when a node is added.
* Metadata:
	- input_image_metadata, output_image_metadata: Dictionaries mapping input names to ImageMetadata schemas.
	- input_parameter_metadata, output_parameter_metadata: Dictionaries mapping input names to ParameterMetadata schemas.
* Runtime data buffers: input_image, input_parameter, output_image and output_parameter hold dictionaries keyed identically to their metadata schemas (validated on assignment and cleared between runs via reset_input() / reset_output()).
* Code execution:
  - execute: holds code that is run during node activation - this is written as part of each ImageOperation
  - run_code: Wraps execute() with pre- and post-execution checks:
    1. Verifies execute() has functional code (check_code()).
    2. Validates all present input dictionaries against their metadata schemas.
    3. Clears previous outputs and snapshots input arrays/values (copy.deepcopy).
    4. Executes execute() and catches and chains any runtime exceptions.
    5. Validates generated outputs against output metadata and checks that execute() did not change any input data.

### 2.3.4.2 ImageOperationDirectory (image_operation_directory.py)

Scans backend/image_operations/ on startup using pkgutil and importlib, carris out checks on any plugins found, then registers them in a dictionary of ImageOperations, alongside trusted hard coded operations.
* Category and folder discovery: Scans one level of subdirectories under backend/image_operations/. Each subfolder's __init__.py defines its UI category and optional ignore or test flags (isolating test-only ImageOperations from production ImageOperations).
* Plugin validation (import_file): Before any external .py plugin is imported, it must pass five checks:
	1. AST import sandboxing (check_imports): Parses the module's Abstract Syntax Tree (ast.parse / ast.walk) and rejects any import or from...import not in the permitted_imports list (constants.py). This blocks file I/O, networking, or subprocess execution.
	2. Version compatibility (version_image_map): Checks the module-level version = "MAJOR.MINOR.PATCH" string and sends module to the matching major-version loader.
	3. Input/output contract check (check_inputs_outputs): Checks that every imported plugin defines at least one image input (input_image_metadata) and at least one output (output_image_metadata or output_parameter_metadata). This is to keep ImageOperations focussed on image analysis rather than data analysis.
	4. Execution test (test_function): Generates synthetic image data (sample_data) matching image_shape_constraints and image_map and parameter data using default values, then runs run_code() end to end to check valid output before registration.
* Error handling: Any plugin that fails these checks is rejected and recorded via error_handling.log without preventing valid operations from importing or the server from starting.

## 2.3.5 Graph element classes (interface_classes.py)

Three classes are used to position ImageOperations within the WorkFlow graph: Port (buffers data), Node (wraps ImageOperations) and Connection (directed edge with automatic data conversion rules).

### 2.3.5.1 Port

Ports act as the typed data buffer between a Node and its underlying ImageOperation. Ports are created on Node instantiation and data passes through the graph from *Connections* to *Ports* to *ImageOperations*, back to *Ports* and *Connections*. They hold metadata defining data constraints and cached input/output data:
* Attributes:
	- port_id and port_name: Unique namespaced identifier ("image.<name>" or "parameter.<name>") and user-facing label.
	- node_id: Identifier of the owning Node.
	- is_input (bool): Distinguishes input ports from output ports.
	- metadata (ImageMetadata or ParameterMetadata): Defines data expectations, added from ImageOperation on Node instantiation.
	- data: Cached data of type defined by metadata.data_policy.
* Automatic data validation: Setting port.data automatically runs metadata.data_policy.validate(value) and (for ImageMetadata) check_image_shape(...), guaranteeing that invalid types, out-of-range values or mismatched dimensions are caught immediately.

### 2.3.5.2 Node

Wraps an instance of an ImageOperation within the workflow graph, manages port initialization, readiness flags and ImageOperation execution. Multiple Nodes may reference the same ImageOperation without conflicts:
* Attributes:
	- node_id: Unique graph identifier (e.g., "node.gaussian_blur.0").
	- image_operation: Reference to the underlying ImageOperation.
	- input_ports and output_ports: Dictionaries of Port objects auto-generated from the operation's metadata dictionaries on instantiation (with default values for user_input parameters).
	- is_ready (bool): True only when all required input ports have valid connections or user-supplied defaults. False until set during Workflow updates.
	- needs_update (bool): Dirty flag marking whether upstream changes require re-execution. Set during Workflow updates.
* ImageOperation execution (activate_node):
	1. Checks is_ready == True (raising ActivationError if not).
	2. Resets transient input/output buffers on image_operation.
	3. Maps cached input_ports data into the operation's input dictionaries (reference_input_data()).
	4. Executes image_operation.run_code().
	5. Copies outputs back into output_ports (cache_output_data()), triggering Port validation and clears the operation's buffers.

### 2.3.5.3 Connection

Connections represent directed edges within the Workflow, linking an output Port on a source node to an input Port on a target node:
* Attributes:
	- connection_id: Unique edge identifier assigned by WorkFlow.
	- source_port and target_port: Validated Port references defining data flow direction.
	- transpose (Shape | None): Map for transposition applied if source and target image_map orders differ. If required, defined by Workflow on connection creation.
	- convert (DataPolicy | None): DataPolicy to be converted to during transfer. If required, defined by Workflow on connection creation.

### 2.3.6 WorkFlow Class (workflow.py)

WorkFlow is the central class describing and updating the graph, holding dictionaries of nodes and connections, carrying out structural and type checks propagating dirty flags (needs_update) and executing downstream nodes where required.

![System Class Structure](/docs/data_flow_diagram.svg)

**Graph Mutation Operations**

* add_node(image_operation_id, id=None): Creates a Node wrapping the requested operation from ImageOperationDirectory and registers it under a unique key ("node.<operation_id>.<max_id>").
* edit_node(node_id, values): Updates node parameter values from user-input, by checking new values against Port policies, writing the new values to input_ports, then flagging the edited node and all downstream nodes (get_downstream_nodes) with needs_update = True.
* delete_node(id): Removes a node and all attached connections and flags downstream nodes as needing updates.
* add_connection(source_port, target_port, id=None): Adds a connection between source_port and target_part. First, carries out synchronous checks before instantiating a Connection, to ensure the Connection is permitted and to define *transpose* and *convert* attributes:
	1. Structural topology check (structure_check): Checks for self-connections, inverted directions, multiple connections into a single input port or loops (via recursive depth-first loop_check).
	2. Data policy check (type_check): Verifies that the target port's DataPolicy matches the source port or appears in permitted_conversions/warned_conversions, sets Connection *convert* attribute if needed.
	3. Image shape check (shape_check_metadata): Rejects explicit shape contradictions, for example, where a fixed c=4 output connects to a strict c=1 input (further image shape checks are made on graph update, to catch contradictions from an output with an unconstrained dimension "-1"). Where required, calculates required Shape axis transpositions (image_map) for *transpose* attribute. 
* New Node or Connection IDs can either be passed into functions (usually from UI) or generated based on max_id, which increments with each new element.

**Graph Traversal**

* get_next_nodes - returns a list of node ids of node(s) immediately after an input Node, Port or Connection.
* get_previous_nodes - returns a list of node ids of node(s) immediately before an input Node, Port or Connection.
* get_downstream_nodes - returns a list of node ids of all nodes downstream of a given Node, Port or Connection.
* get_graph_map - uses previous graph traversal functions to carry out a recursive, depth-first-search, generating an ordered list of graph nodes from the given source_node and moving through the graph.

**Graph Execution (update_graph)**

update_graph runs through the graph, executing any node flagged as needs_update sequentially. It is not automatically run on other changes, but needs to be explicitly called. It carries out the following:

1. Graph ordering (get_graph_map): Identifies all entry-point source nodes (registered in io_image_operations.start_nodes, such as load_image) and passes them to get_graph_map to produce an ordered execution list (ordered_node_list).
2. Readiness evaluation (is_ready): For each node in order, checks that all non-UI input ports have active connections and all upstream parent nodes have is_ready == True. Incomplete branches are skipped safely without halting unrelated branches.
3. Node execution (needs_update): Nodes whose inputs have not changed (needs_update == False) reuse their cached output_ports data. For dirty nodes (needs_update == True), WorkFlow:
	- Runs runtime shape checks (shape_check_data) comparing actual image dimensions from source_port.data with defined target_port metadata.
	- Applies pre-computed *transpose* axis reordering and *convert* type conversions, where required.
	- Copies data from source_port to target_port, invokes active_node.activate_node() and resets needs_update = False.

## 2.4 Other Functions - Data Validation and Error Logging

Two utility modules, data_checks.py and error_handling.py, combine a single set of data and metadata validation functions and prvoide structured logging tools.

### 2.4.1 Data Validation and Sample Data Generation (data_checks.py)

Provides reusable, layered data checkers shared by ImageOperation, Port and ImageOperationDirectory:
* check_metadata_dictionary(): Checks that metadata containers are dictionaries whose values match the expected class (ImageMetadata or ParameterMetadata).
* check_data_dictionary(...): Checks that data dictionaries exist to where metadata is declared and that every data key maps to a defined metadata key.
* check_data_dictionary_value(...): Validates every data value against its corresponding metadata DataPolicy (check_data_type) and, for image ports, checks Shape dimension constraints (check_image_shape).
* sample_data(...): Generates zero-filled or uniformly randomised NumPy arrays (data_policy.dcontainer == True) or scalar values bounded by min_value and max_value. Used in ImageOperation testing and unit testing.

### 2.4.2 Exception Classes and Logging (error_handling.py)

* Custome Exceptions: Defines exception classes (ConnectionError, ActivationError, MissingDataError, VersionError, GraphError, ExportError, ShapeError) alongside standard Python TypeError and ValueError checks.

* LogItem and log(...): A class defining a structure to record errors/failures (time, error, message, class_name, function_name and optional identifier such as node_id or port_id) and a log() function to appends the LogItem to an in-memory queue (workflow_logger) for API consumption and appends a formatted entry to backend/log.txt.

# 3 Error Handling

DAG image analysis pipelines may encounter invalid connections, mismatched image/array dimensions, incompatible user parameters or runtime execution errors. EasyImageAnalysis uses a layered error handling architecture to make sure problems are spotted, logged and, where necessary, brought to the users direct attention, without crashing the application or leaving the UI out of sync.

## 3.1 Layered Exception Chaining

Error detection and reporting are separated across architectural layers:
1. Low-level exceptions: Foundation classes (Shape, BasePolicy, Metadata, Port, data_checks) are separated from logging and UI logic. Whenever an failure occurs, they raise Python or custom exceptions immediately.
2. Context wrapping and logging: Mid-level classes (WorkFlow and ImageOperationDirectory) catch low-level exceptions, combine them with execution context (class_name, function_name and/or target node_id/port_id), then record LogItem entries in memory and on disk (backend/log.txt).
3. User information: Where required, the results of any exceptions are passed to the user, either implicitly (a node not being added to the graph, an image not being shown) or explicitly with an error dialogue, via API/UI communication methods described below.

The aim of this system is to catch errors while allowing unaffected aspects of code to continue unaffected. For example, broken plugins in backend/image_operations/ are quarantined during startup without preventing valid operations from loading, or a failing WorkFlow node will not affect preceeding nodes or unrelated branches.

## 3.2 API Error Delivery (Synchronous vs. Asynchronous)

Because graph changes involve both fast structural checks and potentially longer-running image analyses, FastAPI delivers errors to the Flutter frontend using two channels:
* Synchronous HTTP responses: Immediate validation rejections, such as a incompatible connections or mismatched data types, return structured error details directly as part of the FastAPI response from the function (add_connection, add_node etc) called.
* Asynchronous error streaming (StreamingResponse): When a valid graph change leads to a graph update, WorkFlow.update_graph runs asynchronously via FastAPI BackgroundTask. It therefore streams any runtime execution errors back to the UI in real time over a persistent StreamingResponse connection.

## 3.3 Frontend Recovery, Warnings and User Alerts

The Flutter client combines reactive error presentation (ErrorDialogController) with defensive state recovery:
* UI rollback: When a synchronous graph change is rejected by the backend, CustomNodeEditorController automatically reverts its local node or connection change so the canvas doesn't drifts from backend state, along with triggering an error dialogue.
* Alerts and warnings: ErrorDialogController shows runtime errors, ImageOperation usage alerts and warned_conversions (such as unbinarising an ImageBinary mask into an ImageInt) with optional expandable stack details and user alert muting.
* Safe canvas fallback (mockImage Mode): If an /image request fails or targets an unpopulated port, ImageCanvas renders a local blank placeholder image and enters mockImage mode, diabling pan and zoom gestures until valid image data is restored.

# 4 Plugin Architecture and Security

A central design goal of EasyImageAnalysis is allowing researchers to extend the image analysis tools available, while learning programmatic image analysis, by dropping standalone Python modules into backend/image_operations/ without modifying core application code or UI views. Because executing user-supplied scripts introduces security and stability risks, external plugins pass through a multi-stage sandboxing, validation and testing pipeline.

*For a step-by-step developer guide and sample templates for writing plugins, see image_operation.md.*

# 4.1 Plugin Structure and Discovery

Plugins are organised one folder deep under backend/image_operations/<category>/<operation>.py:
* Package metadata (__init__.py): Each category subfolder defines a UI category label alongside optional ignore or test flags to isolate test fixtures from production builds.
* I/O separation: Trusted built-in operations that require direct filesystem access or lack either an input or output image (LoadImage, SaveImage, LoadImageBinary in core/io_image_operations.py) are registered directly into ImageOperationDirectory and bypass import sandboxing.
* External plugin requirements: Every user-contributed .py file must contain a version = "MAJOR.MINOR.PATCH" string and subclass ImageOperation, as well as implementing execute() and defining ImageMetadata and ParameterMetadata (which automatically generate UI input controls such as sliders, dropdowns, file pickers and text fields).

# 4.2 Security and Import Sandboxing

Before any external .py plugins are registered in ImageOperationDirectory, import_file() enforces four security and compatibility checks:
1. AST import checking (check_imports): Parses the plugin's Abstract Syntax Tree (ast.parse / ast.walk) before registration and inspects every ast.Import and ast.ImportFrom node. Any module outside the permitted_imports list in constants.py (currently core, math, numpy, pandas, scipy, skimage, ndimage, PIL) raises an ImportError, blocking file I/O, networking or subprocess execution.
2. Version gating (version_image_map): Validates the MAJOR.MINOR.PATCH version string and routes instantiation through major-version compatibility loaders (currently major version 2), rejecting incompatible versions with a VersionError.
3. Structural I/O verification (check_inputs_outputs): Checks that every external plugin defines at least one image input (input_image_metadata) and at least one output (output_image_metadata or output_parameter_metadata).
4. Synthetic data testing (test_function and run_code): Generates synthetic 4D tensors (sample_data) matching the plugin's ImageMetadata, populates default user_input parameters and executes run_code(). The checks that outputs match declared output Metadata confirm that the plugin did not mutate its input arrays.

Any plugin failing validation is not-loaded, but logged to backend/log.txt, without interrupting valid plugins or application startup.

# 4.3 Standalone Plugin Developer Test Harness (image_operation_tests.py)

To give plugin authors quick feedback while developing new operations, core/image_operation_tests.py provides a command-line runner (python core/image_operation_tests.py <operation_name> <folder>):
* 30-Point diagnostics: Runs the plugin through ImageOperationDirectory.import_file and maps any caught exception against 30 ordered TestItem checks to pinpoint the exact failure stage (import allow-list, version format, metadata types, missing default values, shape mismatches, input mutation, or runtime execution).
* Real biological sample verification (test_sample_data): Loads real 8-bit or binary fluorescence microscopy TIFFs (backend/images/), crops and transposes them to match the plugin's image_shape_constraints and image_map, executes the operation and exports the resulting TIFF stacks to image_operations/image_operation_test_output/ for visual inspection.
* Diagnostic report: Creates a formatted pass/fail breakdown (test_<operation_name>.txt) with indented exception-chain trees (└─>) so authors can trace errors without inspecting backend stack traces.

# 5 Functions for backend/frontend communication

## 5.1 import_lut

Imports image files for use as LUTs.
Image files must be 8bit RGB images of heigh 1 pixel and width 256 pixels.
The folder scanned is defined in frontend_operations.py.

## 5.2 create_image

Takes input of image, a dictionary of channels: LUTs for output, desired image centre, desired z slice and desired zoom level.
Returns a numpy uint8 array defining RGB output image for use in front end.

min and max zoom values as well as output frame size are defined in frontend_operations.py (for now.)

## 5.3 create_frontend_node_description

Creates an object of class FrontendNodeDescription that generates a description of a sample node for a given ImageOperation, which includes:
* id: ImageOperation id
* name: ImageOperation name
* category: ImageOperation category
* docs: ImageOperation docs
* alerts: ImageOperation alerts
* ports: list of all ports (data input/output via workflow) in format FrontendPortDescription
* parameters list of all parameters (data input via UI) in format FrontendPortDescription

This uses the class FrontendPortDescription, which includes:
* name: port_name
* id: port_id as it would be created by a node
* dtype: port data dtype
* is_input = whether port is input or output
* user_input_method: for parameters. the defined user input method
* user_input_options: for parameters, any options associated with user input methoduser_input_options

## 5.4 FastAPI setup and functions in main.py

Data will be transferred between the API and frontend using FastAPI in python and http in flutter.

main.py does the following on startup:
* creates the main class variables (ImageOperationDictionary, WorkFlow and log) and performs preliminary setup.
* creates lists dictionary of all available ImageOperations (in dictionary of FrontendNodeDescription class) and all possible types (in dictionary of FrontendTypeDescription) and presents to front end for setup (using app.get("/operations") and app.get("/types"))

It also has the following FastAPI functions to perform specific tasks:
* get_new_node: on creation of a new node by the user, uses *workflow.add_node* to add a node with provided id to API workflow. Returns status as "completed" if new node is in workflow.nodes dictionary or "failed" if it isn't, along with list of downstream nodes affected by creation (in all predictable circumstances, this will be no nodes).
* get_add_connection: on creation of a new connection by the user, uses *workflow.add_connection* to add a connection using id provided to API by frontend. Returns status as "completed" if new node is in workflow.nodes dictionary or "failed" if it isn't. If sucessful, also provides list of affected downstream nodes.
* get_remove: on removal of node(s) or connection(s) by user, receives a list of all node and connection ids to be removed. Uses *workflow.remove*. **Note: this considers a success if all nodes and connections are not found in the relevant dictionaries, not that they were previously present and are now removed**. Returns status as "completed" if successful and "failed" if not.
* get_set_params: on editing node UI parameter(s) by user, uses *workflow.edit_node* to change value(s). Returns "completed" if all provided node parameters are changed to their given values, along with list of affected downstream nodes, "failed" if not.
* get_image: On request by frontend, uses *create_image* to convert output of a specific node and port to a RGB image, then converts that to a png and 64 bit string byte stream. When sucesfful, returns "completed", no. channels (c_max) and no. Z slices (z_max). **NOTE ON BEHAVIOUR**: Currently, to return a blank image on UI setup (when no port or node is provided), if get_image can't find the given node or port, it will return a "completed" alongside a blank (black) image and c_max = z_max = 1. If it's provided with incorrect data (an out of range z value for example) it will return "failed".

# 6 System Frontend and UI

## 6.2 Planned UI layout
![UI diagram](/docs/UI.svg)
 
1.	Input* image view
2.	Output* image view
3.	Workflow view
4.	Z-slice selector if Z-stack and mouse-over
5.	Lock the windows – if windows are locked, changes to zoom/pan on one effects the other – otherwise, can move and zoom independently.
6.	View node toggle
7.	Add connector button
8.	Node view, categorised by tabs
9.	Menu bar
10.	Channel options view toggle (allows selection of LUTs, what channels are visible etc)

*both views can be toggled to view the outputs of other nodes by clicking the node (for the output view) or shift-clicking the node (for the input view). Zoom using mouse wheel, double right clicking/left clicking. Pan by dragging and/or scroll bars. 

## 6.3 Widgets

## 6.3.2 ImageCanvas

## 6.4 Notifiers
### 6.4.1 ImageStateController

This defines the image content of any ImageCanvas widget (each ImageCanvas requires an ImageStateController). It holds the following variables:

* nodeID - the ID of the current node shown
* portID - the ID of the port within that node taht's being shown
* z - the current z-slice shown
* c - the channel(s) shown - not currently implemented beyond this
* zoom
* xCentre
* yCentre
* mockImage - flag that is set to true on startup and following API/connection errors. When mockImage is true, zoom and pan functions are disabled. mockImage is set to false when an image is sucesfully returned from the API.
* isLocked - flag describing canvas lock state.

On implementation of zoom and panning.


It also holds a constant defining the ID of the canvas it's attached to, which is set at instantiation.



It contains one function, onLockImage. This is responsible for communicating with the API when an image has been locked, allowing the API to store the current data from that image in a way that is protected from any WorkFlow changes that might effect it:
* Each canvas has its own "Lock Image" button.
* When pressed, the button calls onLockImage().
    - Button is a visible toggle
* This communicates with the API, giving it the identifier of that canvas (left or right) and the current node/port.
* The API then saves the entire output image (all channels, all z-slinces) to a dictionary (with key the canvas identifier)
* On changing anything to do with that node (z-slice, channels, zoom, pan) the API checks if the canvas is locked.
* If the canvas is locked (defined by dictionary key matching current canvas identifier being present), 
  it uses the saved image to generate a new image for the frontend.
* Once the canvas is unlocked, the key for that canvas is removed from the dictionary.

### 6.4.2 ErrorDialogController
This acts as a notifier to define when an error dialog should be shown. It contains three variables:
* visible (set as false at instantiation) - whether an error dialog should be shown
* title - the title of any error dialog
* message - the message of any error dialog

It also contains two functions:
* popDialog - sets visible to true. This accepts a title and message and notifies listeners to changes.
* killDialog - sets visible to false and notifies listeners

Currently, ErrorDialogs are part of a stack in main.dart, controlled by errorController. If errorController.visible is false, an AlertDialog is not shown. If errorController.visible is True and AlertDialog is shown with an "OK" button that calls errorController.killDialog. errorDialog.popDialog is pulled by various functions when an error occurs or a warning needs to be given.


# 7 Testing and Quality Assurance Strategy

To ensure reliability across numerical operations, asynchronous API communication and reactive desktop UI states, four tiers of testing are used, spanning Python and Flutter.

*For the detailed test-case matrix and module coverage checklist, see [`docs/TESTING.md`](TESTING.md).*

## 7.1 Testing Tiers

1. **Backend unit tests and API integration tests (pytest + FastAPI TestClient):**
   * Type, shape and graph logic: Validates DataPolicy casting/bounds, Shape 4D dimension checks and axis transposition (transpose), Metadata compliance, WorkFlow DAG cycle/shape/type validation and dirty-node graph updates.
   * Plugin imports: Tests ImageOperationDirectory against intentionally failed imports (unpermitted module imports, invalid versioning, missing metadata keys, input array mutation or incorrect output formats).
   * REST & streaming: Tests FastAPI routes (/operations, /types, /new_node, /add_connection, /set_params, /image, /lock_image) via TestClient to check JSON data, conversion of numpy arrays to PNG for data transfer and streamed background execution errors.

2. **Plugin diagnostic harness (image_operation_tests.py):**
   * Automated 30-point import checks and randomised/biological sample image testing executed at startup (ImageOperationDirectory.test_function) and via the standalone command-line report generator (test_<operation>.txt) when creating new ImageOperation modules.

3. **Frontend controller and widget Tests (flutter_test + MockClient):**
   * Graph controller and rollback:** Intercepts HTTP traffic via http.MockClient to test graph changes in CustomNodeEditorController, automatic rollback and ErrorDialogController alerts on backend rejection and ImageStateController notifications on changing image slice/zoom/pan or lock status.
   * Isolated and combined widget tests: Mounts ImageCanvas and/or WorkflowCanvas in widget tests to test image manipulation (Z-slider, zoom, pan and lock tools), UI parameter inputs and reactive image updates without a live Python process.

4. **Desktop Smoke Tests (integration_test):**
   * Launches the compiled Windows application against a live FastAPI backend (127.0.0.1:8000), with automated node placement, port wiring, parameter editing, image locking to verify that no unexpected ErrorDialogController alerts appear.
 
# 8. Building, Packaging and Versioning

## 8.1 Versioning & Release Governance
* Unified repo and versioning: Both the Python backend and Flutter frontend live in a single repository and ship under a unified release tag (MAJOR.MINOR.PATCH, e.g., v2.2.0) to guarantee compatibility between the REST API and desktop client.
* Scoped commit history: Git commits follow Conventional Commit scopes (feat(api):, feat(ui):, fix(api,ui)), to separate backend changes from frontend UI updates cleanly.
* Plugin versioning: Individual ImageOperation modules contain a version = "MAJOR.MINOR.PATCH" attribute checked on startup by ImageOperationDirectory.version_image_map to prevent incompatible legacy plugins from executing against updated metadata expectations.
* Github project and milestons: Active feature development, bug tracking, and release milestones (Releases 1–5) are managed publicly via GitHub Projects and Issues.

## 8.2 Automated Build Pipeline (build_release.ps1)
Releases are assembled into a self-contained Windows x64 application via build_release.ps1:

1. Single-source-of-truth dependency handling: constants.py defines permitted_imports (sandboxed plugin libraries) and other_imports (trusted core I/O libraries such as tifffile). build_release.ps1 gets these dictionaries directly at build time to prevent missing-module errors when plugins import scientific libraries.
2. Backend freezing (PyInstaller --onedir): Packages main.py and the Python scientific stack into backend/backend_server.exe and backend/_internal/, while excluding image_operations so plugin scripts can be edited.
3. Frontend compilation (flutter build windows --release): Compiles the Flutter desktop code into EasyImageAnalysis.exe then copies backend_server and asset directories (image_operations/, luts/, images/) into a single application directory, stripping __pycache__ and test-only folders.

## 8.3 Runtime Path Resolution & Process Lifecycle
* Frozen vs. development path definition: Checks sys.frozen on startup so backend_path and project_root_dir can be defined correctly whether running un-frozen in VS Code or packaged inside backend_server.exe.
* Subprocess lifecycle: When EasyImageAnalysis.exe launches, startBackend() detects backend_server.exe, spawns it as a child process, checks /check_ready until FastAPI is ready and creates AppLifecycleListener.onExitRequested to terminate backend_server.exe when the application window closes.


# 7 Building Releases

build_release.ps1 creates a single build directory containing a backend_server.exe file containing the API, communicating with a flutter .exe file containing the UI.

This uses PyInstaller to compile an .exe of the API, using a one directory build that collects all permitted and required modules (defined in constants.py). backend_server.exe creates a uvicorn server allowing the UI to communicate with the API.

flutter build is used to create a UI .exe, which starts by starting  backend_server.exe, checking its communicating correctly and using the received data to build the UI.

The build as a whole contains separate folders for LUTs and ImageOperations, allowing users to drag-and-drop new files and for default images.

This results in the following folder structure:

EasyImageAnalysis
  ↳ backend
    ↳ _internal - contains required Python assets
    ↳ image_operations - contains ImageOperation files
    ↳ luts - contains LUTs
    ↳ images - contains default images
    ↳ backend_server.exe
    ↳ log.txt
  ↳ data - contains required Flutter assets
  ↳ Easy Image Analysis.exe


# 9 Versioning

Versioning and changelogs are implemented using the "keep a changelog" 1.1 format (https://keepachangelog.com/en/1.1.0/).

This is unit tested for __version__ existing in __init__.py in the core directory and that the version number complies with semantic major.minor.patch versioning.

For now, version checks within the code are limited to the ImageOperationDirectory class, which checks the version number in imported modules to use import code that corresponds to the ImageOperation class structure at that defined version.





