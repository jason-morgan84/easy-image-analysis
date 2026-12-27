import numpy as np
import pytest

from core.graph_elements import Node
from core.error_handling import ActivationError
from core.image_operation import ImageOperation
from core.constants import DataPolicy
from core.data_checks import sample_data
from core.shape import Shape
from core.metadata import ImageMetadata, ParameterMetadata
import types
import pandas
"""
Things to test before activation:
* is the node is_ready flag true?
* is the port_id in the correct format ("type.name")
* does the input key referenced by port_name exist in ImageOperation inputs?
* does the input port contain data (pixel_array and image_map for images, value for parameters)?

Things to test after activation:
* is the port_id in the correct format ("type.name")
* does the output key referenced by port_name exist in ImageOperation outputs?
* does ImageOperation output contain data (pixel_array and image_map for images, value for parameters)?

"""

"""initiation"""
# Provide image_operation thats not ImageOperation class
def test_initiation_not_image_operation():
    a = "image_operation"
    with pytest.raises(TypeError, match = "ImageOperation class expected for image_operation"):
        test_node = Node(image_operation = a,
                         node_id = "id")


test_image_metadata = ImageMetadata(data_policy = DataPolicy.ImageInt,
                                    image_shape_constraints= Shape(c=-1, z=-1, y=-1, x=-1),
                                    image_map = Shape(c=0, z=1, y=2, x=3))
test_image = sample_data(data_policy = DataPolicy.ImageInt, shape = (1,2,3,4))
test_parameter_metadata = ParameterMetadata(data_policy = DataPolicy.ValueInt)
test_user_input_parameter_metadata = ParameterMetadata(data_policy = DataPolicy.ValueInt, user_input=True,ui_element="integer",ui_element_options={"default":2})
test_parameter = sample_data(data_policy=DataPolicy.ValueInt)
test_operation_1 = ImageOperation(name="Test Operation 1",
                                  id="test_operation_1",
                                  category = "None",
                                  version = None,
                                  docs = None,
                                  alerts = None,
                                  input_image_metadata = {"image 1": test_image_metadata, "image 2": test_image_metadata},
                                  #input_image = {"image 1": test_image, "image 2": test_image}
                                  input_parameter_metadata = {"parameter 1": test_parameter_metadata},
                                  #input_parameter={"parameter 1": test_parameter}
                                  output_image_metadata = {"output 1": test_image_metadata}
                                  )
def function1(self):
    self.output_image = {'output 1': self.input_image['image 1']}

setattr(test_operation_1, 'execute', types.MethodType(function1, test_operation_1))

test_operation_2 = ImageOperation(name = "Test Operation 1",
                                category = "None",
                                id="test_operation_1",
                                version = None,
                                docs = None,
                                alerts = None,
                                input_image_metadata = {"image 1": test_image_metadata, "image 2": test_image_metadata, "image 3": test_image_metadata},
                                input_parameter_metadata = {"parameter 1": test_parameter_metadata, "parameter 2": test_user_input_parameter_metadata},
                                output_image_metadata = {"output 1": test_image_metadata},
                                output_parameter_metadata= {"out_param_1": ParameterMetadata(data_policy=DataPolicy.ValueFloat),
                                                            "out_param_2": ParameterMetadata(data_policy=DataPolicy.ValueInt)}
)
def function2(self):
    self.output_image = {'output 1': self.input_image['image 1']}
    self.output_parameter = {"out_param_1": pandas.DataFrame([0.5]), "out_param_2": pandas.DataFrame([3])}

setattr(test_operation_2, 'execute', types.MethodType(function2, test_operation_2))

# Associate Node with ImageOperations with varying numbers of input_images and input_parameters
# Associate Node with ImageOperations with varying numbers of output_images and output_parameters
# test input ports where user_input == True have correct default value set
def test_initiation_number_inputs():
    test_node1 = Node(test_operation_1,"test 1")
    assert len(test_node1.input_ports) == 3
    assert len(test_node1.output_ports) == 1
    assert "image.image 1" in test_node1.input_ports.keys()
    assert "image.image 2" in test_node1.input_ports.keys()
    assert "parameter.parameter 1" in test_node1.input_ports.keys()

    test_node2 = Node(test_operation_2,"test 2")
    assert len(test_node2.input_ports) == 5
    assert len(test_node2.output_ports) == 3
    assert "image.output 1" in test_node2.output_ports.keys()
    assert "parameter.out_param_1" in test_node2.output_ports.keys()
    assert "parameter.out_param_1" in test_node2.output_ports.keys()
    assert test_node2.input_ports["parameter.parameter 2"].data == test_node2.input_ports["parameter.parameter 2"].metadata.data_policy.dtype(
        test_node2.input_ports["parameter.parameter 2"].metadata.ui_element_options["default"])

