from core.image_operation_directory import ImageOperationDirectory
from core.image_operation import ImageOperation
from core.node import Node
from core.error_handling import ConnectionError, log, warn, GraphError, ShapeError
from core.shape import Shape, transpose
from core.metadata import ImageMetadata
from core.constants import DataPolicy
from core.port import Port
from core.connection import Connection
import core.io_image_operations

class WorkFlow:
    def __init__(self, logger, image_operation_directory):
        self.image_operation_directory = image_operation_directory

        self.nodes = {}
        self.connections = {}
        
        self.max_id = 0 # highest used ID value for new nodes/connections

        self.workflow_logger = logger
    
    @property
    def image_operation_directory(self):
        return self._image_operation_directory

    @image_operation_directory.setter
    def image_operation_directory(self, directory):
        if not isinstance(directory,ImageOperationDirectory):
            raise TypeError (f"expected ImageOperationDirectory class on WorkFlow instantiation, got {type(directory)}")
        self._image_operation_directory = directory

   
    """
    add_node(ImageOperation) function adds a key/value pair to nodes dictionary where dictionary key is node.ImageOperation.UniqueID
    """
    def add_node(self, image_operation_id, id = None):
        # checks image_opeartion_id passed in is a key in image_operation_list
        if image_operation_id not in self.image_operation_directory.image_operation_list.keys():
            log(self.workflow_logger,TypeError,f"image_operation '{image_operation_id}' does not exist","WorkFlow","add_node")
        else:
            image_operation = self.image_operation_directory.image_operation_list[image_operation_id]
            # check image_operation is of ImageOperation class
            if not isinstance(image_operation,ImageOperation):
                log(self.workflow_logger,TypeError,f"add_node requires ImageOperation class, not {type(image_operation)}","WorkFlow","add_node")

            else:
                # if an id is specified, use that to create a dictionary key, else generate one
                if id:
                    new_key = id
                else:
                    new_key = ".".join(("node",image_operation.id,str(self.max_id)))
                    
                self.max_id += 1

                # if key is already in nodes dictionary, raise error
                if new_key in self.nodes.keys():
                    log(self.workflow_logger,ValueError,f"new node key already in nodes dictionary: {new_key}","WorkFlow","add_node")

                else:
                    # add node to dictionary
                    self.nodes[new_key] = Node(image_operation = image_operation,
                                            node_id = new_key)
                    return new_key

        

    """
    edit_node(id) - partial placeholder function. If a node is edited after creation, particularly by parameter changes via the UI, all downstream nodes need to 
    have needs_update flag set to true
    """
    def edit_node(self, node_id, values):

        update = True
        # checks for string input
        if not isinstance(node_id, str):
            log(self.workflow_logger,TypeError,f"edit_node requires node_id as string, not {type(node_id)}","WorkFlow","edit_node",node_id)
            update = False

        # if string is a key in self.nodes, get Node, else raise ValueError
        elif node_id not in self.nodes.keys():
            log(self.workflow_logger,TypeError,f"node_id not found as key in nodes dictionary: '{node_id}'","WorkFlow","edit_node",node_id)
            update = False

        # check values is a dictionary
        elif not isinstance(values, dict):
            log(self.workflow_logger,TypeError,f"for edit_node, expect values as dictionary of port_ids and values, not {type(node_id)}","WorkFlow","edit_node",node_id)
            update = False

        # check values keys are ports and values are of compatible type
        else:
            for key, value in values.items():
                if key not in self.nodes[node_id].input_ports.keys():
                    update = False
                    log(self.workflow_logger,TypeError,f"{self.nodes[node_id].input_ports.keys()}for edit_node, values key not valid port_id: '{key}'","WorkFlow","edit_node",f"{node_id}.{key}")
                else:
                    try:
                        self.nodes[node_id].input_ports[key].metadata.data_policy.dtype(value)
                    except Exception as E:
                        update = False
                        log(self.workflow_logger,TypeError,f"for edit_node, value not of compatible type: '{key}: {value}'","WorkFlow","edit_node",f"{node_id}.{key}")


        if update:
            # update node values based on values
            for key, value in values.items():
                try:
                    self.nodes[node_id].input_ports[key].data = self.nodes[node_id].input_ports[key].metadata.data_policy.dtype(value)
                except Exception as e:
                    log(self.workflow_logger,TypeError,f"edited node parameter failed validation: '{e}'","WorkFlow","edit_node",node_id)

            # set needs_update to True
            setattr(self.nodes[node_id], "needs_update", True)

            # get list of all donstream nodes
            downstream_list = self.get_downstream_nodes(node_id)

            # set needs_update flag for all downstream nodes to True
            for node in downstream_list:
                setattr(self.nodes[node], "needs_update", True)


    """
    delete_node(id) function deletes a given node key along with all attached connections
    """
    def delete_node(self, id):
        print(f"deleting node: {id}")

        # checks if passed id is a value nodes key
        if id not in self.nodes.keys():
            log(self.workflow_logger,ValueError,f"id for deletion not in node list: {id}","WorkFlow","delete_node",id)

        else:

            # sets downstream nodes needs_update
            for node in self.get_downstream_nodes(id):
                self.nodes[node].needs_update = True

            #checks for connections to/from removed node. Adds to connections_for_deletions list
            connections_for_deletion = []
            for key, value in self.connections.items():
                if value.source_port.node_id == id or value.target_port.node_id == id:
                    connections_for_deletion.append(key)

            # removes attached connections from dictionary
            # this is done first as deleting connections involves setting needs_update status of nodes downstream of the
            # source node, which requires that node still exists.
            for connection in connections_for_deletion:
                self.delete_connection(connection)

            # removes node from dictionary
            self.nodes.pop(id)
   

    

    """remove function removes a list of nodes and conenctions from the relevant dictionaries based on ids"""
    def remove(self, node_ids=[], connection_ids=[]):

                
        # previously, if any objects weren't present then the function returned a failure state. Changed to return a log if
        # not present, but count a success as long as the nodes aren't present at the end.
        for node in node_ids:
            self.delete_node(node)
        for connection in connection_ids:
            self.delete_connection(connection)

        # first, check node_ids are present in node dictionary and connection_ids are present in connections dictionary
        nodes_present = False
        for node in node_ids:
            if node in self.nodes.keys():
                nodes_present = True
                log(self.workflow_logger,ValueError,f"remove failed to delete node: {node}","WorkFlow","remove",id)

        connections_present = False
        for connection in connection_ids:
            if connection in self.connections.keys():
                connections_present = True
                log(self.workflow_logger,ValueError,f"remove failed to delete connection: {connection}","WorkFlow","remove",id)
        
        # if any ids are present, return false
        if nodes_present or connections_present:
            return False
        else:
            return True

    """
    add_connection(source_port, target_port) function adds a key/value pair to connections dictionary where dictionary key is connection.UniqueID
    """
    def add_connection(self, source_port, target_port, id = None):
        # checks if source_port and target_port are ports
        if not isinstance(source_port,Port):
            log(self.workflow_logger,TypeError,f"expected source_port as Port, not {type(source_port)}","WorkFlow","add_connection")
        elif not isinstance(target_port,Port):
            log(self.workflow_logger, TypeError,f"expected target_port as Port, not {type(target_port)}","WorkFlow","add_connection")

        # checks if source and target Nodes are in nodes dictionary
        elif source_port.node_id not in self.nodes.keys():
            log(self.workflow_logger, ConnectionError,f"source_node not in nodes dictionary: {source_port.node_id}","WorkFlow","add_connection",source_port.node_id)

        elif target_port.node_id not in self.nodes.keys():
            log(self.workflow_logger, ConnectionError,f"target_node not in nodes dictionary: {target_port.node_id}","WorkFlow","add_connection",target_port.node_id)
        else:
            # error checks (see workflow_error_checking.svg)
            # structure checks - are their loops? is an input pointed at an output? is there more than one input?
            try:
                self.structure_check(source_port, target_port)
            except Exception as e:
                log(self.workflow_logger, ConnectionError, f"connection not created (failed at structure checks): {e}","WorkFlow","add_connection",".".join((source_port.port_id,target_port.port_id)))
                return

            # type checks - does source metadata give a data_policy compatible with target metadata?
            try:
                conversion = self.type_check(source_port, target_port)
            except Exception as e:
                log(self.workflow_logger, ConnectionError, f"connection not created (failed at type checks): {e}","WorkFlow","add_connection",".".join((source_port.port_id,target_port.port_id)))
                return

            transpose = None
            # shape checks - does source metadat give a suitable shape for target metadata?
            try:
                transpose = self.shape_check_metadata(source_port, target_port)
            except Exception as e:
                log(self.workflow_logger, ConnectionError, f"connection not created (failed at shape checks): {e}","WorkFlow","add_connection",".".join((source_port.port_id,target_port.port_id)))
                return

            # if error checking is passed, create connection

            # create key in the form connection.ID
            new_key = ".".join(("connection",str(self.max_id))) if id == None else id
            self.max_id += 1
            # add new connection to connections dictionary
            self.connections[new_key] = Connection(connection_id = new_key,
                                                source_port = source_port,
                                                target_port = target_port,
                                                convert = conversion,
                                                transpose = transpose)

            # update downstream nodes to need update then update graph
            for node in self.get_downstream_nodes(target_port.node_id):
                self.nodes[node].needs_update = True

    """
    delete_connection(id) function deletes a key/value pair of key "id" from connections dictionary
    """
    def delete_connection(self, id):
        # checks if passed id is a value connections key
        if id not in self.connections.keys():
            log(self.workflow_logger, ValueError, f"id for deletion not in connection list: {id}", "WorkFlow", "delete_connection", id)
        else:
            # get downstream nodes
            for node in self.get_downstream_nodes(self.connections[id].source_port.node_id):
                self.nodes[node].needs_update = True
            # removes node from dictionary
            self.connections.pop(id)

    """
    Checks for add_connection.
        - structure_check checks how the connection interacts with the shape of the graph
        - type_check checks that data passed will be of compatible types
        - shape_check_metadata checks that connections have compatible image metadata
        - shape_check_data checks that actual data is compatible with next node (run during update_graph)
    """

    def structure_check(self, source_port, target_port):
        # recursive function to look for loops between nodes in graph
        def loop_check(node_to_search, node_to_find, visited_nodes):
            if node_to_search not in visited_nodes:
                visited_nodes.add(node_to_search)
                target_list = self.get_next_nodes(self.nodes[node_to_search])
                if node_to_find in target_list:
                    raise ConnectionError(f"invalid connection: connection results in a loop")
                else:
                    for node in target_list:
                        loop_check(node, node_to_find, visited_nodes)

        # is source_port and target_port the same port?
        if source_port == target_port:
            raise ConnectionError(f"invalid connection: source port is target port: '{source_port.port_id}'")
        # is source_port an output and target_port an input?
        if source_port.is_input == True:
            raise ConnectionError(f"invalid connection: source port is an input, expected output: '{source_port.port_id}'")
        if target_port.is_input == False:
            raise ConnectionError(f"invalid connection: target port is an output, expected input: '{target_port.port_id}'")
        # are there any other connections in self.connections with target_port as target_port?
        for key, connection in self.connections.items():
            if connection.target_port == target_port:
                raise ConnectionError(f"invalid connection: target port already has an input connection: '{target_port.port_id}'")
        # will this result in a loop?
        loop_check(target_port.node_id, source_port.node_id, set([source_port.node_id]))

    def shape_check_metadata(self, source_port, target_port):
        # checks whether the metadata for image output from a source_port is compatible with metadata for image input to target_port
        # where target_port has shape constraints and source_port has undefined output, this will not be picked up as incompatbile at this stage
        # further tests are carried out when the graph is updated to make sure actual source_port data matches target_port metadata (shape_check_data())
        
        # if all dimensions in target_port.metadata.image_shape_constraints == -1:
        #   - continue
        # if any dimension in target_port.metadata.image_shape_constraints != -1:
        #   - if that dimension in source_port.image_shape_constraints is not -1 and 
        #       does NOT match the target port shape constraints metadat for that dimension:
        #       - raise error
        # if target_port.metadata.image_map matches source_port.metadata.image_map:
        #   - return None
        # else:
        #   - return target_port.metadata.image_map

        if isinstance(source_port.metadata, ImageMetadata):
            for dimension in Shape.dimensions:
                if target_port.metadata.image_shape_constraints[dimension] != -1 and \
                    source_port.metadata.image_shape_constraints[dimension] != -1 and \
                    target_port.metadata.image_shape_constraints[dimension] != source_port.metadata.image_shape_constraints[dimension]:
                    raise ShapeError(f"target port '{target_port.port_id}' requires {dimension}={target_port.metadata.image_shape_constraints[dimension]}, for source_port '{source_port.port_id}', {dimension}={source_port.metadata.image_shape_constraints[dimension]}")
            
            if str(source_port.metadata.image_map) == str(target_port.metadata.image_map):
                return None
            else:
                return target_port.metadata.image_map
            
    def shape_check_data(self, source_port, target_port):
        # checks whether actual image output from source_port matches target_port image metadata
        if source_port.data is None:
            raise ValueError(f"cannot check input image data shape, no image data")
        if isinstance(source_port.metadata, ImageMetadata):
            for dimension in Shape.dimensions:
                source_image_dimension_size = source_port.data.shape[source_port.metadata.image_map[dimension]]
                if target_port.metadata.image_shape_constraints[dimension] != -1 and \
                    target_port.metadata.image_shape_constraints[dimension] != source_image_dimension_size:
                    raise ShapeError(f"target port '{target_port.port_id}' requires {dimension}={target_port.metadata.image_shape_constraints[dimension]}, for source_port '{source_port.port_id}', {dimension}={source_image_dimension_size}")

    def type_check(self, source_port, target_port):
        # if target_port.metadata.data_policy has same data_policy as source_port metadata: 
        #   - return None
        # if target_port.metadata.data_policy is in either list source_port.metadata.data_policy.permitted_conversions or source_port.metadata.data_policy.warned_conversions:
        #   - return target_port.metadata.data_policy
        #   - if its a warned conversion, sending the warning will be dealt with in main.get_add_connection()
        # else:
        #   - raise ConnectionError
        if target_port.metadata.data_policy == source_port.metadata.data_policy:
            return None
        else:
            allowed_conversions = [*(source_port.metadata.data_policy.permitted_conversions or []), *(source_port.metadata.data_policy.warned_conversions)]
            if target_port.metadata.data_policy in allowed_conversions:
                return target_port.metadata.data_policy
            else:
                raise ConnectionError(f"invalid port data types (source {source_port.metadata.data_policy} not compatible with target {target_port.metadata.data_policy}); connection not possible between '{source_port.port_id}' and '{target_port.port_id}'")
    """
    Graph functions:
        - get_next_nodes gets the IDs of node(s) immediately following a Port, Node or Connection
        - get_previous_nodes gets the ID of node(s) immediately before a given Port, Node or Connection
        - get_downstream_nodes gets ALL the nodes downstream of a given node
        - get_graph_map generates a list of order nodes should be run"""


    # gets node(s) that receive output from given Node/Port/Connection
    # expects input as Node, Connection or Port class, or string as self.nodes/self.connections dictionary key  
    # gives an output as a list of self.nodes dictionary keys (strings, node_id of given Nodes)
    def get_next_nodes(self, input):

        # checks for string or Node input
        if not isinstance(input, (str, Node, Port, Connection)):
            raise TypeError(f"get_next_nodes requires input of Node, Port or Connection class, or nodes or connections dictionary key, not: {type(input)}")
        if isinstance(input, str):
            # if string is a key in self.nodes, get Node, else raise ValueError
            if input in self.nodes.keys():
                input = self.nodes[input]
            elif input in self.connections.keys():
                input = self.connections[input]
            else: 
                raise ValueError(f"for string inputs, get_next_nodes expects a nodes or connections dictionary key: {input}")
        # if input is not of Node class, raise TypeError           
        if isinstance (input, Node) and input not in self.nodes.values():
            raise ValueError(f"for Node inputs, get_next_nodes expects value from nodes dictionary")
        if isinstance (input, Connection) and input not in self.connections.values():
            raise ValueError(f"for Connection inputs, get_next_nodes expects value from nodes dictionary")
        if isinstance (input, Port) and input.node_id not in self.nodes.keys():
            raise ValueError(f"for Port inputs, get_next_nodes expects Port to me part of Node from nodes dictionary")
              
        # gets list of IDs of downstream node(s) immediately after given Port, Node or Connection 
        next_node = []
        # if input is a Port
        if isinstance(input, Port):
            # check its an output Port
            if input.is_input is True:
                raise ValueError(f"get_next_nodes requires output port, not input port: '{input.port_id}'")
            # go through all connections, find connections with input as source_port and append target_port node ids
            for connection in self.connections.values():
                if connection.source_port == input:
                    connected_node = connection.target_port.node_id
                    # to catch edge case where a node has been deleted but a connection has been left hanging, check the node
                    # actually exists in nodes dictionary
                    if connected_node in self.nodes.keys():
                        next_node.append(connected_node)

        # if input is a Node
        elif isinstance(input, Node):
            # goes through each output Port in the Node and calls get_next_nodes with that Port as input
            for port in input.output_ports.values():
                next_node += self.get_next_nodes(port)

        # if input is a Connection, just gets node_id from target_port
        elif isinstance(input, Connection):
            next_node.append(input.target_port.node_id)

        # otherwise, raises error.
        else:
            raise TypeError(f"get_next_nodes requires input of Port, Node or Connection class, or nodes/connections dictionary key, not: {type(input)}")

        # returns list of Node ids
        return next_node

    # gets node(s) that act as inputs to given Node/Port/Connection
    # expects input as Node, Connection or Port class, or string as self.nodes/self.connections dictionary key  
    # gives an output as a list of self.nodes dictionary keys (strings, node_id of given Nodes)
    def get_previous_nodes(self, input): 
        # checks for string or Node input
        if not isinstance(input, (str, Node, Port, Connection)):
            raise TypeError(f"get_previous_nodes requires input of Node, Port or Connection class, or nodes or connections dictionary key, not: '{input}' as {type(input)}")
        if isinstance(input, str):
            # if string is a key in self.nodes, get Node, else raise ValueError
            if input in self.nodes.keys():
                input = self.nodes[input]
            elif input in self.connections.keys():
                input = self.connections[input]
            else: 
                raise ValueError(f"for string inputs, get_previous_nodes expects a nodes or connections dictionary key: {input}")
        # if input is not of Node class, raise TypeError           
        if isinstance (input, Node) and input not in self.nodes.values():
            raise ValueError(f"for Node inputs, get_previous_nodes expects value from nodes dictionary")
        if isinstance (input, Connection) and input not in self.connections.values():
            raise ValueError(f"for Connection inputs, get_previous_nodes expects value from nodes dictionary")
        if isinstance (input, Port) and input.node_id not in self.nodes.keys():
            raise ValueError(f"for Port inputs, get_previous_nodes expects Port to me part of Node from nodes dictionary")
        # gets list of previous nodes from either a Port or a Node 
        previous_node = []
        # if input is a Port
        if isinstance(input, Port):
            # check its an input Port
            if input.is_input is False:
                raise ValueError(f"get_previous_nodes requires input port, not output port: {input.port_id}")
            # go through all connections, find connections with input as target_port and append source_port node ids
            for connection in self.connections.values():
                if connection.target_port == input:
                    previous_node.append(connection.source_port.node_id)
        # if input is a Node
        elif isinstance(input, Node):
            # goes through each output Port in the Node and calls get_previous_nodes with that Port as input
            for port in input.input_ports.values():
                previous_node += self.get_previous_nodes(port)
        # if input is a Connection, just gets node_id from source_port
        elif isinstance(input, Connection):
            previous_node.append(input.source_port.node_id)
        # otherwise, raises error.
        else:
            raise TypeError(f"get_previous_nodes requires input of Port, Node or Connection class, or nodes/connections dictionary key, not: {type(input)}")
        # returns list of Node ids
        return previous_node

    def get_downstream_nodes(self, input):
        # checks for string or Node input
        if not isinstance(input, (str,Node)):
            raise TypeError(f"get_downstream_nodes requires input of Node class, or nodes dictionary key, not: {type(input)}")
        if isinstance(input, str):
            # if string is a key in self.nodes, get Node, else raise ValueError
            if input in self.nodes.keys():
                input = self.nodes[input]
            else: 
                raise ValueError(f"for string inputs, get_downstream_nodes expects a node dictionary key: {input}")
        # if input is not in nodes dictionary, raise ValueError         
        if input not in self.nodes.values():
            raise ValueError(f"for node inputs, get_downstream_nodes expects value from nodes dictionary")
        # gets list of IDs of all nodes downstream from given node
        downstream_nodes = set()
        next_nodes = self.get_next_nodes(input)
        downstream_nodes.update(next_nodes)
        for node in next_nodes:
            downstream_nodes.update(self.get_downstream_nodes(self.nodes[node]))
        return downstream_nodes

    def get_graph_map(self, start_node):
        # for a start_node as either a node_id in nodes dictionary or Node class, gets graph_map as orderd list of node_ids to run
        def check_nodes(node, node_list):
            try: 
                previous_nodes = self.get_previous_nodes(self.nodes[node])
            except Exception as e:
                raise GraphError(f"cannot get previous nodes for '{node}': {e}")
            for previous_node in previous_nodes:
                if previous_node not in node_list:
                    check_nodes(previous_node, node_list)
            if node not in node_list: node_list.append(node)
            next_nodes = self.get_next_nodes(self.nodes[node])
            for next_node in next_nodes:
                if next_node not in node_list:
                    check_nodes(next_node, node_list)
        # will accept nodes dictionary key (string) or value (Node)
        if not isinstance(start_node, (str, Node)):
            raise TypeError(f"get_graph_map requires input of Node class, or nodes dictionary key, not: {type(start_node)}")
        if isinstance(start_node, Node):
            if start_node in self.nodes.values():
                start_node = start_node.node_id
            else:
                raise ValueError(f"for node inputs, get_graph_map expects value from nodes dictionary")
        if start_node not in self.nodes.keys():
            raise ValueError(f"for string inputs, get_graph_map expects a node dictionary key")

        running_list = [start_node]
        next_nodes = self.get_next_nodes(start_node)
        for node in next_nodes:
            check_nodes(node, running_list)
        return running_list

    def update_graph(self, test = False):

        # set up list of nodes that have been updated for return
        updated_nodes = []

        # get list of start nodes by comparing nodes dictionary value to start_nodes list from io_image_operations.py
        start_node_id_list = [node.node_id for node in self.nodes.values() if node.image_operation.id in core.io_image_operations.start_nodes]
        if test: log(self.workflow_logger, None, f"nodes added to start node list","WorkFlow","update_graph",start_node_id_list)

        # if no start nodes, log error
        if len(start_node_id_list) == 0:
            log(self.workflow_logger, GraphError, f"cannot update graph without defined start nodes","WorkFlow","update_graph") 

        # get node_list from graph map from each start_node
        ordered_node_list = []
        for start_node_id in start_node_id_list:
            try:
                for item in self.get_graph_map(start_node_id):
                    if item not in ordered_node_list: ordered_node_list.append(item)
            except Exception as e:
                log(self.workflow_logger, GraphError, f"error generating graph map for start node '{start_node_id}': {e}","WorkFlow","update_graph") 
        """2. Iterate through node list, update is_ready flags, transfer input data, run nodes"""
        """input data to Node is transferred in but output data is not transferred out: for upstream nodes to exist, connection must exist. No guarantee dowsntream connection exists"""

        for node_id in ordered_node_list:
            active_node = self.nodes[node_id]
            port_connections_dict = {}

            # 2.1: check that all input Ports are either UI Ports or have connections. If not, not ready
            # generate port_connections_dict of all input_ports of active_node
            # if it requires user data, in format {Port class: "user_input"}
            # it it requires a connection and one is present, in format {Port class: Connection class}
            # if it requires a connection but none is present, in format {Port class: None}
            for port in active_node.input_ports.values():
                if hasattr(port.metadata, "user_input") and port.metadata.user_input is True:
                    port_connections_dict[port] = "user_input"
                else:
                    port_connections_dict[port] = next(
                        (connection for connection in self.connections.values() if connection.target_port == port), None)

            # if any ports are missing a connection, continue to next Node
            if None in port_connections_dict.values():
                if test is True: log(self.workflow_logger, None, f"node '{node_id}' not activated, missing connections","WorkFlow","update_graph",node_id)
                continue
            
            # 2.2: check that all previous nodes are ready
            try:
                previous_node_ids = self.get_previous_nodes(node_id)
            except Exception as e:
                log(self.workflow_logger, GraphError, f"error generating list of previous nodes for node {node_id}: {e}","WorkFlow","update_graph")

            ready_state = all([self.nodes[node_id].is_ready for node_id in previous_node_ids])


            if ready_state is not True:
                if test is True: log(self.workflow_logger, None, f"node '{node_id}' not activated, previous nodes not ready","WorkFlow","update_graph",node_id)
                continue

            # 2.3: set node is_ready to True
            active_node.is_ready = True

            # 2.4: check node needs_update is True
            if active_node.needs_update is True:
                # 2.4.1: copy data from previous nodes
                try:
                    for input_port, connection in port_connections_dict.items():
                        # if no data at port, skip node
                        if connection == "user_input" and input_port.data is None or \
                        connection != "user_input" and connection.source_port.data is None:
                            raise ValueError(f"no data present for port '{input_port.port_id}' in node '{node_id}'")

                        # if user input, skip data transfer through graph
                        if connection == "user_input": 
                            continue
                        # 2.3: check that any image inputs will be of the expected shape
                        try:
                            self.shape_check_data(source_port=connection.source_port, target_port=input_port)
                        except Exception as e:
                            
                            raise GraphError(f"error checking image shape for connection between '{connection.source_port.node_id}.{connection.source_port.port_id}' and '{input_port.node_id}.{input_port.port_id}': {e}")

                        incoming_data = connection.source_port.data
                        # tranpose data if transposition required
                        if connection.transpose is not None:
                            try:
                                incoming_data = transpose(value = incoming_data,
                                                current_shape=connection.source_port.metadata.image_map,
                                                new_shape = connection.transpose)
                            except Exception as e:
                                raise GraphError(f"error transposing data for port '{input_port.port_id}': {e}")

                        
                        # convert data if conversion required
                        if connection.convert is not None:
                            try:
                                incoming_data = connection.source_port.metadata.data_policy.to(value=incoming_data,
                                                                            data_policy=connection.convert)
                            except Exception as e:
                                raise GraphError(f"error converting data for port '{input_port.port_id}': {e}")
                            
                        # copy data to input_port
                        try:
                            input_port.data = incoming_data
                        except Exception as e:
                            raise GraphError(f"error copying data for port '{input_port.port_id}': {e}")
                           
                except Exception as e:
                    log(self.workflow_logger, GraphError, f"error transferring data for node '{node_id}': {e}","WorkFlow","update_graph",node_id)
                    continue

                # 2.4.2: activate node
                try:
                    active_node.activate_node()
                    active_node.needs_update = False
                    updated_nodes.append(active_node.node_id)
                    if test is True: log(self.workflow_logger, None, f"node activated sucessfully","WorkFlow","update_graph",node_id)
                            
                except Exception as e:
                    log(self.workflow_logger, GraphError, f"error activating node '{node_id}': {e}","WorkFlow","update_graph",node_id)
                    continue

        return updated_nodes
                
               
                

    

