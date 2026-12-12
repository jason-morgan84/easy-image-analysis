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

# 1. Document Changelog

|Date		|Version	|Changes Made		|
|:--		|:--		|:--				|
|25/08/26	|0.1.0		|Initial notes on design	|
|26/08/26	|0.2.0		|Added description of project aims|
|27/08/26	|0.3.0		|Added description of DataType classes|
|28/08/26	|0.3.1		|Added description of Shape and Image classes|
|28/08/26	|0.3.2		|Added description of Parameter, ImageOperation and ImageOperation Directory classes|
|01/09/26	|0.3.3		|Added description of backend class structure|
|01/09/26	|0.3.4		|Added description of Node, Port, Connection classes|
|01/09/26	|0.3.5		|Added description of Workflow class|
|03/09/26	|0.4.0		|Added description of UI and UI diagram|
|05/09/26	|0.5.0		|Merged in test plans|
|05/09/26	|0.6.0		|Converted to markdown document|
|05/09/26   |0.7.0      |Added type and shape conversions to description of Image|
|05/09/26   |0.7.1      |Added __iter__ to Shape class and included in unit testing|
|05/09/26   |0.7.2      |Made it explicit in description of Image class that images should always have four dimensions|
|05/09/26   |0.7.3      |Added Image.Unsqueeze to Image class description and unit testing|
|05/09/26   |0.7.4      |Added description of implicit and explicit type conversions to Image DataTypes|
|06/09/26|0.7.5|Added description of class variables to Shape and removed unsqueeze from Image classes|
|07/09/26|0.7.6|Updated description of Shape class to include new definitions of dimensions and class functions|
|07/09/26|0.8.0|Added description of Parameter unit testing|
|08/09/26|0.8.1|Added description of ImageOperation unit testing|
|08/09/26|0.8.2|Added test_sample function to documentation and unit test plans for Type classes|
|08/09/26|0.8.3|added reference to DataTypes.test_sample being given as 0sg|
|09/09/26|0.8.4|Type classes: added description of numpy class variable and changes to to_numpy functions.|
|09/09/26|0.8.5|Parameter class: added shape arguement and updated unit testing|
|09/09/26|0.8.6|Type class: clarified description of use cases of Type classes|
|09/09/26|0.8.7|Parameter Class: Updated unit testing|
|10/09/26|0.9.0|Started major re-write of description of classes, class heirarchy and type checking|
|11/09/26|0.9.1|Re-wrote description of DataType classes to explain base class/child class structure|
|13/09/26|0.9.2|Re-wrote description of Image class and Image unit testing|
|13/09/26|0.9.3|Re-wrote description of Parameter class and Parameter unit testing|
|14/09/26|0.9.4|Re-wrote description of ImageOperation class and unit testing|
|14/09/26|0.9.5|Documented run_code function in ImageOperation|
|15/09/26|0.9.6|Described refactoring of dictionary in ImageOperation to dataclasses and updated unit testing|
|18/09/26|0.10.0|Added description of error handling and logging code|
|19/09/26|0.11.0|Added detail to description of ImageOperation and flow chart|
|19/09/26|0.12.0|Added description of versioning and Changelog.md|
|22/09/26|0.13.0|Added description of LogItem in error_handling.py|
|23/09/26|0.14.0|Updated specification and unit testing for ImageOperationDirectory class|
|24/09/26|0.14.1|Updated unit testing for ImageOperationDirectory class|
|25/09/26|0.14.2|Updated unit testing for ImageOperationDirectory class import testing|
|25/09/26|0.15.0|Updated description of Port class and Port class unit testing|
|25/09/26|0.15.1|Updated Port class unit testing|
|26/09/26|0.15.2|Updated Connection class description and added class unit testing|
|27/09/26|0.15.3|Added description of ConnectionError exception to Error Handling section|
|28/09/26|0.15.4|Added description of ActivationError exception to Error Handling section|
|28/09/26|0.15.4|Updated description of Node class and added class unit testing|
|30/09/26|0.16.0|Added plans for implementation of WorkFlow class to WorkFlow class description|
|01/10/26|0.16.1|Added transpose function to description of Image class, added transpose unit testing|
|01/10/26|0.16.2|Updated description of connection class from input/output to source/target|
|01/10/26|0.16.3|Added description of permitted_conversions and warned_conersions to Type classes|
|01/10/26|0.16.4|Added description of load_image and save_image to ImageOperation files section|
|01/10/26|0.16.5|Moved description of references to UI elements from Parameter to ParameterParcel class|
|03/10/26|0.16.6|Updated description of error_handling.log to append log items to list rather than return them|
|03/10/26|0.16.7|Added description of convert() function to Image and Parameter classes and unit testing|
|06/10/26|0.17.0|Refactoring data transfer between nodes. Removed description of Image and Parameter classes|
|06/10/26|0.17.1|Added description of MissingDataError in error_handling.py|
|06/10/26|0.17.2|Refactoring data transfer between nodes. Updated description of classes and class interactions. |
|06/10/26|0.17.4|Refactoring data transfer between nodes. Updated class structure diagram. | 
|08/10/26|0.17.5|Refactoring: updated unit testing for ImageOperation | 
|09/10/26|0.17.6|Added description of data_checks.py|
|09/10/26|0.17.7|Added unit testing for data_checks.py|
|10/10/26|0.17.8|Added is_input flag description to Ports class|
|10/10/26|0.17.9|Refactoring: moved unit testing and description of transposition and conversion functions from Connection to WorkFlow classes|
|12/10/26|0.17.10|Added documentation of warn function in error_handling.py|
|12/10/26|0.17.11|Added plans for next development stage (1.5 - ImageOperation files)|
|13/10/26|0.17.12|Added get_next_nodes to WorkFlow class description|
|14/10/26|0.17.13|Updated WorkFlow unit testing|
|14/10/26|0.17.14|Clarified description of shape checks carried out during add_connection|
|16/10/26|0.17.15|Updated descriptions of type policies|
|17/10/26|0.17.16|Updated get_previous_nodes unit testing and added GraphError description to error handling|
|18/10/26|0.17.17|Planned unit testing for WorkFlow transpose and update_graph functions|
|24/10/26|0.18.0|planned unit testing for LoadImage|
|24/10/26|0.18.1|moved tranpose unit testing out of workflow section|
|24/10/26|0.18.2|planned unit testing for SaveImage|
|24/10/26|0.18.3|added description of ExportError to Error Handling section|
|27/10/26|0.18.4|added description of ignore for folders in ImageOperationDirectory|
|27/10/26|0.18.5|Updated specification for ImageOperations and Metadata|
|27/10/26|0.18.6|Update Specification description of WorkFlow class and how this defines and checks data flow through graph|
|30/10/26|0.18.7|Update error_handling.py description to include ShapeError|
|01/11/26|0.19.0|Added documentation for import_luts and import_luts unit testing|
|01/11/26|0.19.1|Added documentation for create_image|
|01/11/26|0.19.2|Added unit testing for create_image|
|02/11/26|0.19.3|Described full WorkFlow unit testing|
|09/11/26|0.20.0|Added port_name to description of port class |
|09/11/26|0.20.1|Added description of create_frontend_node_description|
|09/11/26|0.20.2|Added description of unit testing of create_frontend_node_description|
|13/11/26|0.20.3|Added description of remove function to workflow with unit testing|
|13/11/26|0.20.4|Updated description of remove functionunit testing|
|24/11/26|0.21.0|Updated description of WorkFlow edit_node unit testing|
|24/11/26|0.21.1|Updated description of ParameterMetaData to include requirement for a default parameter value for user input|
|24/11/26|0.21.2|Updated unit testing description for ParameterMetaData|
|27/11/26|0.21.3|Updated unit testing description for ImageOperationDirectory|
|28/11/26|0.21.4|Updated unit testing description for Node instantiation with default user_input port value|
|29/11/26|0.21.5|Planned unit testing for main.py FastAPI functions|
|29/11/26|0.21.6|added description of FastAPI setup and functions in main.py|
|29/11/26|0.21.7|Planned unit testing for flutter CustomNodeEditorController class addNode and connect functions|
|30/11/26|0.21.8|Planned unit testing for flutter CustomNodeEditorController class setParams and remove functions|
|04/12/26|0.21.9|Planned unit testing for flutter CustomNodeEditorController class undo and redo functions|
|05/12/26|0.21.10|Planned unit testing for flutter image_canvas.dart|
|06/12/26|0.22.1|Planned unit testing for main.py get_lock_image function|
|06/12/26|0.22.2|Added unit tests for main.py get_image for locked canvas|
|07/12/26|0.22.3|Added description of lock canvas logic to UI section of specification|
|07/12/26|0.22.4|Planned unit testing for onLockImage|
|08/12/26|0.22.5|Updated unit testing for main.py get_lock_image|
|08/12/26|0.22.6|Updated description of notifiers|
|08/12/26|0.22.7|Updated image_canvas and graph_canvas unit tests to check for errorController visibility|
|11/12/26|0.23.0|Added unit test for main.py get_new_node() sending ImageOperation alerts|
|11/12/26|0.23.1|Added unit test frontend_operations create_frontend_node_description for catching non-serialisable data|
|11/12/26|0.23.2|Added unit test for customNodeController addNode for warning dialogue if added node associated with an alert|
|12/12/26|0.23.4|Added description of constants.py|
|13/12/26|0.23.4|Added description of build releases using build_release.ps1|

