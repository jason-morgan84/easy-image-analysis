# Testing
Details of complete Backend and frontend unit testing.

# 1. Backend

## 1.1 – Backend Foundation Classes
### 1.1.1 DataType
**BaseType**
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|Min/Max bounds | Enter value above max_value | Value Error | Value accepted |
|Min/Max bounds | Enter value below min_value | Value Error | Value accepted |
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

### 1.1.2 Shape
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|init|Instantiate class with missing attribute|AttributeError: "Shape class instantiated with missing argument" | No error|
|init|Instantiate class with unexpected attribute|AttributeError: "Shape class instantiated with unexpected arguement" | No error|
|Type constraints	|Insert non integer data	|Type Error	| Type converted to correct type<br>Wrong type ignored|
|Immutability|Input values based on variable then change variable |Values in DataType do not change|Values change|
|Itterability|Test iteration|Iteration returns correct values|Iteration returns incorrect values|
|get_item|Test getting items using either index or dimension string| returns correct values|Returns incorrect values|
|set_item|Test setting items using either index or dimension string| Sets correct values|Sets incorrect values|

### 1.1.3 Tranpose Function
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|tranpose | send in non nparray 'value' | TypeError: expected value as np.array|
|tranpose | send in non new_shape not as Shape class | TypeError: expected new_shape as Shape class|
|tranpose | send in non new_shape with inproper value (less than 0, greater than Shape.max_image_dimensions)| ValueError: new_shape shape dimensions out of range |
|tranpose | Send in valid new_shape and value| output with expected shape |

## 1.2 – Metadata Classes

### 1.2.1 ImageMetadata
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
|transpose|transpose test image | resulting image pixel array has expected Shape | resulting image pixel array has incorrect shape |

### 1.2.2 ParameterMetadata
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |  
|Type constraints|	Input data type DataPolicy.format not "value" or "dataframe"|	Type Error: expected ParameterMetadata dtype from DataType.types	|
|is_input| give non boolean is_input value | Type error: user_input flag expected to be boolean |
|ui_element| test user_input true without user_interface element| Value error: defined UI element required where user_input flag is True |
|ui_element_options| test user_input true without user_interface_optoins default value| Value error: ui_element_options missing 'default' dictionary item for user_input |
|ui_element_options| test user_input true without incompatible user_interface_optoins default value| Value error: ui_element_options default value of incompatible type |

## 1.3 - generate_test_data.py

### 1.3.1 sample_data()

|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                |  
|dtype checks | Input value of non DataType type    |Type error |Value accepted| 
|shape checks | Shape passed, but not as np.array, tuple or list   |Type error |Value accepted| 
|shape checks | Shape passed, but not as array of integers   |Type error |Value accepted| 
|type checks| Input value of DataType type | Output of expected type | Output of different type|
|shape checks | For array dtype, does output have expected shape with randomized values | Shape matches shape arguement | shape doesn't match shape arguement|
|shape checks | For array dtype, does output have expected shape with 0 values | Shape matches shape arguement | shape doesn't match shape arguement|
|value constraint check | For array dtype with min, max values, do random values conform to min and max | values conform | values out of range/value error from underlying type |
|output type checks| Check that output types match expecations for numpy = True and numpy = False | Correct outout types | incorrect output types |

## 1.3.2 - generate_test_data

|Component  | Test  | Expected Outcome  |
|:--        |:--    |:--                |
|generate images|Function requiring sample 8-bit int image|Image loaded<br>Image has expected shape|
|generate images|Function requiring sample 8-bit float image|Image loaded<br>Image has expected shape|
|generate images|Function requiring sample binary image|Image loaded<br>Image has expected shape|
|generate images|Function requiring sample segmented image|Image loaded<br>Image has expected shape|
|generate images|Function requiring transposition|Image loaded<br>Image has expected shape|
|generate parameters|Function with DataFrame parameter and test_data|test_data used as expected|
|generate parameters|Function with Value parameter and test_data|test_data used as expected|
|generate parameters|Function with DataFrame parameter and no test_data|TypeError - random data could not be created for parameter|
|generate parameters|Function with Value parameter and user_input|Default parameter created as expected|
|generate parameters|Function with Value parameter and no user_input|Randomised parameter created as expected|



## 1.4 – Backend Excecution Classes

### 1.4.1 data_checks.py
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

### 1.4.2 ImageOperation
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
|run_code|run_code with no output metadata|RuntimeError: no defined outputs present for ImageOperation| No error given |
|run_code|run_code with existing output data and check it changes|Output changes|Output doesn't change |
|run_code|Code provided creates an error|RuntimeError: error executing operation |No error passed on|
|run_code|Code provided doesn't create an output|Runtime error: operation did not generate an output|No error passed|
|run_code|Code provided changes inputs|Runtime error: operation altered input values|No error passed|
|run_code|Code provided returns an image with type that doesn't match metadata|TypeError:dictionary value of incorrect type| No error given |
|run_code|Code provided returns an image with shape that doesn't match metadata|ValueError:image shape does not match metadata| No error given |
|run_code|Code provided returns an parameter with array type that doesn't match metadata|TypeError:dictionary value of incorrect type| No error given |