"""pre tests"""
# Activate node where is_ready is false | ActivationError | node activates|
def test_pre_test_is_ready():
    test_node1 = Node(test_operation_1,"test 1")
    test_node1.is_ready = False

    with pytest.raises(ActivationError, match = "node activated when is_ready set to False"):
        test_node1.activate_node()

# Activate node where an input port_id is in an incorrect format (not type.name)
def test_pre_test_incorrect_format_input_port_id():
    test_node1 = Node(image_operation=test_operation_1,
                      node_id="test_node")
    test_node1.is_ready = True
    test_node1.input_ports["image.image 1"].data = test_image
    test_node1.input_ports["image.image 2"].data = test_image
    test_node1.input_ports["parameter.parameter 1"].data = test_parameter
    test_node1.input_ports["wrong name"] = test_node1.input_ports["image.image 1"]
    del test_node1.input_ports["image.image 1"]
    with pytest.raises(ValueError, match = "invalid port_id for input port"):
        test_node1.activate_node()

# Activate node where an input port_id name does not correctly reference a ImageOperation input_image dictionary key
def test_pre_test_mismatched_input_port_image_id():
    test_node1 = Node(image_operation=test_operation_1,
                      node_id="test 1")
    test_node1.is_ready = True
    test_node1.input_ports["image.image 1"].data = test_image
    test_node1.input_ports["image.image 2"].data = test_image
    test_node1.input_ports["parameter.parameter 1"].data = test_parameter
    test_node1.input_ports["image.no image"] = test_node1.input_ports["image.image 1"]
    del test_node1.input_ports["image.image 1"]
    with pytest.raises(ActivationError, match = "node activated where input port name not present in ImageOperation input dictionary"):
        test_node1.activate_node()

# Activate node where an input port_id name does not correctly reference a ImageOperation input_parameter dictionary key
def test_pre_test_mismatched_input_port_parameter_id():
    test_node1 = Node(test_operation_1,"test 1")
    test_node1.is_ready = True
    test_node1.input_ports["image.image 1"].data = test_image
    test_node1.input_ports["image.image 2"].data = test_image
    test_node1.input_ports["parameter.parameter 1"].data = test_parameter
    test_node1.input_ports["parameter.no parameter"] = test_node1.input_ports["parameter.parameter 1"]
    del test_node1.input_ports["parameter.parameter 1"]
    with pytest.raises(ActivationError, match = "node activated where input port name not present in ImageOperation input dictionary"):
        test_node1.activate_node()

#Activate node where an image input port does not contain data
def test_pre_test_missing_data_input_port_image():
    test_node1 = Node(test_operation_1,"test 1")
    test_node1.is_ready = True
    test_node1.input_ports["image.image 1"].data = test_image
    test_node1.input_ports["image.image 2"].data = test_image
    test_node1.input_ports["parameter.parameter 1"].data = test_parameter

    with pytest.raises(ActivationError, match = "node activated when input not present"):
        test_node1.input_ports["image.image 1"].data = None
        test_node1.activate_node()


# Activate node where a parameter input port does not contain value
def test_pre_test_missing_value_input_port_parameter():
    test_node1 = Node(test_operation_1,"test 1")
    test_node1.is_ready = True
    test_node1.input_ports["image.image 1"].data = test_image
    test_node1.input_ports["image.image 2"].data = test_image
    test_node1.input_ports["parameter.parameter 1"].data = test_parameter

    with pytest.raises(ActivationError, match = "node activated when input value not present"):
        test_node1.input_ports["parameter.parameter 1"].data = None
        test_node1.activate_node()


"""post tests"""
# Activate node where an output port_id is in an incorrect format (not type.name) | ActivationError | node activates|
def test_post_test_incorrect_format_output_port_id():
    test_node1 = Node(test_operation_1,"test 1")
    test_node1.is_ready = True
    test_node1.input_ports["image.image 1"].data = test_image
    test_node1.input_ports["image.image 2"].data = test_image
    test_node1.input_ports["parameter.parameter 1"].data = test_parameter
    test_node1.output_ports["wrong name"] = test_node1.output_ports["image.output 1"]
    del test_node1.output_ports["image.output 1"]
    with pytest.raises(ValueError, match = "invalid port_id for output port"):
        test_node1.activate_node()

#Activate node where an output port_id name does not correctly reference a ImageOperation output_image dictionary key 
def test_post_test_mismatched_output_port_image_id():
    test_node1 = Node(test_operation_1,"test 1")
    test_node1.is_ready = True
    test_node1.input_ports["image.image 1"].data = test_image
    test_node1.input_ports["image.image 2"].data = test_image
    test_node1.input_ports["parameter.parameter 1"].data = test_parameter
    test_node1.output_ports["image.no image"] = test_node1.output_ports["image.output 1"]
    with pytest.raises(ActivationError, match = "node activated where output image port name not present in ImageOperation output dictionary"):
        test_node1.activate_node()