# 2. Premise and Aims
Over the last 10 years, a lot of my research has been based on image analysis. I have developed my own workflows using one or a combination of FIJI, Python and C#. With the ease of high-definition microscopy at various levels, thorough, repeatable and robust image analysis is becoming more and more important – even with the advent of AI, there will always be a role for classical image analysis. However, getting into analysing your own images can have quite a high barrier to entry. This is exacerbated by some of the weaknesses in the image analysis tools mentioned above:
1.	It’s hard to compare the output to the input, particularly when stringing together multiple steps.
2.	It’s difficult to know what tools are out there – you might think you have complex needs when what you’re trying to do is a solved problem and can be done in a single step.
3.	Particularly when getting into coding for image analysis, it can be very difficult to get different functions to talk to one another. Frequently, the challenge is in understanding how to manipulate the image into the correct format and dimensions for a particular function. Once, you’ve done that, the actual analysis is simple.
With that in mind, I’ve got three main aims to this software:
1.	It needs to be educational by easing users into the image analysis tools that are available.
2.	It needs to be intuitive, with a simple UI where the same actions will always lead to the same effects.
3.	It needs to have a large, well-structured and well-documented list of functions. To aid this, it needs to be easily expandable.
This will be done by allowing the user to use drag-and-drop nodes and connections to draw an image analysis workflow. A pair of input/output images will allow immediate comparison between the original image and the changes at each step.

## 2.1 Educational
To be educational, it should not place unnecessary barriers to learning. This means things like conversions between data types and transposition of dimensions should be dealt with behind the scenes, EXCEPT where they are directly relevant to proper image analysis (for example, trying to do binary processes on non-binarised data).

Feedback should be immediate, so adding a new process into the workflow, or changing a parameter, will update the output image so the user can see its effect.

Image analysis processes will be categorised in such a way that the user can get some idea of what they do before trying them, and documented so that it’s easy to learn what they do and how they work.

You shouldn’t have to do something unrelated to image analysis (ie, learn to code) to analyse images. At the same time, it should provide the tools to develop the user’s ability to use code in image analysis. An end goal is to have the option to export the user’s image analysis workflow to functional, documented python code.
## 2.2 Intuitive

This largely comes down to the UI. It should be simple, with the more complex options present but not in the way, and focussed around the three main elements: the two image windows and the workflow.

It should have the capacity to deal automatically with data conversions that the user doesn’t need to see, while giving hints on how to fix conversions which are required to develop an understanding of image analysis (e.g., how to flatten a z-stack image, how to binarise an image).

## 2.3 Expandable

The ability for the software to organise the workflow should be independent of exactly which image analysis functions are included but should, within reason, work for any function.

This means new functions, with the correct formatting and using the correct classes, should be able to slot directly into the software simply by saving them into the correct folder.

Crucially, adding in a new function should not require messing with the UI or base code.

# 3. System Backend Architecture & Class Structure

![System Class Structure](/docs/class_structure.svg)

The main image analysis workflow will be made up of a graph of Nodes connected by Connections.

Each Node will act as a hanger for code to act on the inputted image. The code will be defined in an ImageOperation class. The Node will contain a reference to the relevant ImageOperation along with input and output Ports, which cache the input and output data for each ImageOperation.

Each Port acts as an input or output for a single piece of data for a single ImageOperation. For example, if an ImageOperations requires two images and a parameter and delivers a single image, it will have three input ports and one output port. Each port has two attributes, the metadata and the data. The metadata holds the constraints and expectations of the data. For an image, this will be data type, constraints on shape (eg, is this image expected to be a single channel or a single z-slice, or does it not care), the shape mapping (which image dimensions are held in which data dimension). For a parameter, this will be the data type and any requirements for getting the parameter from the UI, if relevant. Metadata will be stored in ImageMetadata and ParameterMetadata classes. These are defined by the ImageOperation and are required on Port instantiation by a Node. Data will be passed along later, either from a Connection for an input Port or an ImageOperation for an output Port and which be checked against the metadata. Data is cached in the Port, not the connection or ImageOperation.

A connection connects an output Port of one Node to an input Port of another Node. It carries out a number of checks on the data to check it meets the expectations of the connected Port (defined by the metadata). Where possible, simple changes (type conversion and shape transposition) will be carried out on the data. If more complex changes to the data are required, the user will be prompted.

ImageOperations are the actual image analysis functions carried out by nodes. They can use existing image analysis libraries (such as scikit image) or custom functions. To allow easy expandability, each ImageOperation is held in its own file which are imported to an ImageOperationDirectory on startup. They also contain definitions of input/output data types and image shape.

To allow consistent data transfer through the workflow, a number of classes are used to define the structure of the data. These include custom DataTypes, and classes defining the image and its shape, and input parameters to ImageOperations. These are used to streamline user input and data transmission, but are not used in actual image analysis, where standard NumPy data types are used.

## 3.1 Interaction between backend classes and frontend UI

The UI is defined in more detail in the Frontend section, but the Backend interacts with the UI in a few main ways. Firstly, users drag-and-drop nodes based on their desired image analysis workflow.

Each node is associated with a given ImageOperation and the parameters of that operation are designed to allow the UI to automatically draw a dialog requesting the required information in a relevant format, without each new operation requiring adjustments to the UI.

