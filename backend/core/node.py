import copy
from core.error_handling import  ActivationError
from core.metadata import ImageMetadata, ParameterMetadata
from core.image_operation import ImageOperation
from core.port import Port
   
class Node:
    """
    The Node class is a hanger for an ImageOperation and its associated inputs/outputs.
    It is responsible for positioning an ImageOperation in the WorkFlow. 
    There can be multiple nodes containing the same ImageOperation. 
    On instantiation, the Node creates Ports to provide inputs and outputs to the associated ImageOperation. 
    Data travels through these Ports to the ImageOperation; the Node class itself does not handle any data.
    """
    
    def __init__(self, image_operation, node_id):
        self.node_id = node_id
        self.image_operation = image_operation
        self.is_ready = False # true when connections in place, data still needs to be checked
        self.needs_update = True

        self.input_ports = {}
        self.initialise_input_ports()

        self.output_ports = {}
        self.initialise_output_ports()

    # checks that image_operation arguement is a valid member of ImageOperation class on setting
    @property
    def image_operation(self):
        return self._image_operation

    @image_operation.setter
    def image_operation(self, operation):
        if not isinstance (operation, ImageOperation):
            raise TypeError(f"ImageOperation class expected for image_operation for {self.node_id}, got {type(operation)}")
        self._image_operation = operation

    # on Node instantiation, initialises the Node input Ports by creating a Port for each input_image and input_parameter in
    # the associated ImageOperation
    def initialise_input_ports(self):
        for key, value in self.image_operation.input_image_metadata.items():
            port_id = "image." + str(key)
            self.input_ports[port_id] = Port(is_input = True,
                                             metadata=value,
                                             port_id = port_id,
                                             port_name=str(key),
                                             node_id = self.node_id)
        if self.image_operation.input_parameter_metadata is not None:
            for key, value in self.image_operation.input_parameter_metadata.items():
                port_id = "parameter." + str(key)
                self.input_ports[port_id] = Port(is_input = True,
                                                 metadata=value,
                                                 port_id = port_id,
                                                 port_name=str(key),
                                                 node_id = self.node_id)
                if value.user_input:
                    self.input_ports[port_id].data = value.data_policy.dtype(value.ui_element_options["default"])

        return self.input_ports
    # on Node instantiation, initialises the Node output Ports by creating a Port for each input_image and input_parameter in
    # the associated ImageOperation
    def initialise_output_ports(self):
        if self.image_operation.output_image_metadata is not None:
            for key, value in self.image_operation.output_image_metadata.items():
                port_id = "image." + str(key)
                output_metadata = ImageMetadata(data_policy = value.data_policy,
                                                image_shape_constraints=value.image_shape_constraints,
                                                image_map=value.image_map)
                self.output_ports[port_id] = Port(is_input = False,
                                                  metadata=output_metadata,
                                                  port_id = port_id,
                                                  port_name=str(key), 
                                                  node_id = self.node_id)
        if self.image_operation.output_parameter_metadata is not None:
            for key, value in self.image_operation.output_parameter_metadata.items():
                port_id = "parameter." + str(key)
                output_metadata = ParameterMetadata(data_policy=value.data_policy)
                self.output_ports[port_id] = Port(is_input = False,
                                                  metadata=output_metadata,
                                                  port_id = port_id,
                                                  port_name=str(key),
                                                  node_id = self.node_id)

        return self.output_ports

    def activate_node(self):
        # only activate node if ready
        if self.is_ready == False:
            raise ActivationError(f"node activated when is_ready set to False: '{self.node_id}'")
        else:
            # Reset ImageOperation inputs and outputs
            self.image_operation.reset_input()
            self.image_operation.reset_output()

            # Give ImageOperation inputs references to outputs from relevant Ports
            self.reference_input_data()

            # Run ImageOperation
            self.image_operation.run_code()

            # Cache ImageOperation output to inputs of relevant output Ports
            self.cache_output_data()

            # Reset ImageOperation inputs and outputs
            self.image_operation.reset_input()
            self.image_operation.reset_output()
  
    def reference_input_data(self):
        # go through each input port
        image_inputs = {}
        parameter_inputs = {}
        for port_id, port in self.input_ports.items():
            # port ids are made up of type.name. Split into type and name
            try:
                port_type, port_name = port_id.split(".")
            except:
                raise ValueError(f"invalid port_id for input port '{port_id}', node '{self.node_id}'")
            #if port.data == None:
             #   raise ValueError(f"input port contains no data '{port_id}', node '{self.node_id}'")
            # if port is for an image
            if port_type == "image":
                # if port_name is not a valid reference to a key in the image_operation input_image dictionary, raise an error
                if port_name not in self.image_operation.input_image_metadata.keys():
                    raise ActivationError(f"node activated where input port name not present in ImageOperation input dictionary: port '{port_id}' in node '{self.node_id}'")
                # if the input port contains data, set the relevant image_operation input_image to a reference to the port data
                if port.data is not None:
                    image_inputs[port_name] = port.data
                # else raise an error
                else:
                    raise ActivationError(f"node activated when input not present: port '{port_id}' in node '{self.node_id}'")

            # if port is for a parameter
            elif port_type == "parameter":
                # if port_name is not a valid reference to a key in the image_operation input_image dictionary, raise an error
                if port_name not in self.image_operation.input_parameter_metadata.keys():
                    raise ActivationError(f"node activated where input port name not present in ImageOperation input dictionary: port '{port_id}' in node '{self.node_id}'")
                # if the input port contains value data, set the relevant image_operation input_image value to a reference to the port output
                if port.data is not None:
                    parameter_inputs[port_name] = port.data
                else:
                    # else raise an error
                    raise ActivationError(f"node activated when input value not present: port '{port_id}' in node '{self.node_id}'")
        self.image_operation.input_image = image_inputs if len(image_inputs) > 0 else None
        self.image_operation.input_parameter = parameter_inputs if len(parameter_inputs) > 0 else None

    def cache_output_data(self):
        # go through each output port
        for port_id, port in self.output_ports.items():
            # port ids are made up of type.name. Split into type and name
            try:
                port_type, port_name = port_id.split(".")
            except:
                raise ValueError(f"invalid port_id for output port '{port_id}', node '{self.node_id}'")
             # if port is for an image
            if port_type == "image":
                # if port_name is not a valid reference to a key in the image_operation output_image dictionary, raise an error
                if port_name not in self.image_operation.output_image.keys():
                    raise ActivationError(f"node activated where output image port name not present in ImageOperation output dictionary: port '{port_id}' in node '{self.node_id}'")
                
                image_to_cache = self.image_operation.output_image[port_name]
                
                # if the image_operation output dictionary contains data type then set the relevant output_port.data
                if image_to_cache is not None:
                    try:
                        port.data = copy.copy(image_to_cache)
                    except Exception as e:
                        raise ActivationError(f"ImageOperation returned invalid data for '{self.node_id}.{port_name}': {e}")
                # else raise an error
                else:
                    raise ActivationError(f"node activated but expected output data not present: port '{port_id}' in node '{self.node_id}'")
            elif port_type == "parameter":
                # if port_name is not a valid reference to a key in the image_operation output_image dictionary, raise an error
                if port_name not in self.image_operation.output_parameter.keys():
                    raise ActivationError(f"node activated where output parameter port name not present in ImageOperation output dictionary: port '{port_id}' in node '{self.node_id}'")
                parameter_to_cache = self.image_operation.output_parameter[port_name]
                # if the image_operation output dictionary contains data then set the relevant output_port to a copy of the output
                if parameter_to_cache is not None:
                    try:
                        port.data = copy.copy(parameter_to_cache)
                    except Exception as e:
                        raise ActivationError(f"ImageOperation returned invalid data for '{self.node_id}.{port_name}': {e}")
  
                # else raise an error
                else:
                    raise ActivationError(f"node activated but expected output value not created: port '{port_id}' in node '{self.node_id}'")