### 1.4.3 ImageOperationDirectory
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

## 1.5 Graph Element Classes

### 1.5.1 Port Class
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                | 
|port_id setter |create port without port_id | ValueError: "port_id required for port instantiation" | No error|
|node_id setter |create port without node_id | ValueError: "node_id required for port instantiation" | No error|
|is_input setter |create port without is_input | ValueError: "is_input flag not set for port" | No error|
|is_input setter |create port where is_input not boolean| TypeError: "is_input flag expected boolean" | No error|
|metadata setter | Pass in value that is not ImageMetadata or ParameterMetadata class | TypeError: "meta data expected as ImageMetadata or ParameterMetadata class" |No error|
| data setter | For scalar data, pass in data that is not of type metadata.dtype.numpy | TypeError: data passed to port with unexpected dtype; for port {self.port_id} expected {self.metadata.dtype}|No error|
| data setter | For image data, pass in data that is not of type np.ndarray | TypeError: data passed to port with unexpected dtype; for port {self.port_id} expected np.ndarray | No Error|
| data setter | For image data, pass in data that is not a ndarray of type metadata.dtype | TypeError: data passed to port with unexpected dtype; for port {self.port_id} expected {self.metadata.dtype.numpy}| No error|
| data setter | For image data, pass in a Shape arguement that is not present in Shape.dimensions* | AttributeError: dimension present in Shape.dimensions that is not a Shape arguement | No error|
| data setter | For image data, pass in data that doesn't match metadata.image_shape_constraints and metadata.image_map | ValueError: image_type passed to port with incorrect shape | No error|
| data setter | Pass in data where metadata.dtype does not define dtype from DataTypes** | TypeError: port MetaData defines unexpected dtype| No error|
* this error should be impossible to generate given current structure of Shape, it will give an error from Shape class instead. Leave in case of future changes to Shape class
** This error should also be impossible to generate given current structure of Metadata classes, wil give an error from ImageMetadata or ParameterMetadata instead.

### 1.5.2 Connection Class
|Component  | Test  | Expected Outcome  | Undesired Outcome |
|:--        |:--    |:--                |:--                | 
| source_port     |source_port not Port class|Type error|source_port accepted|
| target_port |target_port not Port class|Type error|target_port accepted|

### 1.5.2 Node Class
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
| port activation <br> pre-tests | Activate node where an image input port does not contain data or mapping | ActivationError | node activates|
| port activation <br> pre-tests | Activate node where a parameter input port does not contain value | ActivationError | node activates|
| port activation <br> post-tests | Activate node where an output port_id is in an incorrect format (not type.name) | ActivationError | node activates|
| port activation <br> post-tests | Activate node where an output port_id name does not correctly reference a ImageOperation output_image dictionary key | ActivationError | node activates|
| port activation <br> post-tests | Activate node where an output port_id name does not correctly reference a ImageOperation output_parameter dictionary key | ActivationError | node activates|
| Data flow through | Create node with ImageOperation that passes through same image<br>Input image at relevant input Port input<br>Check output port output. |Output port output has exepcted metadata and data | Output port has unexpected values| 
| Data flow through | Create node with ImageOperation that passes through same parameter<br>Input parameter at relevant input Port input<br>Check output port output. |Output port output has exepcted dtype, shape and value | Output port has unexpected values| 
| port activation <br> post-tests | ~~Activate node where an ImageOperation output_image does not contain pixel_array or mapping~~ | ActivationError | node activates|
| port activation <br> post-tests | ~~Activate node where an ImageOperation output_parameter does not contain value ~~| ActivationError| node activates|
* final two unit tests removed because this situation raises an error in ImageOperation which will result in it failing at the import stage

## 1.6 WorkFlow Class

|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|init | Pass arguement thats not mageOperationDirectory to WorkFlow | TypeError: expected ImageOperationDirectory class on WorkFlow instantiation|

### 1.5.1 Node functions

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

### 1.5.2 Connection Functions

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


### 1.5.3 remove function
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|dictionary key checks| send in node/connection values that are not in relevant dictionary | returns True and removes valid values |
|node deletion checks|send in list of valid nodes to delete | check they're deleted
|connection deletetion checks| send in list of valid connections to delete| succesffuly deleted|
|combined deletion check|send in lists of nodes and connectsions to delete | sucesfully deleted|
### 1.5.3 Graph topography functions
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

### 1.5.5 update_graph Function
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