They can then draw connections between the nodes. A single node has a defined number of inputs (defined by the ImageOperation) but can output to as many other nodes as required. On drawing the connection, the WorkFlow class checks that the connection can provide an image/value in the proper data type and shape. If so, the ImageOperation is carried out allowing immediate feedback in one of the two image views. If not, and the connection cannot carry out simple shape or type conversions, the user is warned of the problem. Where possible, this warning will provide hints towards available ImageOperations that could be used to fix the problems with the data (for example, carry out a Z-projection to flatten the image). 

## 3.2 Classes

### 3.2.1 DataPolicy classes

Data is passed through the WorkFlow as numpy data types. DataPolicy classes define constraints and characteristics of this data, allowing it to be transferred through the WorkFlow in a reliable and predictable way.

Policies are all based on a defined base class, BasePolicy. This defines the characteristics of a custom data type with the following variables:

* data_policy - this provides a reference to this policy in the DataPolicy enum in constant.py
* numpy - the defines the required numpy data type (eg np.uint8, np.bool, np.float64)

* description - text description of policy and what its for
* min_value - if the value must be with a range, this defines a minimum value (default is None)
* max_value - maximum allowed value, if defined (default is None)
* is_image - does this policy describe an image? 
* is_array - does this policy describe an array (true) or scalar (false) value? An image is assumed to be mutli-dimensional, is_array should not be set to True.

* permitted_conversions - these are the other policies this data is allowed to be be automatically converted into by WorkFlow (eg, between 8bit int and 8bit float)
* warned_conversions - these are the policies classes this data can be converted into by WorkFlow, with a prompt to the user (ie, binary image to 8 bit image - this is possible, but will likely unbinarise the image)


By default, seven data policies are defined. Three are used to define images, two to define 1D variables and two to define non-image arrays:

* ImageInt - For images stored as integers in the range 0 ≤ int ≤ 255
* ImageFloat - For images stored as floats in the range 0 ≤ float ≤ 1
* ImageBinary - For binarised images. Stored as integer 0 or 1, will accept boolean values.

* ValueInt - For 1D integer variables
* ValueFloat - For 1D float variables

* ArrayInt - for multi dimensional integer variables
* ArrayFloat - for multi dimensional float variables

BasePolicy has three @classmethods:
  - validate - this checks that an inputed value matches the policy definition
  - to - this converts a passed value to a format compatible with another policy, for example, converting an 8bit integer image to a float image.
  - _convert - this carries out the actual conversion - the default function will return an error when used, this needs to be coded for any new policy for the relevant conversions.

For new DataTypes, conversion between types will result in a NotImplementedError. To fix this, implement a custom to(self, dtype) function in your custom class defining the possible conversions.

DataPolicies are wrapped in an Enum to simplify access from other classes and to simplify refactoring if data types need to be changed in the future. For each policy, the data_type class variable must point to the relevant name in the Enum (stored in constants.py).

### 3.2.2 Shape class

This exists to hold data related to the shape of transmitted images. It will hold integer values for:
* c (channels)
* z (depth)
* y (height)
* x (width) 

The class attributes are defined in the class variable dimensions:

* dimensions- the current dimensions and default order (c, z, y, x). This is in the form of a tuple defining the order, used in the __iter__ and __getitem__ dunders below.

__init__ takes kwargs to initialise attributes. These attributes must include all the dimensions listed in dimensions and nothing else.

It contains other class variables to define limits on image Shape:

* max_image_dimensions - the max number of dimensions an image should have (4).
* min_image_dimensions - the minimum number of dimensions an image should have. This is currently set at 4, the same as max, to allow for consistent expectations for image processing. Un-used dimensions should have size 1.

Shape has __iter__ dunder to return values in the order defined above, __getitem__ and __setitem__ dunders to return and set values and __copy__ and copy() functions to allow copying. __getitem__ and __setitem__ accept and return values as either strings (c,z,y,x) or integer indices (0,1,2,3 - as defined by order in dimensions).

Shape also has functions to convert between dimensions in string and integer formats.

Shape will be used to hold shape related information in a number of classes and contexts:

* Image class – this will reflect which dimension of the multi-dimensional array holds which dimension of the image.
* ImageOperation class:
    1.	Constraints on input – does the operation need a specific shape (eg Z = 1 for a flat image) or accept any size for a specific dimension (in which case, -1 is used).
    2.	Effects on output – what effect an operation will have on the image shape, for example Z-projection will result in a Z of 1, while other dimensions will be left unchanged (-1).
* Node and Port classes – this will mirror the usage in ImageOperation classes
* Connection class – this may be required to reshape the image from the shape given by the input port to the shape given by the output port.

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


#### 3.2.10.1 Workflow Implementation

