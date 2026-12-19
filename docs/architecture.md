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

# 1 Overview, Scope & Architectural Rationale
## 1.1 Problem Statement

Over the last 10 years, a lot of my research has been based on image analysis. In microscopy, generating quantifiable results relies on reproducible, multi-step image analysis pipelines. However, while both image processing tools (such as FIJI) and programming tools (such as Python) are extremely powerful powerful, there are three key barriers to entry for researchers:

1. Limited visual feedback: In multi-step pipelines, it is difficult to compare how intermediate states or final outputs change when varying pipeline methods or parameters. When changing a single parameter requires repeating all unrelated pipeline steps, this can prove intimidating to beginners.

2. Tool discovery: Identifying the right classical image processing operation—or understanding how parameters alter its output—often requires significant trial and error.

3. Data type & dimension mismatches: When it comes to programming tools, connecting functions from different libraries libraries frequently breaks due to incompatible array shapes (e.g., (Z, C, Y, X) vs. (C, Z, Y, X)), bit depths, or unbinarized inputs.

EasyImageAnalysis addresses these challenges with a node-based desktop application that combines a visual workflow editor with dual synchronized image viewers. Users construct pipelines via drag-and-drop nodes and receive immediate visual feedback as operations and parameters change.

## 1.2 Design Goals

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

# 2. System Architecture & Data Flow

![System Class Structure](/docs/class_structure.svg)

## 2.1 Overall Backend Architecture

The image analysis pipeline is modeled as a directed acyclic graph (DAG) managed by the WorkFlow class, where Node instances are linked by Connection edges:
* ImageOperation (execution): Self-contained Python modules imported at startup into an ImageOperationDirectory. Each operation wraps a specific image analysis function (using NumPy, SciPy, scikit-image, or custom logic) alongside metadata declarations defining expected input/output data, tensor shapes, and UI parameters.
* Node & Port (state and caching): Each Node wraps an ImageOperation and instantiates input and output Port objects. Every Port holds two attributes:
	- metadata (ImageMetadata or ParameterMetadata): Immutable constraints on data policy, dimensions, axis mapping and UI input.
	- data: Cached data (of a type described by a policy defined in the metadata)either transferred by an upstream Connection or generated as UI input. Caching at the port level, rather than in connections or shared operations, reduces data duplication and allows instant inspection of any intermediate step.
* Connection (validation and adaptation): Links an output Port of a source node to an input Port of a target node. Before data is transferred, Connections validate compatibility against target port metadata and applies automatic axis transposition or permitted type casting.

## 2.2 Frontend–Backend Interaction Lifecycle

The Flutter UI communicates with the Python backend over a local REST API (FastAPI), keeping graph state and heavy array computation on the backend while keeping UI interactions responsive:
1. Dynamic UI generation: On startup, the frontend fetches available ImageOperation and DataPolicy definitions from the API, automatically building the node palette and generating typed parameter input dialogs (text fields, sliders, dropdowns, checkboxes) without hardcoded UI per operation.
2. Optimistic graph editing, rollback and streaming: When a user adds, edits, connects, or deletes nodes, the frontend updates its canvas state immediately for responsive interaction and dispatches the mutation to WorkFlow. WorkFlow synchronously validates graph topology (preventing cycles and duplicate input connections) and shape/type compatibility; if rejected, the frontend automatically rolls back the local state change and surfaces a modal alert (ErrorDialogController). When a valid change triggers downstream graph execution, WorkFlow processes the pipeline asynchronously and streams any runtime execution errors back to the UI via FastAPI's StreamingResponse.
3. Live image generation: Selecting a node output routes a /image request to the backend, which slices the cached Port tensor at the requested Z-plane, applies channel LUTs, and streams back a base64-encoded PNG for immediate comparison in the left or right image viewer (with optional canvas locking to freeze a reference output).

## 2.2 Classes

### 2.2.1 DataPolicy Classes

Data flows through WorkFlow as standard NumPy arrays and Python scalars. DataPolicy classes define the structural, numerical, and conversion rules for each data category, ensuring reliable transfer between nodes.

**Enum & Dynamic Class Resolution (DataPolicy)**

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

### 2.2.2 Shape class and dimension transposition

Shape provides a standardised and validated representation of 4D microscopy dimensions across channels (c), depth (z), height (y), and width (x).

**Structure and constraints**

