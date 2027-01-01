# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [unreleased]

### Added
- Canvas images can now be saved as .png images via the File menu.
    * ImageStateController now holds image data as uint8list.
    * image_canvas.getImage now saves image data to relevant ImageStateController.
    * ImageStateController now has saveImage function to save an image to the given path.
- Addde Quit option to File menu.

### Changed
- Allowed a segmented image to be automatically converted back to binary image, with a warning.
- Add Overlay context menu item now shown for binary as well as segmented images.
- Graph now updated after pipeline Loaded.

### ImageOperations
- Select All: Selects whole image as binary region
- Logical Not: Performs logical NOT on binary image
- Logical And: Performs logical AND on two binary images
- Logical Or: Performs logical OR on two binary images
- Logical XOR: Performs logical XOR on two binary images

## [2.3.6] 2026-12-31

### Added
- Loading, saving and clearing Pipelines
    * Menu bar with `File` menu with commands to Load, Save and Clear pipeline.
    * Notifier fileMenuController to communicate commands from menu to graph_canvas.dart
    * logic in graph_canvas.dart to load/save/clear pipelines and communicate this to API.
    * code to clear and load API workflow state on load/clear
    * API returns success state of clear/load. UI doesn't clear or load canvas on failure.
- Added load/save dialogs to nodes with file path parameters.
- Capitalised first letter of parameters in UI nodes
- All node categories in pallette now start collapsed, except `Input/Output`. Initially maximised categories defined in graph_canvas.maximisedCategories.
- Added show_in_node key to ImageOperation ui_element_options for data where user_input == True, allowing parameter to be edited directly in node.
- Can now load CZI images.
- Can now load images as 16-bit integer images (converted to 8bit on load).
- Added debouncing to z-slice slider in ImageCanvas to reduce requirements for generating images on rapid slider movements.

## [2.3.5] 2026-12-29

### Added
- Viewing output data in Nodes using a custom node context menu item and the Flutter desktop multi-window API.
- Added DataData class to hold data for output in UI, and getDataData function to fetch data from API.
- Added ValueBool DataPolicy to hold boolean parameter data.
- Added update_graph_locker function in main.py to use asynchio thread-locking to errors associated with concurrent graph updates.

### Changed
- Migrated window controls from a single-viewport app to multiple OS-level windows via Flutter desktop multi-window APIs. This allows dialogues to be moved outside the main application window, and in future may allow the use of dockable Image Canvas. *Note: This is an experimental API, expect errors if updating this package.*
- Major refactor of how data is transferred through graph.
    * Value DataPolicies (ValueInt, ValueFloat, ValueString, ValueBool) now describe standard python types rather than numpy types ('int' rather than 'np.int64').
    * Value DataPolicies should now only be used for getting input parameters from the UI (although this is not strictly enforced).
    * The 'Table' DataPolicy and 'table' format have been renamed 'DataFrame' and 'dataframe' respectively.
    * For transferring data through the graph, pandas DataFrames and the DataFrame policy should now be used (again, this is not strictly enforced).
    * This means all data can be transferred alongside unambiguous identifiers (row and column headings).
    * This also means transfer of node output data to the UI is consistent.
    * Note that the DataFrame DataPolicy checks the container (dcontainer = pandas.DataFrame), but not the contents. To avoid unexpected exceptions, ImageOperations receiving data should not explicitly check that the data received is the data expected. 
    * Array DataPolicies (ArrayInt, ArrayFloat) have been removed as redundant.
- ImageOperation testing harness now includes any DataFrame output paramters in report.
- Added ability to generate test data for ImageOperations with DataFrame inputs and centralised test data generation in generate_test_data.py.
    * Note that it is not possible to generate randomised sample DataFrames for ImageOperations that require a DataFrame input. For these ImageOperations to pass import testing, they should have test DataFrames specified (see image_operations.md for more information).
- For clarity, split graph_elements.py into node.py, port.py, connection.py

### ImageOperations
- Measure Morphology - Measures morphological characteristics of all regions in image. Checkboxes for user to select measurements of interest, from:
    * area
    * perimeter
    * circularity
    * convex hull area
    * solidity
### Bug Fixes
- Fixed bug in ImageOperationDirectory.test_function where sample images were always 0s

## [2.3.0] 2026-12-23

### Added
**API and UI**
- Added new DataPolicy for segmented data (ImageSegmented)
    * Added ability to generate sample biological segmented data to ImageOperation test harness (image_operation_tests.py)
- For data types in graph_canvas, added format descriptors:
    * imageTypes : ["ImageInt","ImageFloat","ImageBinary","ImageSegmented"];
    * dataTypes : ["ValueInt","ValueFloat","String","ArrayInt", "ArrayFloat"];
    * segmentedTypes : ["ImageSegmented"];

**UI**
- For nodeDescription, added tags based on number of ports of either Imagetypes, dataTypes and segmentedTypes tagging either their presence;
    * imageOutput - node has an output thats an image:
    * dataOutput - node has an output thats data
    * segmentedOutput - node has an output thats a segmented image
    Or the presence of multiple output ports of that type:
    * multipleImageOutput - node has more than one image output
    * multipleDataOutput - node has more than one data output
    * multipleSgementedOutput - node has more than one segmented image output
- UI-only parameters to choose default output port to be shown are now based on tags.
- Canvas context menu items are now based on tags:
    * Show Image shown for any node with an image output
    * Toggle Overlay shown for any node with a segmented output
    * Show Data shown for any node with a data output
- Adjusted ImageStateController class (notifiers.dart) to hold data for overlays (boolean overlay flag, overlayNodeID and overlayPortID)

**API**
- Added code to add an overlay of segmented outlines to images generated by frontend_operations.create_image() in the API, by taking the segmented data specified by overlayNodeID and overlayPortID, applying ski.segmentation.find_boundaries to get outlines and adding as an extra channel to the processed image.
- Add ability to store overlays along with images when locking a canvas.

### Changed
- Refactored type policies in API:
    * Rather than flags for is_array, is_image etc added a format attribute with a string value of "array", "image", "table", "value.
    * replaced 'numpy' attribute with 'type' attribute - preparation for non-numpy data types (panda tables).
    * replaced data_type with policy_reference.
- Renamed dtype in ParameterMetadata and ImageMetadata as data_policy to remove ambiguity.
- Changed error streaming from main.py on graph_update (main.update_graph()) to response streaming, sending back a dictionary on success or failure holding "status" (failed or compeleted), downstream_nodes (list of node_ids of any nodes who's values have changed) and, if required, errors (list of error messages associated with update). This allows timely updating of image canvases in UI if any of the associated node data is changed during a graph update.

### ImageOperations
Segment Binary Image - takes a single channel, binary image of any z size and segments.
Clear Regions - takes input of single channel, segmented (or binary) image and single channel 8-bit image and clears all regions.
Clear Outside Regions - takes input of single channel, segmented (or binary) image and single channel 8-bit image and clears anything outside regions.

### Bug fixes
- Fixed bug where ImageController sliders had z + 1 positions.
- Fixed bug where swapping an ImageCanvas from an image where z > 1 to an image with a z dimension of 1 caused an error
- Fixed missing Node port colours in GraphCanvas
- Fixed images not updating on parameter change (by adjusting error streaming on graph update, described above)
- Fixed issue where all integers UI parameters in GraphCanvas had a default max value of 10, not just integers using a slider 
- Fixed issue where load_image_binary hardcoded ImageOperation was not performing correctly (incorrect parameter, not in start_nodes list)
- Fixed bug with conversion from ImageBinary to ImageSegmented DataPolicies.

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