### 1.5.6 Full WorkFlow
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|update_graph | create graph with single source. create nodes to select single channel then parallel routes. One z-projecting the image and calcuating a triangle threshold, the other taking the threshold and applying it to all z-slices, then saving output image | all nodes run<br> no errors <br> output image as expected |


## 1.7 Hardcoded ImageOperations
### 1.7.1 LoadImage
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

### 1.7.2 SaveImage
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|check path |Non-tif save path| ExportError: saving of non .tif files not currently implemented|
|check path |invalid save path| ExportError: failed saving image|
|save image|try to save valid image to valid path|image saved as expected|

### 1.7.3 SaveData
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|check path |Non-csv/txt save path| ValueError: data must be saved as a '.csv' or '.txt'|
|check path |invalid save path| ExportError: failed saving image|
|save data|try to save valid data to valid path|data saved as expected|

## 1.8 Backend/Frontend functions
### 1.8.1 import_lut
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|test for png   | import non-png file | logged: lut file not imported as not .png <br> file not imported |
|test valid png  | import non-png file with png extension | logged: lut file could not be opened<br> file not imported |
|test png mode  | import png not as RGB | logged: lut file not 8-bit RGB image <br> file not imported |
|test png size   | import 1 x 128 pixel png | logged: discarded as not correct shape <br> file not imported |
|import_lut  | imports expected number of luts correctly | expected number of luts imported |

### 1.8.2 create_image
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|check input image  | send in non np.ndarray| TypeError: expected input_image as np.ndarray |
|check input image  | send in np.ndarray not of np.uint8| TypeError: expected input_image as np.ndarray of np.uint8 |
|check luts | send in luts not as dictionary or string | TypeError: expected luts as dictionary or string|
|check luts | send in luts as dictionarywith non-integer key| TypeError: expected luts keys as integers |
|check luts | send in luts as dictionarywith key that doesn't match channel| ValueError: luts dictionary contains out of range key |
|check luts | send in luts as dictionary with value that isn't a loaded lut key| TypeError: expected luts values as LUT id |
|check luts | send in luts as string that isn't a loaded lut key| ValueError: expected luts_input as LUT id|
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
|overlay|send in overlay with incompatible type| get error but image still created|
|overlay|send in overlay with non-matching size| get error but image still created|
|overlay|send in overlay with incorrect LUT| get error but image still created|


### 1.8.3 create_frontend_node_description
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
| check input | send in input not as image_operation | TypeError: expected image_operation type|
|test output| send in corect input | output as expected|
|test output| send in input where a dictionary key is not JSON serialisable | ValueError |

### 1.8.4 main.py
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
|get_image|present invalid node|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_image|present invalid port|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_image|present invalid value|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_image|present invalid type|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_image|send in overlay with non-segmented data| get error but image still created|
|get_image|send in overlay without node_id or port_id| get error but image still created|
|get_image|send in overlay where create_image has error with overlay| get error but image still created|
|get_image|send in overlay where overlay is fine but image is not| get error and no image|
|get_data|present missing node|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_data|present missing port|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_data|present invalid node (wrong id)|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_data|present invalid port (wrong id)|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_data|present invalid node/port(no data output)|status_code = 200 <br> returned status is failed<br>Returns errors|
|get_data|present valid data with output described by Table DataPolicy|status_code = 200 <br> returned status is completed<br>Returns data|
|get_data|present valid data with output described by value DataPolicy|status_code = 200 <br> returned status is completed<br>Returns data|
|get_lock_image|pass valid node, port and canvas_id to lock|locked data and metadata saved to dictionary|
|get_lock_image|pass valid node, port, canvas_id and overlay to lock|locked data and overlay data and metadata saved to dictionary|
|get_lock_image|pass valid node, port and canvas_id to unlock|locked data and metadata deleted from dictionary|
|get_lock_image|pass invalid node_id|return status failed<br>unrecognised node_id in error|
|get_lock_image|pass invalid port_id|return status failed<br>unrecognised node_id in error|
|get_lock_image|pass no node_id|return status failed<br>missing node_id in error|
|get_lock_image|pass no port_id|return status failed<br>missing port_id in error|
|get_lock_image|pass invalid overlay_node_id|return status failed<br>unrecognised overlay_node_id in error|
|get_lock_image|pass invalid overlay_port_id|return status failed<br>unrecognised overlay_port_id in error|
|get_lock_image|pass no overlay_node_id|return status failed<br>missing overlay_node_id in error|
|get_lock_image|pass no overlay_port_id|return status failed<br>missing overlay_port_id in error|
|update_graph|run normally with a graph that will generate errors| check errors are pushed to error_queue|
|stream_errors|run update_graph with a graph that will generate errors| errors are received with correct format/payload|
|get_clear|request clear normally|graph is cleared|
|get_clear|request clear with force_failure|graph is returned to snapshot|
|get_load|request load normally|graph is loaded|
|get_load|request load with force_failure|graph is returned to snapshot|