* Enforced as 4 dimensions: This is defined by attributes *min_image_dimensions* = 4, *max_image_dimensions* = 4 and tuple *dimensions* = ('c', 'z', 'y', 'x'). Where dimensions are not required (such as 2D images or single-channel stacks), they have size 1 so downstream operations always receive predictable 4D arrays. Attributes defining min and max dimensions exist in case of future need.
* Strict validation: __init__(**kwargs) requires all members of _dimensions_ attribute and rejects missing or unexpected arguments. Property setters require int / np.integer values on every dimension.
• Pythonic class dunders: Implements __iter__, __getitem__, __setitem__ (accepting either string axis names like 'z' or integer indices 0–3), __copy__ / copy(), and @classmethod helpers to_name(index) and to_index(name).

**Dual usage**

Depending on context, Shape represents either size constraints or how image dimensions map to data array dimensions:
1. Dimension size constraints (ImageMetadata.image_shape_constraints): Used in metadata to define the required shape of an associated image. For example, Shape(c=1, z=-1, y=-1, x=-1) defines a single channel while accepting any Z/Y/X size (-1 indicates no constraint).
2. Dimension array mappings (ImageMetadata.image_map): Maps defined image dimensions (c, z, y, x) to NumPy array dimensions 0–3 (e.g., (C, Z, Y, X) vs. (Z, C, Y, X)), allowing Connections to automatically detect and fix mismatches.

**Dimension transposition (transpose)**

transpose(value, current_shape, new_shape) reorders a 4D np.ndarray (*value*) from its source dimension mapping (*current_shape*) to a target dimension mapping (*new_shape*) using np.transpose. This allows quick, automatic adjustment of images during data transfer between connected operations.

## 2.2.3 Metadata definitions (metadata.py)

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
• ui_element_options (dict): Configuration dictionary for the UI control (e.g., slider min/max bounds or dropdown options). When user_input=True, a "default" key castable to dtype.dtype is enforced at instantiation.

### 2.2.3.1 ImageMetadata

Defines expectations for image inputs and outputs to/from an ImageOperation:
* allowed_formats: A list defining the DataPolicy formats that are permitted for this class.
* data_policy: A DataPolicy member (with format as member of allowed_formats).
* image_shape_constraints: A defensive copy of a Shape instance specifying required dimension sizes (where -1 indicates any size is permitted, e.g., Shape(c=1, z=-1, y=-1, x=-1) for single-channel operations).
• image_map: A defensive copy of a Shape instance mapping logical axes (c, z, y, x) to physical NumPy array indices 0–3, enabling automatic axis transposition between connected nodes.
• user_input: Fixed to False to provide a consistent interface alongside ParameterMetadata.

ParameterMetadata

Defines expectations for scalar, array, or tabular parameters—and optionally instructs the Flutter UI how to render an input control without operation-specific frontend code:
• dtype: A non-image DataPolicy member (ValueInt, ValueFloat, ValueString, ArrayInt, ArrayFloat, or Table).
• user_input (bool, default False): When False, the parameter is supplied via a graph connection from an upstream node; when True, the value is configured directly by the user in the node's UI dialog.
• ui_element: Required string identifier when user_input=True specifying the Flutter input widget (e.g., text box, slider, dropdown, checkbox).
• ui_element_options (dict): Configuration dictionary for the UI control (e.g., slider min/max bounds or dropdown options). When user_input=True, a "default" key with a value castable to dtype.type is enforced at instantiation.

### 3.2.3 ImageOperation Class
The ImageOperation class is responsible for carrying out functions that carry out analysis on images. A key aim of this project is expandability and to allow the inclusion of new image analysis functions with no need to edit the base code. To achieve this, each image analysis function will be a separate file written as an instance of the ImageOperation class, containing all the information required to run the function and will be imported using imagelib. 

ImageOperations will sit within Nodes, where they will be provided with data through the UI or WorkFlow based on defined DataPolicy's.

The ImageOperation class will contain the following variables:

* name: name of ImageOperation (user facing)
* id: id of ImageOperation for use in code (imported based on module name)
* category: logical category (“Threshold”, “Filter” etc) - defined by folder location of file
* input and output dictionaries (note: each of these variables will be instantiated as a dictionary, either of a Package class or empty if None is passed):
    - input_image: input images as dictionary of ImageMetadata class
    - input_parameter: other inputs as dictionary of ParameterMetadata class         
    - output_image: Output images as dictionary of ImageMetadata class
    - output_parameter: other outputs as dictionary of ParameterMetadata class 
