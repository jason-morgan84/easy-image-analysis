# Historical Specification Changelog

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