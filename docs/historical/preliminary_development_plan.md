# Development Plan

Preliminary development plan. Now superseded by github project: https://github.com/users/jason-morgan84/projects/2/views/1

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