* docs – documentation to explain function, effects, parameters etc
* alerts – any warnings to user (e.g, “Background subtraction with a large radius is a very slow process”)
* version – version of software code ImageOperation was written for. This is to future proof code, so changes to base code that affect ImageOperations don’t mean all existing ImageOperations need to be rewritten. 
* execute – function with compiled code to execute - gathered from input .py files by ImageOperationDirectory

And the following functions:
* execute - function with code to be executed on inputs to provide outputs - this changes for each ImageOperation
* run_code - this should not be changed between ImageOperations - it provides the code to carry out pre-execution checks, execute the code, carry out post-execution checks and provide feedback where code has not been sucessfully completed.

Various checks are carried out on ImageOperations during their execution and during their import. These are described in more detail in image_operation.md, along with necessary information for writing ImageOperations, description of the testing functions and sample code.

### 3.4.2 ImageMetadata
Simple class holding metadata for image inputs and outputs from ImageOperation. Contains:
* dtype - set at instantiation based on ImageOperation code file. DataPolicy based on DataPolicy enum in constants.py.
    - Type checks for member of DataPolicy
* image_shape_constraints - set at instatiation based on shape constraints defined in code file. **NOTE: this is not the shape of the array (which is defined by the array) - it is the <u>constraints</u> on the shape of the image.**. Must be of Shape class. For example, where an image must be single channel, this would be Shape(c=1, z=-1, y=-1, x=-1), where c=1 defines a constraint on the size of that image dimension and z=-1, y=-1 and x=-1 describe no constraints.
    - Type checks for Shape class
* image_map - The required mapping of any image dimensions to pixel array dimensions a member of Shape class. Defines how an ImageOperation wants a pixel array delivered (eg, CZYX v ZCYX) and how it outputs it.
    - Type checks for Shape class

### 3.4.3 ParameterMetadata
Simple class holding metadata for non-image inputs and outputs from ImageOperation. Includes the option to specify UI elements to fetch parameter values from the user. The aim is, where user input is required, to have the necessary information for the frontend to automatically create a dialogue box for the user to enter values, without each ImageOperation requiring its own hardcoded UI elements.

Contains:
* dtype - set at instantiation based on ImageOperation code file.
    - Type checks for member of DataPolicy.
* user_input - boolean flag to say if value is expected via WorkFlow (False) or via (UI).
* ui_element – the desired UI element for input, where relevant (text box, drop down box, check box, slider etc) - setter checks this is present if user_input is True
* ui_element_options – Dictionary of other options related to that UI element, where relevant (slider min/max, drop down box options etc). An item with key "default" and value compatible with expected parameter data type *required* where user_input flag is True.

### 3.4.4 ImageOperationDirectory Class
This class holds for a list of all ImageOperation classes, along with the code required to import them.

ImageOperations are imported from a directory defined in the ImageOperationDirectory class, currently .\backend\image_operations. 
Modules in child folders of image_operations are imported, but not at greater depth. Child folders define the category of contained ImageOperations. The category name should be saved in __init__.py as category = "string". For a child folder to be ignored for imports, __init__,py should have 'ignore = True'.

ImageOperationsDirectory can be passed two arguements. Log provides a list of LogItem class from error_handling.py and makes up a log of error messages. If this is not passed, a new list will be created. Test (default = false) is a flag for testing ImageOperationsDirectory. If test == true, only files within image_operations/testing folder will be imported. If testing == false, files within image_operations/testing folder will not be imported.

The proper format for ImageOperation files is described in the ImageOperations Files section.

Files are first checked for any imports that are not permitted by the allowed_imports variable, currently stored in the ImageOperationDirectory class.

Files are then checked for their version, in the format "version = x.y.z". This defines the API version for which they are designed and is used to ensure the correct import function is used to keep backward compatibility.

Where a version is found, ImageOperations are imported into the ImageOperation class.

They are then tested using the core.type.sample_data function, which provides sample input data in the required format defined by the ImageOperation.
Note that, for now, inputs are provided as variables or arrays of 0s, to avoid situations where a random value may be outside a required range. However, a potential future point of failure is if 0 is not a valid value for a particular input. In future, this could be avoided by implemented min and max values to the sample_data function.

