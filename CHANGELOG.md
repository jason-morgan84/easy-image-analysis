# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [unreleased]

### Added
- For data types in graph_canvas, added format descriptors:
    * imageTypes : ["ImageInt","ImageFloat","ImageBinary","ImageSegmented"];
    * dataTypes : ["ValueInt","ValueFloat","String","ArrayInt", "ArrayFloat"];
    * segmentedTypes : ["ImageSegmented"];
- For nodeDescription, added tags based on number of ports of either Imagetypes, dataTypes and segmentedTypes tagging either their presence (imageOutput, dataOutput, segmentedOutput) or presence of multiple output ports of that type (multipleImageOutput, multipleDataOutput, multipleSgementedOutput)
- Added context menu items to canvas based on tags, adjusting existing "Show Image" items, adding "Toggle Overlay" items and "Show Data" items. Visibility for each node is based on tags.
- Adjusted ImageStateController class (notifiers.dart) to hold date for overlays (boolean overlay flag, overlayNodeID and overlayPortID)

### Changed
- refactored type policies in API in preparation for adding new type policies:
    * Rather than flags for is_array, is_image etc added a format attribute with a string value of "array", "image", "table", "value.
    * replaced 'numpy' attribute with 'type' attribute - preparation for non-numpy data types (panda tables).
    * replaced data_type with policy_reference.
- renamed dtype in ParameterMetadata and ImageMetadata as data_policy to remove ambiguity.
- changed error streaming from main.py on graph_update (main.update_graph()) to response streaming, sending back a dictionary on success or failure holding "status" (failed or compeleted), downstream_nodes (list of node_ids of any nodes who's values have changed) and, if required, errors (list of error messages associated with update). This allows timely updating of image canvases in UI if any of the associated node data is changed during a graph update.

## [2.2.0] - 2026-12-19

### Added
- 1.0x zoom and zoom to fit buttons on ImageCanvas
- Zoom in by double clicking and zoom out by right clicking on ImageCanvas
- Pan by clicking a location on the ImageCanvas
- Pan and zoom by double clicking or right clicking a location away from the centre of the canvas
- Added return of specific error messages from API to UI on errors
- UI warnings when a connection requires a warned_conversion between data types.
- Used FastAPI StreamingResponse to asynchronously pass error messages from API to UI when Workflow.update_graph run as BackgroundTask.

### Changed
- refactored logic around dealing with empty image canvases on application startup and following some errors. Previously, if a node was not sent to API when calling get_image, a blank image was returned. Now, a blank image is generated in the UI in situations where the API could not return an image (missing node or port id). Also, a mockImage flag has been added which is set to true on startup and following API/connection errors. When mockImage is true, zoom and pan functions are disabled. mockImage is set to false when an image is sucesfully returned from the API.
- UI now sends canvas size to API when requesting an image, to avoid disconnect between UI and API assumed image size.
- Check for warning on conversion in main.py (to communicate with UI) rather than workflow.py.
- Changed workflow delete_node to also delete attached connections. Previously assumed that node_program_editor deleted nodes and attached edges at the same time using 'remove', but it turns out it only needs to specifically delete the node, and all attached edges are also deleted automatically by a deeper, less accessible function.
- Changed workflow add_node to receive the string ID of an ImageOperation, not an item of ImageOperation class
- updated errorDialogController to check for muted error messages before displaying, and with optional boolean "requires details" flag (default false)
- updated errorDialogController to take error details as a list rather than a string

### ImageOperations
- Subtract background
- Median filter
- Sobel filter

## [2.1.0] - 2026-12-13

### Milestone
- Buildable as first release

### Added
- build_release.ps1 to automate building releases
- Binary ImageOperations - Open, Close, Dilate, Erode, Fill Holes
- Other ImageOpeations - Autothreshold Image, Subtract Background
- Implemented user warnings in UI on using a node associated with an ImageOperation with an alert

### Changed
- condensed code for testing ImageOperations into ImageOperationDirectory
- moved permitted_imports from ImageOperationDirectory class to constants.py, along with other variables defining builds
- updated working directory definition in constants.py to take into account whether code is compiled or running in vscode
- moved LUTS and images to backend directory

## [2.0.0] - 2026-12-08

### Milestone

- Integration of API with functional (but basic) flutter UI using FastAPI.
- Moving forward, commits should specify scope (ui), (api) or (ui,api)

### Added

- Flutter UI which includes:
    * Two canvases to display chosen images.
        - Slider to move between Z-slices.
        - Lock button to hold image when changes are made to node.
    * WorkFlow with canvas and node pallete, using node_program_editor.
        - Customised NodeEditorController class communicates with API on changes to graph.
- main.py which holds FastAPI functions for sending data to and receiving instructions from UI.
- Expanded frontend_operations module to hold functions preparing API data for frontend.
- Defined requirements for API parameter metadata to get parameters from UI.
    * __note__ The new requirement for default values for parameters expected from UI has broken backwards compatibilty for ImageOperations, which need updating to version 2.0.

### Changed
- Testing of ImageOperations that require user input (in either ImageOperationDirectory import or image_operations_tests) now requires a defined default value rather than a separate test value.

## [1.0.0] - 2026-11-03

### Milestone

- Images can be loaded into a WorkFlow, processed through a series of Nodes and Connections using imported ImageOperations with an expected output image

### Added
- Port class to deliver data to/from ImageOperations from WorkFlow
- Node class to hold ImageOperations and Ports
- Connection class to connect between Nodes via Ports
- WorkFlow class to:
    * hold graph Nodes and Connections
    * add and remove Nodes and Connections
    * access graph topology
    * update graph following changes
- Input/Output ImageOperations for loading and saving images
- ImageOperation test function to allow testing of new ImageOperations
    
### Changed
- Changed where ImageOperation expectations are tested. Move testing for inputs/outputs to importing from external files instead of ImageOperation class, to allow loading and saving ImageOperations to be created that don't have inputs or outputs. This breaks backwards compatibility with previous versions for ImageOperation inputs.
- Refactored `ImageParcel` to `ImageMetadata` and `ParamaterParcel` to `ParameterMetadata`, to dilineate between data and metadata.
- Removed `shape` from `ParameterMetadata` - this was likely to be hard to define prior to creation in an ImageOperation.
- Refactored `ImageOperation` to default input and output dictionaries None, to avoid ambiguity about when they were present.

## [0.2.0] - 2026-09-25

### Added
- 'ImageOperation' class created to hold an imported image analysis function.
- 'ImageOperationDirectory' class created to import, test and store ImageOperations.
- ImageOperation discovery and import using `importlib`.
- Security testing of imported code for permitted modules using `ast`.
- Functional testing of code prior to import.

### Changed
- Refactored `ImageParcel` to allow default `None` values for `shape` and `mapping`.
- Refactored `ImageOperation` to default input and output dictionaries as {} not None, rearranged code for readability and reduced bloat.

---

## [0.1.0] - 2026-09-06

### Added
- Core backend data structures (`ImageInt`, `ImageFloat`, `ImageBinary`, `ValueInt`, `ValueFloat`).
- `Shape` and `Image` classes supporting 4D arrays (C, Z, Y, X) and transposition.
- Initial `pytest` unit testing for all above classes.