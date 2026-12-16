import pytest
import numpy as np
from core.shape import Shape
from core.constants import DataPolicy
from core.metadata import ImageMetadata, ParameterMetadata

"""Test ImageMetadata Class"""
@pytest.mark.parametrize("dtype, image_shape_constraints, image_map, message", [
    # Supply dtype as not member of DataTypes.image_types
    (np.uint8, Shape(c=-1,z=-1,y=-1,x=-1), Shape(c=0,z=1,y=2,x=3),"expected ImageMetadata dtype from DataType.types"),
    # Supply image_shape_constraints not as Shape class
    (DataPolicy.ImageInt, [-1,-1,-1,-1], Shape(c=0,z=1,y=2,x=3),"expected ImageMetadata image_shape_constraints to be of class Shape"),
    # Supply image_map not as Shape class
    (DataPolicy.ImageInt, Shape(c = -1, z = -1, y = -1, x = -1), (0,1,2,3),"expected ImageMetadata image_map to be of class Shape")
    ])
def test_ImageMetadata(dtype, image_shape_constraints, image_map, message):

    with pytest.raises(TypeError, match = message):
        ImageMetadata(dtype = dtype, 
                    image_shape_constraints = image_shape_constraints, 
                    image_map = image_map)

"""Test ParameterMetadata Class"""
# test valid inputs
@pytest.mark.parametrize("dtype, message", [
    # Supply dtype as not member of DataTypes.image_types
    (np.uint8,  "expected ParameterMetadata dtype from DataType.types"),
    (DataPolicy.ImageInt,  "expected ParameterMetadata dtype to have format of 'table', 'value' or 'array', not image")
])
def test_parameter_metadata(dtype,  message):

    with pytest.raises(TypeError, match = message):
        ParameterMetadata(dtype = dtype)

# test user_input flag as not boolean
def test_ParameterParcel_user_input_flag_boolean():
    with pytest.raises(TypeError, match = "user_input flag expected to be boolean, not "):
        ParameterMetadata(dtype = DataPolicy.ValueInt, 
                    user_input = 4)

# test user_input true without user_interface element
def test_ParameterParcel_user_input_no_ui_element():
    with pytest.raises(ValueError, match = "defined UI element required where user_input flag is True"):
        ParameterMetadata(dtype = DataPolicy.ValueInt,  
                    user_input = True)

# test user_input true without user_interface_option default value
def test_ParameterParcel_user_input_no_default_value():
    with pytest.raises(ValueError, match = "ui_element_options missing 'default' dictionary item for user_input"):
        ParameterMetadata(dtype = DataPolicy.ValueInt,  
                    user_input = True, ui_element="text")

# test user_input true with incompatible user_interface_option default value
def test_ParameterParcel_user_input_incompatible_default_value():
    with pytest.raises(ValueError, match = "ui_element_options default value of incompatible type"):
        ParameterMetadata(dtype = DataPolicy.ValueInt,  
                    user_input = True, ui_element="text", ui_element_options={"default": "two"})