If testing is sucessful, files are added to a dictionary of ImageOperations with a key of the filename without py (**TODO: address potential failure with identical filenames**). The category and version number will be added to each ImageOperations based on file and folder parameters. 

### 3.2.5 ImageMetadata
Simple class holding metadata for image inputs and outputs in Ports. Contains:
* dtype - set at instantiation based on ImageOperation code file.
    - Type checks for member of DataType
* image_shape_constraints - set at instatiation based on shape constraints defined in code file.
    - Type checks for Shape class
* image_map - set at instantiation based on relationship between image dimensions and array dimensions required/delivered by ImageOperation. 

### 3.2.6 ParameterMetadata
Simple class holding data for non-image metadata for Ports. Includes the option to specify UI elements to fetch parameter values from the user. The aim is, where user input is required, to have the necessary information for the frontend to automatically create a dialogue box for the user to enter values, without each ImageOperation requiring its own hardcoded UI elements.

Contains:
* dtype - set at instantiation based on ImageOperation code file.
    - Type checks for member of DataType.
* shape - if dtype defines an array_type, contains a np.array defining shape of value.
    - will accept a tuple, list or np.ndarray. Tuples and lists will be converted to np.ndarray.
* user_input - boolean flag to say if value is expected via WorkFlow (False) or via (UI).
* ui_element – the desired UI element for input, where relevant (text box, drop down box, check box, slider etc) - setter checks this is present if user_input is True
* ui_element_options – Dictionary of other options related to that UI element, where relevant (slider min/max, drop down box options etc).

### 3.2.7 Port Class

The port class acts as a buffer between a Node and an ImageOperation. Its role is to hold metadata requirements of the ImageOperation and cache input or output data. There are two child Port classes:
- InputPort holds input data.
- OutputPort holds output data.

Two lists of ports are created with each node, and ports do not exist independently of nodes. Each port has the instance variables:
* node_id – unique identifier for connected node
* port_id - id for port within the node (the name of the connected ImageOperation input/output)
* port_name - label for port in frontend UI - based on key in metadata dictionary describing port.
* is_input - flag for whether this is an input or output port
* metadata - ImageMetadata or ParameterMetadata class, holding metadata defined by ImageOperation and created at instantiation. Must be present, cannot be None.
* data - cached data. None at instantiation.

### 3.2.8 Node Class
The Node class is a hanger for an ImageOperation and its associated inputs/outputs. It is responsible for positioning an ImageOperation in the WorkFlow. There can be multiple nodes containing the same ImageOperation. On instantiation, the Node creates Ports to provide inputs and outputs to the associated ImageOperation. Data travels through these Ports to the ImageOperation; the Node class itself does not handle any data. It contains the following instance variables:

* node_id - unique identifier for this Node, created by WorkFlow on Node instantiation.
* image_operation – reference to the image analysis function to be run, as an ImageOperation class
* Various flags:
    - is_ready – whether the correct inputs have been connected allowing the ImageOperation to be run.
    - needs_update – whether this node needs to be (re)run, either because it hasn’t been run yet or because an upstream node has been changed.
* input_ports – a dictionary of members of the port class defining the required inputs to the node.
* output_ports – a dictionary of members of the port class defining the presented output(s) from the node.

On Node instantiation, the following occurs:
<ol>
<li>Create Node and node ID</li>
<li>Add ImageOperation to Node</li>
<li>Add Ports to Node based on input and output requirements of ImageOperation</li>
    <ul><li>Each port is added to either the input_ports dictionary or output_ports dictionary</li>
    <li>If the Port is for an ImageOperation input_image with name "name", its key will be "image.name"</li>
    <li>If the Port is for an ImageOperation input_parameter with name "name", its key will be "parameter.name"</li>
    <li>For each Port, its Port.port_id will be the same as its dictionary key</li>
    <li>At this point, Port's will be created with neither input/output port data nor an empty Image/Parameter/ImageParcel/ParameterParcel class structure for entering data later (as these classes can't be created empty)</ul>
</ol>
When a Node is activated, there are three steps:
<ol>
<li> Reset ImageOperation inputs and outputs</li>
  <ul><li>This is important because Nodes contain references to ImageOperations, and an ImageOperation can be shared between multiple Nodes</li></ul>
<li> Give ImageOperation inputs references to outputs from relevant Ports</li>
  <ul><li>References rather than cache to avoid data duplication where not necessary</li></ul>