*Note that remove returns completed if the item is not present in the workflow dictionaries after function run - for invalid node or connection keys, it will always return completed


# 2. Frontend

## 2.1 graph_canvas.dart
### 2.1.1 getTypeList
|Component  | Test  |
|:--        |:--    |
|getTypeList|getTypeList returns expected values|
|getTypeList|getTypeList returns exception on connection failure|

### 2.1.2 getNodeDefinitionsList
|Component  | Test  |
|:--        |:--    |
|getNodeDefinitionsList|getNodeDefinitionsList returns expected values|
|getNodeDefinitionsList|getNodeDefinitionsList returns exception on connection failure|

### 2.1.3 CustomNodeEditorController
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
|onClear|Call onClear with completed status from API| graph cleared|
|onClear|Call onClear with failed status from API| graph not cleared|
|onLoad|Call onLoad with completed status from API| graph loaded|
|onLoad|Call onLoad with failed status from API| graph not loaded|
*undo/redo uses existing onNodeNode, onConnectionAdd, onSetParams and onRemove functions. These have been already been tested for proper behaviour on failure of API/connection so are not tested again here.

#### 1.8.1.2 WorkflowCanvas Widget
|Component  | Test  |
|:--        |:--    |
|WorkflowCanvas | NodeCanvas and NodePalette render as expected|
|WorkflowCanvas | Using context menu to send a node output to a ImageStateController notifier works as expected|

## 2.2 image_canvas.dart
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|getImageData|Call getImageData with succesful response from API| returns expected data|
|getImageData|Call getImageData with failed response from API| returns error|
|getImageData|Call getImageData with failed connection| returns error|
|onLockImage|Call onLockImage with succesful response from API| returns expected data|
|onLockImage|Call onLockImage with failed response from API| reverts isLocked and pops errorController|
|onLockImage|Call onLockImage with failed connection| reverts isLocked and pops errorController|

### 2.2.1 ImageCanvas Widget
|Component  | Test  |
|:--        |:--    |
|ImageCanvas|Widget is not shown until image data returned|
|ImageCanvas|Widget is shown once image data returned|
|ImageCanvas|Widget is shown, along with error dialog, if overlay_failed is returned|
|ImageCanvas|Widget reacts as expected to changing Z-slice through slider|
|ImageCanvas|Widget reacts as expected to clicking 1x zoom button|
|ImageCanvas|Widget reacts as expected to clicking fit zoom button|
|ImageCanvas|Widget reacts as expected to clicking to pan|
|ImageCanvas|Widget reacts as expected to double clicking to zoom in|
|ImageCanvas|Widget reacts as expected to right clicking to zoom out|
|ImageCanvas|Widget reacts as expected to double clicking to pan and zoom in|
|ImageCanvas|Widget reacts as expected to right clicking to pan and zoom out|

## 2.3 notifiers.dart
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|errorController|send in valid, non-muted error| notifies listeners on a valid error|
|errorController|send in valid, muted error|doesn't show dialog or notify listeners when main message is muted|
|errorController|send in valid error with a muted detail| notifies listeners but doesn't included muted detail
|errorController|send in valid error with all details muted and requireDetails=True|does not show dialog or notify listeners|
|errorController|call killDialog when visible == true| sets visible to false and notifies listeners|

## 2.4 errorDialogue
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|errorDialogue|errorController has no details|show expected text with no details|
|errorDialogue|errorController has details|show expected text with details<br>details expands correctly when clicked|
|errorDialogue|click ok|errorController.visible becomes false|

## 2.5 DataDialogue
|Component  | Test  |
|:--        |:--    |
|getDataData|getDataData returns expected values for Table data|
|getDataData|getDataData shows error dialogue when API fails to return data|
|getDataData|getDataData shows error dialogue when API fails to return data|
|getDataData|getImageData shows error dialogue when connection fails|
|DataWindowContent|Check widget works correctly with sample data|
## 2.6 myHomePage
|Component  | Test  | Expected Outcome  | 
|:--        |:--    |:--                |
|_errorService|push error to ErrorListenerService|check errorDialogue shown|

## 2.7 Smoke test

**test basic functionality with active API and frontend**
This tests a series of actions while API and frontend are connected. After each action, checks for AlertDialogs titled error signifying problems:
* Drags Load Image node to canvas
* Drags Select Channel node to canvas
* Drags connection between nodes
* Sets Load Image to left canvas
* Sets Select Channel to right canvas
* Changes Parameter for Select Channel
* Locks left canvas

**test error dialogue is shown on error**
Tests a series of actions to ensure ErrorDialogue is shown as expected
* sets errorController.muted_messages to []
* Drags Select Channel node to canvas
* checks for ErrorDialogue
* clicks ok
* checks for no ErrorDialogue