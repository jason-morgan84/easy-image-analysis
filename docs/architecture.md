# Table of Contents

- [1. Document Changelog](#1-document-changelog)
- [2. Premise and Aims](#2-premise-and-aims)
  - [2.1 Educational](#21-educational)
  - [2.2 Intuitive](#22-intuitive)
  - [2.3 Expandable](#23-expandable)
- [3. System Backend Architecture & Class Structure](#3-system-backend-architecture--class-structure)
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

3. Data type & dimension mismatches: When it comes to programming tools, connecting functions from different libraries libraries frequently breaks due to incompatible array shapes (e.g., (Z, C, Y, X) vs. (C, Z, Y, X)), bit depths, or unbinarized inputs.

EasyImageAnalysis addresses these challenges with a node-based desktop application that combines a visual workflow editor with dual synchronized image viewers. Users construct pipelines via drag-and-drop nodes and receive immediate visual feedback as operations and parameters change.

## 1.2 Goals

* Reduce unnecessary complication: Routine boilerplate, such as compatible bit-depth conversions and array transposition, is handled automatically behind the scenes. Where this is not possible (for example, where thresholding is required to convert an 8-bit image to binary, or Z-projection is required to flatten a z-stack), the system provides guidance rather than failing silently.
* Intuitive and immediate: The interface centers on three main views: a node graph workspace and two independent, lockable image canvases for side-by-side comparison. Any parameter or graph change triggers downstream execution and updates active views.
* Modular and extendable: Image analysis operations are decoupled from the API and UI. New functions are implemented as self-contained Python modules (ImageOperation) dropped into a plugin directory, where they are validated, sandboxed, tested and dynamically rendered in the UI without modifying base application code.

## 1.3 Scope

* Supported image types: Targeted at 2D and 3D multi-channel images, standardised internally as 4D (C, Z, Y, X) tensors (with size 1 for singleton dimensions).
* Intentional exclusions: Time-lapse microscopy and videos are intentionally excluded, in order to focus on the tools required for image analysis (with the caveat that, to a certain extent, a z-stack and t-stack image are interchangeable). This is explicitly not image processing software, tools such as FIJI are already extremely capable for adjusting individual image properties, cropping, changing image metadata etc.
* Future plans: Planned long-term extensions include Markdown workflow documentation export, proprietary microscopy format readers (e.g., .czi), documented Python script generation, and a simplified RGB mode for general science education (e.g., Foldscope microscopy).

## 1.4 Technology

* Backend engine (Python, FastAPI, NumPy, SciPy, scikit-image, Pillow, tifffile): Python has been chosen to make use of it's broad scientific imaging ecosystem, which is the standard starting point for quantitative microscopy. This is exposed by a local REST API (FastAPI) to decouple it from the UI.
* Desktop frontend (Flutter / Dart with node_program_editor): Flutter was chosen over Python GUI toolkits (such as PyQt) because of its access to powerful, customisable flow-chart canvas tools (node_program_editor) and simple, reactive state management (ChangeNotifier) that can handle rapid UI updates quickly and cleanly.
* Standalone distribution: Packaged as a self-contained Windows x64 release combining the compiled Flutter runner with a PyInstaller-bundled FastAPI server and an external image_operations/LUT plugin folder.

# 2. Architecture and Data Flow

![System Class Structure](/docs/class_structure.svg)

## 2.1 Backend Architecture

The image analysis pipeline is modeled as a directed acyclic graph (DAG) managed by the WorkFlow class, where Node instances are linked by Connection edges:
* ImageOperation (execution): Self-contained Python modules imported at startup into an ImageOperationDirectory. Each operation wraps a specific image analysis function (using NumPy, SciPy, scikit-image, or custom logic) alongside metadata declarations defining expected input/output data, tensor shapes, and UI parameters.
* Node & Port (state and caching): Each Node wraps an ImageOperation and instantiates input and output Port objects. Every Port holds two attributes:
	- metadata (ImageMetadata or ParameterMetadata): Immutable constraints on data policy, dimensions, axis mapping and UI input.
	- data: Cached data (of a type described by a policy defined in the metadata)either transferred by an upstream Connection or generated as UI input. Caching at the port level, rather than in connections or shared operations, reduces data duplication and allows instant inspection of any intermediate step.
* Connection (validation and adaptation): Links an output Port of a source node to an input Port of a target node. Before data is transferred, Connections validate compatibility against target port metadata and applies automatic axis transposition or permitted type casting.

## 2.2 Frontend–Backend Interaction

The Flutter UI communicates with the Python backend over a local REST API (FastAPI), keeping graph state and heavy array computation on the backend while keeping UI interactions responsive:
1. Dynamic UI generation: On startup, the frontend fetches available ImageOperation and DataPolicy definitions from the API, automatically building the node palette and generating typed parameter input dialogs (text fields, sliders, dropdowns, checkboxes) without hardcoded UI per operation.
2. Optimistic graph editing, rollback and streaming: When a user adds, edits, connects, or deletes nodes, the frontend updates its canvas state immediately for responsive interaction and dispatches the mutation to WorkFlow. WorkFlow synchronously validates graph topology (preventing cycles and duplicate input connections) and shape/type compatibility; if rejected, the frontend automatically rolls back the local state change and surfaces a modal alert (ErrorDialogController). When a valid change triggers downstream graph execution, WorkFlow processes the pipeline asynchronously and streams any runtime execution errors back to the UI via FastAPI's StreamingResponse.
3. Live image generation: Selecting a node output routes a /image request to the backend, which slices the cached Port tensor at the requested Z-plane, applies channel LUTs, and streams back a base64-encoded PNG for immediate comparison in the left or right image viewer (with optional canvas locking to freeze a reference output).

## 2.2 Classes

### 2.2.1 DataPolicy Classes

Data flows through WorkFlow as standard NumPy arrays and Python scalars. DataPolicy classes define the structural, numerical, and conversion rules for each data category, ensuring reliable transfer between nodes.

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
	- id & colour: Human-readable label and hex port color sent to the Flutter UI.
	- default_lut_id: Optional default lookup table applied when rendering (e.g., "Binary", "Segmented").

BasePolicy also exposes three @classmethod utilities:
* validate(cls, val): Verifies container type (np.ndarray vs. scalar), dtype, and min_value/max_value constraints.
* to(cls, value, dtype): Validates the input, checks permitted_conversions/warned_conversions then invokes _convert, and re-validates the converted output.
* _convert(cls, value, dtype): Implemented by subclasses to execute policy-specific casting.

**Built-In Policies**

| Category (`format`) | Policy | Underlying `type` | Constraints & Conversion Notes |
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

### 2.2.2 Shape Class and Dimension Transposition

Shape provides a standardised and validated representation of 4D microscopy dimensions across channels (c), depth (z), height (y), and width (x).

**Structure and Constraints**

* Enforced as 4 dimensions: This is defined by attributes *min_image_dimensions* = 4, *max_image_dimensions* = 4 and tuple *dimensions* = ('c', 'z', 'y', 'x'). Where dimensions are not required (such as 2D images or single-channel stacks), they have size 1 so downstream operations always receive predictable 4D arrays. Attributes defining min and max dimensions exist in case of future need.
* Strict validation: __init__(**kwargs) requires all members of _dimensions_ attribute and rejects missing or unexpected arguments. Property setters require int / np.integer values on every dimension.
• Pythonic class dunders: Implements __iter__, __getitem__, __setitem__ (accepting either string axis names like 'z' or integer indices 0–3), __copy__ / copy(), and @classmethod helpers to_name(index) and to_index(name).

**Dual Roles**

Depending on context, Shape represents either size constraints or how image dimensions map to data array dimensions:
1. Dimension size constraints (ImageMetadata.image_shape_constraints): Used in metadata to define the required shape of an associated image. For example, Shape(c=1, z=-1, y=-1, x=-1) defines a single channel while accepting any Z/Y/X size (-1 indicates no constraint).
2. Dimension array mappings (ImageMetadata.image_map): Maps defined image dimensions (c, z, y, x) to NumPy array dimensions 0–3 (e.g., (C, Z, Y, X) vs. (Z, C, Y, X)), allowing Connections to automatically detect and fix mismatches.

**Dimension Transposition (transpose)**

transpose(value, current_shape, new_shape) reorders a 4D np.ndarray (*value*) from its source dimension mapping (*current_shape*) to a target dimension mapping (*new_shape*) using np.transpose. This allows quick, automatic adjustment of images during data transfer between connected operations.

## 2.2.3 Metadata Definitions (metadata.py)

Metadata classes define the structural and UI expectations for every Port on a Node, separating data definitions and requirements from actual values.

### 2.2.3.1 ImageMetadata

Defines expectations for image inputs and outputs on an ImageOperation:
* allowed_formats: List of the DataPolicy formats permitted in ImageMetadata (["image"])
* dtype: A DataPolicy member whose format is in allowed_formats (any of ImageInt, ImageFloat, ImageBinary, or ImageSegmented).
* image_shape_constraints: A copy of a Shape instance specifying the expected image dimension sizes (where -1 indicates any size is permitted, e.g., Shape(c=1, z=-1, y=-1, x=-1) for single-channel operations).
* image_map: A copy of a Shape instance mapping image dimensions (c, z, y, x) to NumPy array dimensions 0–3, to allow automatic transposition and checking that the pixel array matches image_shape_constraints.
* user_input: Fixed to False for image. Provides consistency alongside ParameterMetadata.

### 2.2.3.2 ParameterMetadata

Defines expectations for non-image inputs and outputs and, where necessary, contains instructions for the Flutter UI to automatically create parameter user inputs without operation-specific UI code:
* allowed_formats = List of the DataPolicy formats permitted in ParameterMetadata (["value", "array", "table"])
* data_policy: A DataPolicy member whose format is in allowed_formats (ValueInt, ValueFloat, ValueString, ArrayInt, ArrayFloat, or Table).
* user_input (bool, default False): When False, the parameter is supplied via a graph connection from an upstream node; when True, the value is configured directly by the user in the node's UI dialog.
* ui_element: Required string identifier when user_input=True specifying the Flutter input widget (e.g., text box, slider, dropdown, checkbox).
* ui_element_options (dict): Configuration dictionary for the UI control (e.g., slider min/max bounds or dropdown options). When user_input=True, a "default" key castable to dtype.dtype is enforced at instantiation.

## 2.2.4 Execution & Plugin Classes

Plugin execution and discovery are separated into two classes:
1. ImageOperation (runtime execution safety)
2. ImageOperationDirectory (discovery, sandboxing, and import validation)

This separation allows trusted, hardcoded I/O operations such as load_image and save_image, which require file-system access and lack either an image input or output (both of which break rules on imported ImageOperations) to coexist with strictly sandboxed user plugins.

For a complete guide and sample code on writing custom plugins, see image_operation.md.

### 2.2.4.1 ImageOperation (image_operation.py)

Each ImageOperation holds a single image analysis algorithm, along with its metadata contracts and code to be execute. Because multiple Node instances in a workflow can reference the same ImageOperation, the class resets inputs and outputs on every run:

* Identification and description:
  - id and name: code-facing and user-facing identifiers
  - version and category: populated on import based on version in module file and file location
  - docs & alerts: User-facing documentation and optional usage warnings shown to user when a node is added.
* Metadata:
	- input_image_metadata, output_image_metadata: Dictionaries mapping input names to ImageMetadata schemas.
	- input_parameter_metadata, output_parameter_metadata: Dictionaries mapping input names to ParameterMetadata schemas.
* Runtime data buffers: input_image, input_parameter, output_image, and output_parameter hold dictionaries keyed identically to their metadata schemas (validated on assignment and cleared between runs via reset_input() / reset_output()).
* Code execution:
  - execute: holds code that is run during node activation - this is written as part of each ImageOperation
  - run_code: Wraps execute() with pre- and post-execution checks:
    1. Verifies execute() has functional code (check_code()).
    2. Validates all present input dictionaries against their metadata schemas.
    3. Clears previous outputs and snapshots input arrays/values (copy.deepcopy).
    4. Executes execute() and catches and chains any runtime exceptions.
    5. Validates generated outputs against output metadata and checks that execute() did not change any input data.

### 2.2.4.2 ImageOperationDirectory (image_operation_directory.py)

Scans backend/image_operations/ on startup using pkgutil and importlib, carris out checks on any plugins found, then registers them in a dictionary of ImageOperations, alongside trusted hard coded operations.
* Category and folder discovery: Scans one level of subdirectories under backend/image_operations/. Each subfolder's __init__.py defines its UI category and optional ignore or test flags (isolating test-only ImageOperations from production ImageOperations).
* Plugin validation (import_file): Before any external .py plugin is imported, it must pass five checks:
	1. AST import sandboxing (check_imports): Parses the module's Abstract Syntax Tree (ast.parse / ast.walk) and rejects any import or from...import not in the permitted_imports list (constants.py). This blocks file I/O, networking, or subprocess execution.
	2. Version compatibility (version_image_map): Checks the module-level version = "MAJOR.MINOR.PATCH" string and sends module to the matching major-version loader.
	3. Input/output contract check (check_inputs_outputs): Checks that every imported plugin defines at least one image input (input_image_metadata) and at least one output (output_image_metadata or output_parameter_metadata). This is to keep ImageOperations focussed on image analysis rather than data analysis.
	4. Execution test (test_function): Generates synthetic image data (sample_data) matching image_shape_constraints and image_map and parameter data using default values, then runs run_code() end to end to check valid output before registration.
* Error handling: Any plugin that fails these checks is rejected and recorded via error_handling.log without preventing valid operations from importing or the server from starting.

## 2.2.5 Graph element classes (interface_classes.py)

Three classes are used to position ImageOperations within the WorkFlow graph: Port (buffers data), Node (wraps ImageOperations), and Connection (directed edge with automatic data conversion rules).

### 2.2.5.1 Port

Ports act as the typed data buffer between a Node and its underlying ImageOperation. Ports are created on Node instantiation, and data passes through the graph from *Connections* to *Ports* to *ImageOperations*, back to *Ports* and *Connections*. They hold metadata defining data constraints and cached input/output data:
* Attributes:
	- port_id & port_name: Unique namespaced identifier ("image.<name>" or "parameter.<name>") and user-facing label.
	- node_id: Identifier of the owning Node.
	- is_input (bool): Distinguishes input ports from output ports.
	- metadata (ImageMetadata or ParameterMetadata): Defines data expectations, added from ImageOperation on Node instantiation.
	- data: Cached data of type defined by metadata.data_policy.
* Automatic data validation: Setting port.data automatically runs metadata.data_policy.validate(value) and (for ImageMetadata) check_image_shape(...), guaranteeing that invalid types, out-of-range values or mismatched dimensions are caught immediately.

### 2.2.5.2 Node

Wraps an instance of an ImageOperation within the workflow graph, manages port initialization, readiness flags and ImageOperation execution. Multiple Nodes may reference the same ImageOperation without conflicts:
* Attributes:
	- node_id: Unique graph identifier (e.g., "node.gaussian_blur.0").
	- image_operation: Reference to the underlying ImageOperation.
	- input_ports & output_ports: Dictionaries of Port objects auto-generated from the operation's metadata dictionaries on instantiation (with default values for user_input parameters).
	- is_ready (bool): True only when all required input ports have valid connections or user-supplied defaults. False until set during Workflow updates.
	- needs_update (bool): Dirty flag marking whether upstream changes require re-execution. Set during Workflow updates.
* ImageOperation execution (activate_node):
	1. Checks is_ready == True (raising ActivationError if not).
	2. Resets transient input/output buffers on image_operation.
	3. Maps cached input_ports data into the operation's input dictionaries (reference_input_data()).
	4. Executes image_operation.run_code().
	5. Copies outputs back into output_ports (cache_output_data()), triggering Port validation and clears the operation's buffers.

### 2.2.5.3 Connection

Connections represent directed edges within the Workflow, linking an output Port on a source node to an input Port on a target node:
* Attributes:
	- connection_id: Unique edge identifier assigned by WorkFlow.
	- source_port & target_port: Validated Port references defining data flow direction.
	- transpose (Shape | None): Map for transposition applied if source and target image_map orders differ. If required, defined by Workflow on connection creation.
	- convert (DataPolicy | None): DataPolicy to be converted to during transfer. If required, defined by Workflow on connection creation.

### 2.2.6 WorkFlow Class (workflow.py)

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
	- Copies data from source_port to target_port, invokes active_node.activate_node(), and resets needs_update = False.

## 3.3 Other functions

### 3.3.1 Data Checking
Where checks on data are carried out repeatedly in the graph, these checks are kept in data_checking.py.

Includes functions for checking data and metadata at various points in the workflow:
    - check_metadata: checks that metadata is a dictionary with values of either ImageMetadata or ParameteMetadata types
    - check_data_dictionaries: calls check_metadata, then also checks that data is a dictionary that have associated metadata with a matching key
    - check_data: calls check_data_dictionarys, then also checks that data dictionary items match constraints of metadata

### 3.3.2 Error Handling

error handling.py holds functions and classes that allow reporting of errors to an external log (with the future potential to pass to a UI dialog).

It contains the LogItem class, which holds data for adding to the log. LogItem logs:
- time
- error: the BaseException class defining the error type
- message: the associtaed error message
- class_name: the class that logged the error
- function_name: the function that logged the error
- import_name: the imported ImageOperation file which caused the error. Defaults to None.

It also contains function:
* log: reports errors and appends the associated LogItem describing the error to a list passed to the log function
* warn: prints a warning to terminal - will be associated with dialogue boxes to warn user in future

Exception chaining will be used to log errors in the WorkFlow layer and ImageOperationDirectory, but not lower layer classes (see class heirarchy).

In the backend, logged errors are saved on the fly to a log file, saved to 'constants.log_file'. Where errors are generated in response to UI requests (such as adding nodes, updating the graph, requesting images etc), these are returned using FastAPI and processed by the errorController notifier, generating a pop-up to inform the user.

error_handling.py also includes custom exceptions:
* ConnectionError - for errors in WorkFlow connectivity (eg, Connection with a loose end)
* ActivationError - for errors in Node activation
* MissingDataError - for errors where data is missing when passed to/from Ports
* GraphError - Exception raised when error updating graph in WorkFlow
* ExportError - Exception raised when error saving an image to file
* ShapeError - Exception raised when incompatible image shapes

### 3.3.3 constants.py

Constants.py provides a single source of truth for key variables that are used across other classes and modules.
 - backend_path: this is the path to the backend folder. This is defined differently in frozen, compiled code compared to interpretd code.
 - project_route_directory: path to workspace folder, parent to backend
 - log_file location: currently, "backend_path/log.txt"

It contains dictionaries of modules:
- permitted modules: these are modules that are explcitly allowed in imported ImageOperation files. If an ImageOperation imports a module not in this list, it will not be allowed.
- other modules: these are modules that are required when building a release, but are not permitted in ImageOperations

It also contains an enum defining all defined data_policies 

# 4 ImageOperation files

The requirements for writing an ImageOperation file are described in more detail in image_operation.md.

A function to test new ImageOperations can be found in image_operation_test.py.

A commented, sample ImageOperation can be found in docs/sample_image_operation.py.

## 4.1 Test Function

A test function is included to test that an ImageOperation passes all checks as part of importing and running, which provides sample image data to test its functioning as expected. For more details, see image_operation.md.

## 4.2 Special cases - input and output

Because ImageOperation files loaded through ImageOperationDirectory must have inputs and outputs and can't import the sys module, ImageOperations for load_image and save_image (which by definition either don't have an input image or output image respectively) are stored in input_output.py and are not loaded via an ImageOperationDirectory.

Describe format of these files:
* some sort of API documentation to describe things that are not hard-coded but are best practice.
* Reference to sample files.
* Reference to testing.

Develop and reference plug-in test harness.

Plugins to make:

* Z-projection
* Select channel(s)
* Get threshold value
* Apply threshold value
* Gaussian blur
* Median blur
* Top hat filter
* Binary operations (erode, dilate, open, close, fill holes)
* Logical operations (and, or, etc)
* Measurements
* Compare intensities
* Edge detection
* Segmentation
* Watershedding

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

Currently, ErrorDialogs are part of a stack in main.dart, controlled by errorController. If errorController.visible is false, an AlertDialog is not shown. If errorController.visible is True, and AlertDialog is shown with an "OK" button that calls errorController.killDialog. errorDialog.popDialog is pulled by various functions when an error occurs or a warning needs to be given.


# 7 Building Releases

build_release.ps1 creates a single build directory containing a backend_server.exe file containing the API, communicating with a flutter .exe file containing the UI.

This uses PyInstaller to compile an .exe of the API, using a one directory build that collects all permitted and required modules (defined in constants.py). backend_server.exe creates a uvicorn server allowing the UI to communicate with the API.

flutter build is used to create a UI .exe, which starts by starting  backend_server.exe, checking its communicating correctly and using the received data to build the UI.

The build as a whole contains separate folders for LUTs and ImageOperations, allowing users to drag-and-drop new files, and for default images.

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

This is unit tested for __version__ existing in __init__.py in the core directory, and that the version number complies with semantic major.minor.patch versioning.

For now, version checks within the code are limited to the ImageOperationDirectory class, which checks the version number in imported modules to use import code that corresponds to the ImageOperation class structure at that defined version.

## 10 Other Notes
* Changes to image shape should always be explicit, never incidental. For example, z-projection will reduce z dimension to 1 because that’s what z projection does, but thresholding a 5 slice z-stack will output 5 thresholds, not just 1.
* Function code does not deal with type changes, checking of types, displaying images, UI input. The role of each function is purely to take its defined input, process it according to the supplied parameters, and produce an output in defined shape. As part of this role, it should include error handling to minimise/deal with possible errors (with the assumption that the input is of the required format). 
* To allow for simple additions of new functions without affecting the base code, each function will be in a separate module. Along with the code itself, this module should include other data required to integrate into the software (definitions of parameters required, input and output data types, input and output image shape) and documentation (what the function does, how it affects the image shape, how changes to parameters affect output, any other points of interest). 
* Type checking etc will be carried out by the pipeline functions, along with checking that the input and output image shapes are as expected.
* Functions can have multiple outputs, but defined inputs. For example, a z-stack could have one output getting z-projected, another getting processes slice by slice etc, but two images could not enter the same z-projection function. Some functions may require multiple inputs, eg applying a threshold will require thresholds and an image to apply thresholds to.
* Some thought is going to have to be given to how to deal with segmented images. Are segments treated as an image of size y * x with integer values defining segment locations? Is each segment treated like its own sub-image (like channels or z-slices)? Is a segmented image treated as the original image with an added layer defining the segments? Leaning towards the first option, but the other options may have advantages in specific situations.
* Some type changes should be dealt with automatically (ie, int to float). Some type changes should be highlighted to user as a flaw in the workflow (ie, trying to carry out a binary process on a non-binarised image) with pointers on how to fix the issue).
* It should be possible to add new functions without programming new UI elements. The data included with a function must be sufficient to automatically generate a UI element for the user to enter the required parameters.
* If its educational, it needs documentation. Consider whether this should be included as a string within any new function or as a separate file.
* The UI should be unintimidating. Consider what is necessary to see (input image, output image for comparison, channel and slice controls, current workflow diagram) and what can be hidden except when needed (LUTs, adding functions, changing function parameters, defining channel image parameters (channel names etc)).
* One of the challenges of image analysis I would like to simplify here is making sure an input image to a function is in the right format. Transposition of shape (eg, 3*1024*1024 image to 1024*1024*3 image) and data type (int to float) will be handled automatically. The user will be responsible for making sure a function that requires a 1*1024*1024 image doesn’t get sent a 3*5*1024*1024 image. For this to be intuitive, each function must have a clearly defined and invariable effect on image shape (eg, z-projection will reduce Z to 1. Isolating a channel will reduce channels to 1 or conversely, z-projection won’t affect channels so channels in = channels out). This allows the user to clearly see what effect each function has on the shape of the image, and also allows the software to give pointers (ie, if the user is trying to squeeze a 3 * 1024 * 1024 image into a function that requires a 1 * 1024 * 1024 image, or an integer image into a function that requires a binarized input, highlight potential functions that can be used to fit the image to the required shape).
* Implement a “pause updates” button – if the node graph gets big, make it possible to update multiple nodes then update all the images, rather than doing it repeatedly.