<li> Run ImageOperation </li>
<li> Cache ImageOperation output to inputs of relevant output Ports</li>
  <ul><li>Cache rather than references because ImageOperations are shared and its outputs are about to be reset</li></ul>
<li> Reset ImageOperation inputs and outputs</li>

Things to test before activation:
* is the node is_ready flag true?
* is the port_id in the correct format ("type.name")
* does the input key referenced by port_name exist in ImageOperation inputs?
* does the input port contain data (pixel_array and mapping for images, value for parameters)?

Things to test after activation:
* does the output key referenced by port_name exist in ImageOperation outputs?
* does ImageOperation output contain data (pixel_array and mapping for images, value for parameters)?

### 3.2.9 Connection Class

Connections form the links between nodes and ports through which data travels through the WorkFlow. They have a defined direction, with an input and an output, and are created by the user. Before the instantiation of a connection, the WorkFlow class will check that input and output expect compatible type and shape (explained in more detail in WorkFlow class). Connections contain the following instance variables:

* source_port - a reference to the preceeding Port
* target_port - a reference to the next Port
* connection_id - unique identifier of the connection
* tranpose - default None, required for transposing an image from source_port to target_port
* convert - default None, required for converting a DataType from source_port to target_port

### 3.2.10 WorkFlow Class

The WorkFlow class initiates, defines and checks the graph through which image data flows.

It contains lists of all existing nodes and connections, along with functions to safely add, edit and remove new nodes and connections.

![System Class Structure](/docs/data_flow_diagram.svg)

On creation of new nodes, it interacts with the frontend to get node parameters.

On creation of new connections, it checks the validity of those connections and, if necessary, gives feedback to the user.
__Note__: Not all checks are done at this stage - shape checks for unambiguous mismatches are carried out here, for example, if connecting a port with image metadata defining c=4 to a port requiring an image with c=1, this will be rejected. However, if either input or output shape is undefined (-1) then further shape checks are carried out when the graph is updated (by update_graph function) when the shape of data flowing through the graph is fully defined.

It defines starting nodes in the graph, based on a list of source nodes in io_image_operations.py, allowing it to generate paths through the WorkFlow.

It contains instance variables:

* nodes – dictionary of all extant nodes by unique ID
* connections – dictionary of all connections by unique ID
* max_id - current max integer ID for node/connections dictionary keys - considered uuid for this but in a centrally controlled graph like this, with only two data classes to be kept track of, integers are easily managed and result in a more human-readable dictionary for testing and error reporting purporses. 

It also contains the following functions:
* add_node - adds a node to node dictionary "nodes"
* delete_node - deletes a node from node dictionary along with associated connections
* add_connection - adds a connection to connection dictionary "connections", uses other functions to carry out checks before creation:
  - type_check - checks type of source metadata is compatible with target metadata
  - shape_check - checks image shape of source metadata is compatible with target metadata
  - structure_check - checks connection is appropriate for graph structure
* delete_connection - removes a connection from connections dictionary
* remove - removes a list of connections and/or nodes from dictionaries as single unit
* get_next_nodes - returns a list of node ids of node(s) immediately after an input Node, Port or Connection
* get_previous_nodes - returns a list of node ids of node(s) immediately before an input Node, Port or Connection
* get_downstream_nodes - returns a list of node ids of nodes downstream of a given Node, Port or Connection
* get_graph_map - gets an ordered list of nodes to check, starting from source nodes and moving through the graph
* update_graph - updates the graph on any changes to nodes or connections. Does the following:
    1. Generates and ordered node list using get_graph_map
    2. Iterates through the list of nodes
    3. Checks if that node has all connections made
    4. If so, checks if all previous nodes have is_ready flag True
    5. If so, set this Nodes is_ready flag to True
    6. Checks this Nodes needs_update flag
    7. If true, prepares to copy data from previous Nodes.
    8. Carries out pre-checks on Shape and Types
    9. If shapes and types can be adjusted, carries out conversions and transpositions.
    10. If shapes not compatible, stops running this Node, sets is_ready to false and warns user
    11. Activates node

On creation of a new connection, it will check for structure, shape or type violations. Where these can be fixed through image type or shape changes, it will do so, otherwise it will prompt the user to adjust the WorkFlow. 

<img src="./workflow_error_checking.svg" width="100%" height = "100%" alt="Node Graph Set-Up checks" />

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