__Stage 0__
- Add permitted conversions and conversions with warnings to Types
- ~~update connection class and unit testing - it should check input port is a node_output port and output port is a node.input port~~ checked in add_connection function
- re-add transposition to Image and unit test
- update nomenclature for connections from input and output to source and target (if I'm talking about an input to a connection being the output of an output port, things get confusing)
- Update ParameterPackage with user_input flag

__Stage 1__
* Create class.
* Only arguement passed in is an ImageOperationDirectory
* This needs a setter to ensure it is of Class ImageOperationDirectory
* Two key dictionaries created in __init__
  - nodes
  - connections
* One function called from __init__
  - initialise_load_image - creates a load_image node as graph start point
* Instance variables created in __init__
  - max_id - highest value used for a node or connection id - increments each time a new node/connection is created
  - update_on_change - if True, updates whole graph every time theres a change. If False, waits for update call
  - start_node - nodes dictionary key of start node (a load image node)
* Create add_node(ImageOperation, key) function
  - this adds a key/value pair to nodes dictionary
  - dictionary key is node.ImageOperation.UniqueID
  - gets uniqueID and checks the key isn't already in dictionary
  - value is Node(ImageOperation)
* Create delete_node(key) function
  - removes node with given key from nodes dictionary
  - also removes associated connections
* Create add_connection(key, input_node, input_port, output_node, output_port) function
  - checks if a connection can be made
    - follows workflow_error_checking flow char
    - if connection is possible and compatible, create node
    - if connection is possible but simple incompatibilities, create node with relevant conversions/transpositions
    - if connection is not possible, raise error and log
  - key is connection.unique_id
  - value is Connection(key, input_node, output_ndoe, input_port, output_port)
  - calls update_graph
* Create delete_connection(key) function
  - removes connection with given key from nodes dictionary
  - calls update_graph
  
__Stage 2__
* update_graph function
  - traverse through graph (choose a traversal method)
  - update node is_ready flags
    - if all connected input nodes are ready, set ready is true
  - where is_ready is true and needs_update flag is true, update node
  - carry on traversing through graph till all nodes checked

__Stage 3__
* Once ImageOperation API is developed and key initial ImageOperations are implemented, add and test responses to incompatible connections suggesting an ImageOperation that might solve incompatibility.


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

It also holds a constant defining the ID of the canvas it's attached to, which is set at instantiation.

Future versions will also define:
* zoom
* xCentre
* yCentre
On implementation of zoom and panning.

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

# 8 Development Plan
## Stage 0 - Planning
* Plan overall design.
* Plan class structure.
* Plan graph flow.
* Plan main UI elements.
* Set up project and directory structure for development and testing.
## Stage 1 - Backend
### Stage 1.1 – Backend Foundation and Composition Classes
* Plan unit testing for DataType, Shape, Image and Parameter classes.
* Implement DataType, Shape and Image and Parameter classes.
* Test DataType, Shape and Image and Parameter classes.
### Stage 1.2 – Backend Execution Classes
* Plan unit testing for ImageOperation and ImageOperationDirectory classes.
* Implement ImageOperation and ImageOperationDirectory classes.
* Test ImageOperation and ImageOperationDirectory classes.
### Stage 1.3 – Backend Interface Classes
* Plan unit testing for Port, Node and Connection classes.
* Implement Port, Node and Connection classes.
* Test Port, Node and Connection classes.
### Stage 1.4 – Backend WorkFlow Class
* Detailed planning for WorkFlow class.
* Plan implementation for WorkFlow class.
* Plan unit testing for Workflow class.
* Implement Workflow class.
* Test Workflow class.
### Stage 1.5 - ImageOperation Files
* Sample ImageOperation files
* ImageOperation file documentation
* ImageOperation file test harness
* Hardcoded ImageOperations
  - LoadImage (note: output image_shape_constraints must equal loaded image dimensions)
## Stage 2 - Frontend
### Stage 2.1 – Frontend Planning
* Detailed plans for frontend from initial overview.
* Plan implementation of frontend.
# 9 Testing
## 9.1 – Backend Foundation Classes
### 9.1.1 DataType
**BaseType**
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|allowed_subtypes | Use test value of type where type not listed in allowed_subtypes | Type Error | No type error |
|is_array validation | Enter [1, 2] to data type expecting scalar values | Type Error | Data accepted |
|is_array validation | Enter 2 to data type expecting list values | Type Error | Data accepted |
|Array shape | Enter multi-dimensional array to type expecting multi-dimensional array | Array maintains shape | Array shape changed |
|Min/Max bounds | Enter value above max_value | Value Error | Value accepted |
|Min/Max bounds | Enter value below min_value | Value Error | Value accepted |
|to_numpy| Convert value using to_numpy function | Expected value of correct type | Incorrect value<br>Incorrect type |
|Immutability | Modify original input list after instantiation of array data type | Value doesn't change | Value does change |
|Immutability | Modify original input np.array after instantiation of array data type | Value doesn't change | Value does change |
|Immutability | Modify original input value after instantiation of scalar data type | Value doesn't change | Value does change |
|Immutability | Modify original numpy type value after instantiation of scalar data type | Value doesn't change | Value does change |

**Every child class** 
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|Required class variables | Test that DataType.numpy, DataType.allowed_sub_types and DataType.data_type are not None | Test pass| Test fail |

**Every conversion of every child class**
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
| Output type | Output type matches dtype arguement following explicit conversion using (.to(dtype))| Test pass| Test fail |
| Output type | Output type matches dtype arguement following implicit conversion (dtype(value))| Test pass| Test fail |
| Output value | Output value matches dtype arguement following explicit conversion ((.to(dtype))| Test pass| Test fail |
| Output value | Output value matches dtype arguement following implicit conversion (dtype(value))| Test pass| Test fail |
| Value drift | Carry out repeated conversions between data types| No drift in values| Drift in values |

**sample_data**
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|dtype checks | Input value of non DataType type    |Type error |Value accepted| 
|shape checks | Input value dtype where is_array = true but no shape passed   |Type error |Value accepted| 
|shape checks | Shape passed, but not as np.array, tuple or list   |Type error |Value accepted| 
|shape checks | Shape passed, but not as array of integers   |Type error |Value accepted| 
|type checks| Input value of DataType type | Output of expected type | Output of different type|
|shape checks | For array dtype, does output have expected shape with randomized values | Shape matches shape arguement | shape doesn't match shape arguement|
|shape checks | For array dtype, does output have expected shape with 0 values | Shape matches shape arguement | shape doesn't match shape arguement|
|value constraint check | For array dtype with min, max values, do random values conform to min and max | values conform | values out of range/value error from underlying type |
|output type checks| Check that output types match expecations for numpy = True and numpy = False | Correct outout types | incorrect output types |

### 9.1.2 Shape
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|init|Instantiate class with missing attribute|AttributeError: "Shape class instantiated with missing argument" | No error|
|init|Instantiate class with unexpected attribute|AttributeError: "Shape class instantiated with unexpected arguement" | No error|
|Type constraints	|Insert non integer data	|Type Error	| Type converted to correct type<br>Wrong type ignored|
|Immutability|Input values based on variable then change variable |Values in DataType do not change|Values change|
|Itterability|Test iteration|Iteration returns correct values|Iteration returns incorrect values|
|get_item|Test getting items using either index or dimension string| returns correct values|Returns incorrect values|
|set_item|Test setting items using either index or dimension string| Sets correct values|Sets incorrect values|

### 9.1.3 Tranpose Function
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|tranpose | send in non nparray 'value' | TypeError: expected value as np.array|
|tranpose | send in non new_shape not as Shape class | TypeError: expected new_shape as Shape class|
|tranpose | send in non new_shape with inproper value (less than 0, greater than Shape.max_image_dimensions)| ValueError: new_shape shape dimensions out of range |
|tranpose | Send in valid new_shape and value| output with expected shape |

## 9.2 – Metadata Classes

### 9.2.1 ImageMetadata
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|Type constraints|	Use unexpected data type (not ImageInt, ImageFloat or ImageBinary)|	Type Error	| Type converted to correct type<br>Incorrectly type data used anyway</li></ul>|
|Shape constraints	|Insert input array with more or less than min/max dimensions defined in Shape.py |Value Error	|	Wrong shape array accepted|
|Shape constraints	|Input shape data not in Shape class|Type Error	|	Wrong class ignored|
|get_image_shape() | Get image shape of various shape pixel arrays | Gives correct shape | Gives incorrect shape |
|convert| convert arguement not in image_types class | Type error | No error given |
|convert| convert test image | output of expected type | output not of expected type |
|transpose| new_shape arguement not in Shape class | Type error | No error given |
|transpose| new_shape arguement has values out of range |Value error | No error given |
|transpose|transpose test image | resulting image pixel_array has expected Shape | resulting image pixel array has incorrect shape |

### 9.2.2 ParameterMetadata
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |  
|Type constraints|	Input data type not a member of DataType.value_type/DataType.array_type|	Type Error: expected ParameterMetadata dtype from DataType.types	|
|is_input| give non boolean is_input value | Type error: user_input flag expected to be boolean |
|ui_element| test user_input true without user_interface element| Value error: defined UI element required where user_input flag is True |
|ui_element_options| test user_input true without user_interface_optoins default value| Value error: ui_element_options missing 'default' dictionary item for user_input |
|ui_element_options| test user_input true without incompatible user_interface_optoins default value| Value error: ui_element_options default value of incompatible type |


## Stage 9.3 – Backend Excecution Classes

### 9.3.1 data_checks.py
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|check_metadata| send metadata not as dictionary | TypeError: expected to be dictionary|No error|
|check_metadata| send metadata as dictionary but not of ImageMetadata/ParameterMetadata classes| TypeError: for metadata {}, expected values of type|No error|
|check_data_dictionaries|  data sent to function exists | ValueError: metadata present with no data: '{}'|No error|
|check_data_dictionaries|  data sent to function is a dictionary | TypeError: expected image to be dictionary|No error|
|check_data_dictionaries|  set data where resepective metadata not present | TypeError: data present with no metadata: '{}'|No error|
|check_data_dictionaries|  set data where the key in data dictionary is not present in the dictionary of metadata | ValueError: key present in data dictionary '{}' but not in metadata|No error|
|check_data\check_type|set data where the dtype does not match dtype defined in metadata|TypeError: dictionary value of incorrect type|No Error|
|check_data\check_image_shape|set image where the shape does not match shape defined in metadata|ValueError: image shape does not match metadata| No Error|
|check_data\check_parameter_shape|set parameter where shape does not exist in metadata|ValueError: no shape defined in metadata for array type parameter test.input|No Error|
|check_data\check_parameter_shape|set parameter where the shape does not match shape defined in metadata|ValueError: array shape does not match shape metadata for test.input|No Error|
### 9.3.2 ImageOperation
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|input_image_metadata setter| check input_image_metadata exists (input_image_metadata) | ValueError: for ImageOperation, input_metadata is required| No error|
|all metadata setters| input metadata where metadata isn't a dictionary| TypeError: expected {} to be dictionary|No TypeError given|.
|all metadata setters| input metadata where metadata is a dictionary with values of wrong class| TypeError: for metadata dictionary '{}', expected values of type|No TypeError given|
|reset_output| check outputs are set to None| outputs set to None| outputs not set to None|
|reset_input| check inputs are set to None| inputs set to None| inputs not set to None|
|run_code| call run_code with no code | RuntimeError: no code exists | No error given |
|run_code| run_code with no input_image | ValueError: metadata present with no data | No error given |
|run_code|run_code with input_parameter_metadata but no input_parameter| ValueError: metadata present with no data |No error given |
|run_code|run_code with input_parameter but not input_parameter_metadata| ValueError: data present with no metadata|No error given |
|run_code|run_code where input_image_data type doesn't match input_image_metadata|TypeError: dictionary value of incorrect type| No error given |
|run_code|run_code where input_image shape deosn't match input_image_metadata|ValueError: image shape does not match metadata| No error given |
|run_code|run_code where input_parameter_data type doesn't match input_parameter_metadata|TypeError: dictionary value of incorrect type| No error given |
|run_code|run_code where input_parameter_data shape doesn't match input_parameter_metadata|ValueError: array shape does not match shape metadata| No error given |
|run_code|run_code with no output metadata|RuntimeError: no defined outputs present for ImageOperation| No error given |
|run_code|run_code with existing output data and check it changes|Output changes|Output doesn't change |
|run_code|Code provided creates an error|RuntimeError: error executing operation |No error passed on|
|run_code|Code provided doesn't create an output|Runtime error: operation did not generate an output|No error passed|
|run_code|Code provided changes inputs|Runtime error: operation altered input values|No error passed|
|run_code|Code provided returns an image with type that doesn't match metadata|TypeError:dictionary value of incorrect type| No error given |
|run_code|Code provided returns an image with shape that doesn't match metadata|ValueError:image shape does not match metadata| No error given |
|run_code|Code provided returns an parameter with array type that doesn't match metadata|TypeError:dictionary value of incorrect type| No error given |
|run_code|Code provided returns an parameter with array shape that doesn't match metadata|ValueError: array shape does not match shape metadata| No error given |

### 9.3.3 ImageOperationDirectory
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|ImportList|Import ImageOperation with correct category| Correct category saved to ImageOperation | Incorrect category|
|ImportList|Test ImageOperation with no/incorrect version number|  ImageOperation rejected and reported | ImageOperation accepted|
|ImportList|Import an ImageOperation that should not be accepted because of missing arguements| ImageOperation rejected and logged | ImageOperation accepted|
|ImportList|Import an ImageOperation that should not be accepted because of invalid arguements| ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|Test loading an ImageOperation with no input_image| ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|Test loading an ImageOperation with non-functioning code (code returns error)|ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|Test load an ImageOperation which produces an image output in the wrong format(not ImagePackage)|ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|ImageOperation which produces a parameter output in the wrong format (not ParamaterPackage) |ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|Test load an ImageOperation which produces an image output in the correct format with a missing pixel array|ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|Test load an ImageOperation which produces an image output in the correct format with missing mapping data|ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|Test load an ImageOperation which produces an image output in the correct format with incompatible shape and mapping data| ImageOperation accepted|
|ImportTesting|Test load an ImageOperation which produces a parameter output in the correct format with a missing value|ImageOperation rejected and logged | ImageOperation accepted|
|ImportTesting|Correct ImageOperation which only produces an image output|ImageOperation accepted | ImageOperation rejected|
|ImportTesting|Correct ImageOperation which only produces a parameter output|ImageOperation accepted | ImageOperation rejected|
|ImportTesting|Correct ImageOperation which produces a parameter and image output|ImageOperation accepted | ImageOperation rejected|
|ImportTesting|Correct ImageOperation with a user_input = True parameter and correct default value |ImageOperation accepted | ImageOperation rejected|
|ImportTesting|Correct ImageOperation with a user_input = True parameter and correct Array default value|ImageOperation accepted | ImageOperation rejected|
|ImportConstraints|Import an ImageOperation with unacceptable import|  ImageOperation rejected and reported | ImageOperation accepted|
|ImportConstraints|Import an ImageOperation with acceptable import|  ImageOperation imported | ImageOperation accepted|

## 9.4 Backend Interface Classes

### 9.4.1 Port Class
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                | 
|port_id setter |create port without port_id | ValueError: "port_id required for port instantiation" | No error|
|node_id setter |create port without node_id | ValueError: "node_id required for port instantiation" | No error|
|is_input setter |create port without is_input | ValueError: "is_input flag not set for port" | No error|
|is_input setter |create port where is_input not boolean| TypeError: "is_input flag expected boolean" | No error|
|metadata setter | Pass in value that is not ImageMetadata or ParameterMetadata class | TypeError: "meta data expected as ImageMetadata or ParameterMetadata class" |No error|
| data setter | For scalar data, pass in data that is not of type metadata.dtype.numpy | TypeError: data passed to port with unexpected dtype; for port {self.port_id} expected {self.metadata.dtype}|No error|
| data setter | For image or array data, pass in data that is not of type np.ndarray | TypeError: data passed to port with unexpected dtype; for port {self.port_id} expected np.ndarray | No Error|
| data setter | For image or array data, pass in data that is not a ndarray of type metadata.dtype | TypeError: data passed to port with unexpected dtype; for port {self.port_id} expected {self.metadata.dtype.numpy}| No error|
| data setter | For image data, pass in a Shape arguement that is not present in Shape.dimensions* | AttributeError: dimension present in Shape.dimensions that is not a Shape arguement | No error|
| data setter | For image data, pass in data that doesn't match metadata.image_shape_constraints and metadata.image_map | ValueError: image_type passed to port with incorrect shape | No error|
| data setter | For array data, pass in data that doesn't match metadata.shape | ValueError: array_type data passed to port with incorrect shape| No error|
| data setter | Pass in data where metadata.dtype does not define dtype from DataTypes** | TypeError: port MetaData defines unexpected dtype| No error|
* this error should be impossible to generate given current structure of Shape, it will give an error from Shape class instead. Leave in case of future changes to Shape class
** This error should also be impossible to generate given current structure of Metadata classes, wil give an error from ImageMetadata or ParameterMetadata instead.

### 9.4.2 Connection Class
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                | 
| source_port     |source_port not Port class|Type error|source_port accepted|
| target_port |target_port not Port class|Type error|target_port accepted|

### 9.4.2 Node Class
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                | 
| image_operation setter     |Provide image_operation thats not ImageOperation class|Type error|Input accepted|
| port initiation     |Associate Node with ImageOperations with varying numbers of input_images and input_parameters|Total input ports equals sum of length of ImageOperation input_image and input_parameter directories<br>Input ports have expected IDs|Incorrect number of input ports<br>Incorrect port names|
| port initiation     |Associate Node with ImageOperations with varying numbers of output_images and output_parameters|Total output ports equals sum of length of ImageOperation output_image and output_parameter directories<br>Output ports have expected IDs|Incorrect number of output ports<br>Incorrect port names|
| port initiation     |Check port data set for a user_input input Parameter|port.data set correctly| port.data not set|
| port activation <br> pre-tests | Activate node where is_ready is false | ActivationError | node activates|
| port activation <br> pre-tests | Activate node where an input port_id is in an incorrect format (not type.name) | ActivationError | node activates|
| port activation <br> pre-tests | Activate node where an input port_id name does not correctly reference a ImageOperation input_image dictionary key | ActivationError | node activates|
| port activation <br> pre-tests | Activate node where an input port_id name does not correctly reference a ImageOperation input_parameter dictionary key | ActivationError | node activates|
| port activation <br> pre-tests | Activate node where an image input port does not contain pixel_array or mapping | ActivationError | node activates|
| port activation <br> pre-tests | Activate node where a parameter input port does not contain value | ActivationError | node activates|
| port activation <br> post-tests | Activate node where an output port_id is in an incorrect format (not type.name) | ActivationError | node activates|
| port activation <br> post-tests | Activate node where an output port_id name does not correctly reference a ImageOperation output_image dictionary key | ActivationError | node activates|
| port activation <br> post-tests | Activate node where an output port_id name does not correctly reference a ImageOperation output_parameter dictionary key | ActivationError | node activates|
| Data flow through | Create node with ImageOperation that passes through same image<br>Input image at relevant input Port input<br>Check output port output. |Output port output has exepcted dtype, shape, pixel_array and image_map | Output port has unexpected values| 
| Data flow through | Create node with ImageOperation that passes through same parameter<br>Input parameter at relevant input Port input<br>Check output port output. |Output port output has exepcted dtype, shape and value | Output port has unexpected values| 
| port activation <br> post-tests | ~~Activate node where an ImageOperation output_image does not contain pixel_array or mapping~~ | ActivationError | node activates|
| port activation <br> post-tests | ~~Activate node where an ImageOperation output_parameter does not contain value ~~| ActivationError| node activates|
* final two unit tests removed because this situation raises an error in ImageOperation which will result in it failing at the import stage

## 9.5 WorkFlow Class

|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|init | Pass arguement thats not mageOperationDirectory to WorkFlow | TypeError: expected ImageOperationDirectory class on WorkFlow instantiation|

### 9.5.1 Node functions

|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|add_node| call add_node with arguement that's not a valid ImageOperation | Logged TypeError: new node requires ImageOperation class  |
|add_node| call add_node(image_operation) function where dictionary key already exists | Logged ValueError: new node key already in nodes dictionary  |
|add_node| call add_node with proper parameters   | node added to nodes dictionary     |
|add_node| call add_node twice with proper parameters   | nodes added to nodes dictionary with unique keys   |
|delete_node | call delete_node with an invalid key    | Logged ValueError: id not in node list   |
|delete_node | call delete_node with proper parameters   | node deleted from nodes dictionary   |
|delete_node | call delete_node with proper parameters   | associated connections removed from connection dictionary |
|edit_node | pass in wrong data type, not string| Logs TypeError: edit_node requires input of Node class, or nodes dictionary key|
|edit_node | call edit_node with invalid input - string not nodes key | Logs ValueError: for string inputs, edit_node expects a node dictionary key|
|edit_node | call edit_node with invalid input - values not dict | Logs ValueError: expect values as dictionary|
|edit_node | call edit_node with invalid input - values dict with invalid key | Logs ValueError: values key not valid port_id|
|edit_node | call edit_node with invalid input - values value incompatible | Logs ValueError: value not of compatible type|
|edit_node | call edit_node with valid input | sets own "needs_update" flag to True |
|edit_node | call edit_node with valid input | sets all downstream "needs_update" flags to True |

### 9.5.2 Connection Functions

|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|add_connection |  call add_connection where source is not a port    | Logged TypeError: expected source_port as Port    |
|add_connection |  call add_connection where target is not a port    | Logged TypeError: expected target_port as Port    |
|add_connection | check add_connection with proper arguements and graph structure creates a connection| Connection created |
|type_checks | call add_connection where a connection would fail type checks | ConnectionError: connection not created (failed at type checks):invalid port data types |
|type_checks | call add_connection where a connection fails type checks but can be converted with warning |Connection created<br> Logs warning: for connection between '{source_port.port_id}' and '{target_port.port_id}', data of type {source_port.metadata.dtype} converted to {target_port.metadata.dtype} <br> sets connection.convert to relevant DataType|
|type_checks |call add_connection where a connection fails type checks but can be converted without warning |Connection created<br> connection.convert set to relevant DataType|
|shape_checks|call add_connection where a connection would fail shape checks(invalid shape (eg needs flattened image but has z != 1)) |
|shape_checks|call add_connection where a connection would pass shape checks but require transposition|Connection created<br> connection.transpose set to relevant value|
|structure_checks|call add_connection where a connection would fail structure checks - connecting port to itself | Log ConnectionError: connection not created (failed at structure checks):invalid connection: source port is target port    |
|structure_checks| call add_connection where a connection would fail structure checks - connecting input to input/output to output |Log ConnectionError: connection not created (failed at structure checks):invalid connection: source port is an input |
| structure_checks| call add_connection where a connection would fail structure checks -connecting to input which already has connections | Log ConnectionError: invalid connection: target port already has an input connection|
| structure_checks | call add_connection where a connection would fail structure checks - would result in loop | Log ConnectionError: invalid connection: connection results in a loop |
|delete_connection | call delete_connection with an invalid key | ValueError: id not in node list |
|delete_connection | call delete_connection with proper arguements | Connection deleted |


### 9.5.3 remove function
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|dictionary key checks| send in node/connection values that are not in relevant dictionary | returns True and removes valid values |
|node deletion checks|send in list of valid nodes to delete | check they're deleted
|connection deletetion checks| send in list of valid connections to delete| succesffuly deleted|
|combined deletion check|send in lists of nodes and connectsions to delete | sucesfully deleted|
### 9.5.3 Graph topography functions
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|get_next_nodes| call get_next_nodes from node with Node class input | get list of next nodes |
|get_next_nodes| call get_next_nodes from node with nodes key string input | get list of next nodes |
|get_next_nodes| call get_next_nodes from node with Connection class input | get list of next nodes |
|get_next_nodes| call get_next_nodes from node with connections key string input | get list of next nodes |
|get_next_nodes| call get_next_nodes from node with Port class input | get list of next nodes |
|get_next_nodes| call get_next_nodes with non-string/Node/Connection/Port object | TypeError: get_next_nodes requires input of Port, Node or Connection class |
|get_next_nodes| call get_next_nodes with string that is not nodes or connections dictionary key | ValueError: for string inputs, get_next_nodes expects a nodes or connections dictionary key |
|get_next_nodes| call get_next_nodes with Node that is not nodes dictionary value | ValueError: for Node inputs, get_next_nodes expects value from nodes dictionary |
|get_next_nodes| call get_next_nodes with Connection that is not connections dictionary value | ValueError: for Connection inputs, get_next_nodes expects value from connections dictionary |
|get_next_nodes| call get_next_nodes with Port that is not in a Node that is a nodes dictionary value | ValueError: for Port inputs, get_next_nodes expects Port to me part of Node from nodes dictionary |
|get_next_nodes| call get_next_node from input port | ValueError: get_next_nodes requires output port, not input port|
|get_previous_nodes| call get_previous_nodes from node with Node class input | get list of previous nodes |
|get_previous_nodes| call get_previous_nodes from node with no previous nodes | get empty list |
|get_previous_nodes| call get_previous_nodes from node with nodes key string input | get list of previous nodes |
|get_previous_nodes| call get_previous_nodes from node with Connection class input | get list of previous nodes |
|get_previous_nodes| call get_previous_nodes from node with connections key string input | get list of previous nodes |
|get_previous_nodes| call get_previous_nodes from node with Port class input | get list of previous nodes |
|get_previous_nodes| call get_previous_nodes from node with port id string input | ValueError: for string inputs, get_previous_nodes expects a nodes or connections dictionary key |
|get_previous_nodes| call get_previous_nodes with non-string/Node/Connection/Port object | TypeError: get_previous_nodes requires input of Port, Node or Connection class |
|get_previous_nodes| call get_previous_nodes with string that is not nodes or connections dictionary key | ValueError: for string inputs, get_previous_nodes expects a nodes or connections dictionary key |
|get_previous_nodes| call get_previous_nodes with Node that is not nodes dictionary value | ValueError: for Node inputs, get_previous_nodes expects value from nodes dictionary |
|get_previous_nodes| call get_previous_nodes with Connection that is not connections dictionary value | ValueError: for Connection inputs, get_previous_nodes expects value from connections dictionary |
|get_previous_nodes| call get_previous_nodes with Port that is not in a Node that is a nodes dictionary value | ValueError: for Port inputs, get_previous_nodes expects Port to me part of Node from nodes dictionary |
|get_previous_nodes| call get_previous_nodes with output port | ValueError: get_previous_nodes requires input port, not output port|
|get_downstream_nodes | call get_downstream_nodes with invalid input - not Node or string | Logs TypeError: get_downstream_nodes requires input of Node class, or nodes dictionary key|
|get_downstream_nodes | call get_downstream_nodes with invalid input - string not nodes key | Logs ValueError: for string inputs, get_downstream_nodes expects a node dictionary key|
|get_downstream_nodes | call get_downstream_nodes with invalid input - Node not nodes value | Logs ValueError: for node inputs, get_downstream_nodes expects value from nodes dictionary|
|get_downstream_nodes | call get_downstream_nodes with valid Node | gives list of all downstream nodes |
|get_downstream_nodes | call get_downstream_nodes with valid nodes dictionary key | gives list of all downstream nodes |
|get_graph_map | call get_graph_map with invalid input - not Node or string | Logs TypeError: get_graph_map requires input of Node class, or nodes dictionary key|
|get_graph_map | call get_graph_map with invalid input - string not nodes key | Logs ValueError: for string inputs, get_graph_map expects a node dictionary key|
|get_graph_map | call get_graph_map with invalid input - Node not nodes value | Logs ValueError: for node inputs, get_graph_map expects value from nodes dictionary|

### 9.5.5 update_graph Function
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|start_node_list | Set io_image_operation.start_nodes | start_node_list properly updates|
|start_node_list | Set io_image_operation.start_nodes to empty list | log GraphError: cannot update graph without defined start nodes|
|get_node_list | Remove start_node from nodes dictionary before calling update_graph | GraphError: error generating graph map for start node|
|node input_port check | Node in graph with 1 input port connected and ready, 1 not connected | Node not activated |
|node ready_state check | Node in graph with where all ports connected but not all previous nodes is_ready flagged as True | Node not activated |
|node needs_update check | Node in graph with where all ports connected and ready but needs_update set to False| Node not activated |
|data check| nodes set to is_ready but no data at source_port | 
|data transposition | Set transpose attribute for incoming connection to an improper value| log GraphError: error transferring data data for node {}, error transposing data for port{} <br> Node not activated |
|data shape| check improper image shape caught - send data shape c = 4 to port that requires c=1|log: incorrect image shape for... <br>Node not activated |
|data conversion | Set convert attribute for incoming connection to an improper value| log GraphError: error transferring data data for node {}, error converting data for port{} <br> Node not activated |

### 9.5.6 Full WorkFlow
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|update_graph | create graph with single source. create nodes to select single channel then parallel routes. One z-projecting the image and calcuating a triangle threshold, the other taking the threshold and applying it to all z-slices, then saving output image | all nodes run<br> no errors <br> output image as expected |


## 9.6 Hardcoded ImageOperations
### 9.6.1 LoadImage
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|import image|non-tif path|ImportError: loading of non .tif files not currently implemented|
|import image|invalid path|ImportError: failed to import image from tiff file|
|type conversion|try to import 16bit tif|ImportError: failed to convert imported image into defined dtype|
|shape checking|import with shape parameter which doesn't match number of dimensions in image|ValueError:number of dimensions in image pixel array {(len(imported_image.size))} does not match expected shape {shape}|
|shape checking|import with shape with unexpected dimension identifiers|ValueError: when loading image, shape includes unexpected dimension identifier|
|shape checking|import with shape with duplicate dimension idenfitiers|ValueError: when loading image, shape includes duplicated dimension identifier
|shape checking|import image with less than 4 dimensions|output image has 4 dimensions with missing dimensions as size 1|
|shape checking|import image with dimensions not in order CZYX| output image has dimensions in order CZYX|
|output image|import image that should work|output image matches image expectations|

### 9.6.2 SaveImage
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|check path |Non-tif save path| ExportError: saving of non .tif files not currently implemented|
|check path |invalid save path| ExportError: failed saving image|
|save image|try to save valid image to valid path|image saved as expected|

## 9.7 Backend/Frontend functions
### 9.7.1 import_lut
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|test for png   | import non-png file | logged: lut file not imported as not .png <br> file not imported |
|test valid png  | import non-png file with png extension | logged: lut file could not be opened<br> file not imported |
|test png mode  | import png not as RGB | logged: lut file not 8-bit RGB image <br> file not imported |
|test png size   | import 1 x 128 pixel png | logged: discarded as not correct shape <br> file not imported |
|import_lut  | imports expected number of luts correctly | expected number of luts imported |

### 9.7.2 create_image
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|check input image  | send in non np.ndarray| TypeError: expected input_image as np.ndarray |
|check input image  | send in np.ndarray not of np.uint8| TypeError: expected input_image as np.ndarray of np.uint8 |
|check luts | send in luts not as dictionary| TypeError: expected luts as dictionary |
|check luts | send in luts with non-integer key| TypeError: expected luts keys as integers |
|check luts | send in luts with key that doesn't match channel| ValueError: luts dictionary contains out of range key |
|check luts | send in luts with non-dictionary value| TypeError: expected luts values as np.ndarray |
|check luts | send in luts with value that isn't of correct shape| ValueError: expected luts values as np.ndarray of shape (256,3)|
|check centres| send in centre_y not as integer | TypeError: expected centre_y as integer|
|check centres| send in centre_y less than 0 or higher than image size | ValueError: centre_y out of range for image sizer|
|check centres| send in centre_x not as integer | TypeError: expected centre_x as integer|
|check centres| send in centre_x less than 0 or higher than image size | ValueError: centre_x out of range for image sizer|
|check zoom| send in zoom not as float | TypeError: expected zoom as float|
|check zoom| send in zoom less than zoom_min | ValueError: zoom less than minimum allowed value|
|check zoom| send in zoom greater than zoom_max | ValueError: zoom greater than maximum allowed value|
|check z|send in z not as integer| TypeError: expected z as integer|
|check z|send in z outside image z dimension size| ValueError: z outside image dimensions|
|create_image| send in correct parameters | output image as expected |

### 9.7.3 create_frontend_node_description
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
| check input | send in input not as image_operation | TypeError: expected image_operation type|
|test output| send in corect input | output as expected|
|test output| send in input where a dictionary key is not JSON serialisable | ValueError |

### 9.7.4 main.py
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|get_operations|test normal function | status_code = 200 <br> response is a dictionary <br> dictionary has right length <br> dictionary contains all ImageOperations|
|get_types| test normal function |status_code = 200 <br> response is a dictionary <br> dictionary has right length <br> dictionary contains all type policies|
|get_new_node|present valid node|status_code = 200 <br> returned status is completed <br> node created|
|get_new_node|present invalid node|status_code = 200 <br> returned status is failed <br> node not created|
|get_add_connection|present valid connection|status_code = 200 <br> returned status is completed <br> connection created|
|get_add_connection|present invalid connection|status_code = 200 <br> returned status is failed <br> connection not created|
|get_remove|present single valid node|status_code = 200 <br> returned status is completed <br> node removed|
|get_remove|present multiple valid nodes|status_code = 200 <br> returned status is completed <br> nodes removed|
|get_remove|present single valid connection|status_code = 200 <br> returned status is completed <br> connection removed|
|get_remove|present multiple valid connections|status_code = 200 <br> returned status is completed <br> connections removed|
|get_remove|present combination of nodes and connection|status_code = 200 <br> returned status is completed <br> everything removed|
|get_remove*|present non existent node|status_code = 200 <br> returned status is completed|
|get_remove*|present non existent connection|status_code = 200 <br> returned status is completed|
|get_set_params|present valid change|status_code = 200 <br> returned status is completed<br> parameter correctly changed|
|get_set_params|present invalid change - incorrect node|status_code = 200 <br> returned status is failed|
|get_set_params|present invalid change - incorrect port|status_code = 200 <br> returned status is failed|
|get_set_params|present invalid change - incorrect value|status_code = 200 <br> returned status is failed|
|get_image|present valid node and port|status_code = 200 <br> returned status is completed<br>Returns correct values<br>returns correct image|
|get_image|present canvas_id which is key in locked_canvas_map|status_code = 200 <br> returned status is completed <br> returns correct image|
|get_image**|present valid invalid node|status_code = 200 <br> returned status is completed<br>Returns default values<br>returns blank image|
|get_image**|present valid invalid port|status_code = 200 <br> returned status is completed<br>Returns default values<br>returns blank image|
|get_image**|present valid invalid value|status_code = 200 <br> returned status is failed|
|get_image**|present valid invalid type|status_code = 200 <br> returned status is failed|
|get_lock_image|pass valid node, port and canvas_id to lock|locked data and metadata saved to dictionary|
|get_lock_image|pass valid node, port and canvas_id to unlock|locked data and metadata deleted from dictionary|
|get_lock_image|pass invalid node|return status failed|
|get_lock_image|pass invalid port|return status failed|
|get_lock_image|pass no node|return status failed|
|get_lock_image|pass no port|return status failed|
*Note that remove returns completed if the item is not present in the workflow dictionaries after function run - for invalid node or connection keys, it will always return completed
**For now, behaviour here is to return a blank image for incorrect port/node (to return a blank image on window instantiation) but an error in other cases. This may change.

## 9.8 Frontend
### 9.8.1 graph_canvas.dart
#### 9.8.1.1 CustomNodeEditorController
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|add_nodes |add node with "completed" response|node added to graph|
|add_nodes |notifiers warning dialogue if API returns that node has a user alert|errorController notifier updated|
|add_nodes |add node sends warning when ImageOperation has an alert|warning sent to frontend|
|add_nodes |add node with "failed" response|node added to graph then removed|
|add_nodes |add node with no response|node added to graph then removed|
|add_connections |add connection with "completed" response|connection added to graph|
|add_connections |add connection with "failed" response|connection added to graph then removed|
|add_connections |add connection with no response|connection added to graph then removed|
|set_params |change parameter with "completed" response|parameter changed|
|set_params |change parameter with "failed" response|parameter changed then changed back|
|set_params |change parameter with no proper response|parameter changed then changed back|
|remove |remove single node with "completed" response|node removed|
|remove |remove multiple nodes with "completed" response|node removed|
|remove |remove single edge with "completed" response|edge removed|
|remove |remove multiple edges with "completed" response|edge removed|
|remove |remove combination of nodes and edges with "completed" response|elements removed|
|remove |remove single node with "failed" response|node removed then returned and pops errorController|
|remove |remove multiple nodes with "failed" response|nodes removed then returned and pops errorController|
|remove |remove single edge with "failed" response|edge removed then returned and pops errorController|
|remove |remove multiple edges with "failed" response|edges removed then returned and pops errorController|
|remove |remove combination of nodes and edges with "failed" response|elements removed then returned and pops errorController|
|remove |remove single node with no proper response|node removed then returned and pops errorController|
|remove |remove multiple nodes with no proper response|nodes removed then returned and pops errorController|
|remove |remove single edge with no proper response|edge removed then returned and pops errorController|
|remove |remove multiple edges with no proper response|edges removed then returned and pops errorController|
|remove |remove combination of nodes and edges with no proper response|elements removed then returned and pops errorController|
|undo/redo*|undo/redo addNode|Node removed then returned|
|undo/redo*|undo/redo addConnection|Connection removed then returned|
|undo/redo*|undo/redo setParams|Parameter changed undone then redone|
|undo/redo*|undo/redo remove|Items returned then removed|
*undo/redo uses existing onNodeNode, onConnectionAdd, onSetParams and onRemove functions. These have been already been tested for proper behaviour on failure of API/connection so are not tested again here.

#### 9.8.1.2 WorkflowCanvas class
|Component  | Test  |
|:--        |:--    |
|WorkflowCanvas | NodeCanvas and NodePalette render as expected|
|WorkflowCanvas | Using context menu to send a node output to a ImageStateController notifier works as expected|

### 9.8.2 image_canvas.dart
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|getImageData|Call getImageData with succesful response from API| returns expected data|
|getImageData|Call getImageData with failed response from API| returns error|
|getImageData|Call getImageData with failed connection| returns error|
|onLockImage|Call onLockImage with succesful response from API| returns expected data|
|onLockImage|Call onLockImage with failed response from API| reverts isLocked and pops errorController|
|onLockImage|Call onLockImage with failed connection| reverts isLocked and pops errorController|
### 9.8.2.2 ImageCanvas Widget
|Component  | Test  |
|:--        |:--    |
|ImageCanvas|Widget is not shown until image data returned|
|ImageCanvas|Widget is shown once image data returned|
|ImageCanvas|Widget reacts as expected to changing Z-slice through slider|

## 9.9 Smoke test
This tests a series of actions while API and frontend are connected. After each action, checks for AlertDialogs titled error signifying problems:
* Drags Load Image node to canvas
* Drags Select Channel node to canvas
* Drags connection between nodes
* Sets Load Image to left canvas
* Sets Select Channel to right canvas
* Changes Parameter for Select Channel
* Locks left canvas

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