# Activate node where an output port_id name does not correctly reference a ImageOperation output_parameter dictionary key 
def test_post_test_mismatched_output_port_parameter_id():
    test_node2 = Node(test_operation_2,"test 2")
    test_node2.is_ready = True
    test_node2.input_ports["image.image 1"].data = test_image
    test_node2.input_ports["image.image 2"].data = test_image
    test_node2.input_ports["image.image 3"].data = test_image
    test_node2.input_ports["parameter.parameter 1"].data = test_parameter
    test_node2.input_ports["parameter.parameter 2"].data = test_parameter
    test_node2.output_ports["parameter.no parameter"] = test_node2.output_ports["parameter.out_param_1"]
    with pytest.raises(ActivationError, match = "node activated where output parameter port name not present in ImageOperation output dictionary"):
        test_node2.activate_node()



"""Data flow through tests"""
# Create node with ImageOperation that passes through same image<br>Input image at relevant input Port input<br>Check output port output. 


test_image_pass_through = ImageOperation(name = "test_image_pass_through",
                                         id="test_image_pass_through",
                                    category = "None",
                                    version = None,
                                    docs = None,
                                    alerts = None,
                                    input_image_metadata= {"image 1": test_image_metadata},
                                    output_image_metadata = {"output 1": test_image_metadata}
)
def image_pass_through(self):
    self.output_image = {'output 1': self.input_image['image 1']}

setattr(test_image_pass_through, 'execute', types.MethodType(image_pass_through, test_image_pass_through))

def test_data_flow_image_pass_through():
    pass_through_node = Node(test_image_pass_through,"test_node")
    pass_through_node.input_ports["image.image 1"].data = test_image
    pass_through_node.is_ready = True
    pass_through_node.activate_node()

    # assert that expected output port exists
    assert pass_through_node.output_ports["image.output 1"].data is not None

    # assert that output port output is an Image class
    #assert isinstance(pass_through_node.output_ports["image.output 1"].output_data, Image)
    print("\n\n\n\n",type(pass_through_node.output_ports["image.output 1"].data))
    # assert that output port output data is the expected data type
    assert pass_through_node.output_ports["image.output 1"].data.dtype == pass_through_node.output_ports["image.output 1"].metadata.data_policy.dtype

    # assert that output port output pixel_array is expected shape
    assert pass_through_node.output_ports["image.output 1"].data.shape == pass_through_node.input_ports["image.image 1"].data.shape

    # assert that output port output pixel_array is the same values as input
    assert np.array_equal(pass_through_node.output_ports["image.output 1"].data, test_image)


# Create node with ImageOperation that passes through same parameter<br>Input parameter at relevant input Port input<br>Check output port output. 

test_parameter_pass_through = ImageOperation(name = "test_parameter_pass_through",
                                    category = "None",
                                    id = "test_parameter_pass_through",
                                    version = "1.0.0",
                                    docs = None,
                                    alerts = None,
                                    input_image_metadata = {"image 1": test_image_metadata},
                                    input_parameter_metadata = {"parameter 1": test_parameter_metadata},
                                    output_parameter_metadata = {"out_param_1": ParameterMetadata(data_policy=DataPolicy.DataFrame)}
)
def parameter_pass_through(self):

    self.output_parameter = {'out_param_1': pandas.DataFrame([self.input_parameter['parameter 1']])}

setattr(test_parameter_pass_through, 'execute', types.MethodType(parameter_pass_through, test_parameter_pass_through))

def test_data_flow_parameter_pass_through():
    pass_through_node = Node(test_parameter_pass_through,"test_node")
    pass_through_node.input_ports["image.image 1"].data = test_image
    pass_through_node.input_ports["parameter.parameter 1"].data = test_parameter
    pass_through_node.is_ready = True
    pass_through_node.activate_node()

    # assert that expected output port exists
    assert pass_through_node.output_ports["parameter.out_param_1"].data is not None

    # assert that output port output value is the same data type as input
    print(pass_through_node.output_ports["parameter.out_param_1"].metadata.data_policy.dtype)
    assert isinstance(pass_through_node.output_ports["parameter.out_param_1"].data, pass_through_node.output_ports["parameter.out_param_1"].metadata.data_policy.dcontainer)

    # assert that output port output value is the same as input
    assert pass_through_node.output_ports["parameter.out_param_1"].data.equals(pass_through_node.output_ports["parameter.out_param_1"].metadata.data_policy.dcontainer([test_parameter]))