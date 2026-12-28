import pytest
from core.constants import DataPolicy
from core.generate_test_data import sample_data, generate_test_data
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.data_checks import *
import pandas as pd

"""test sample_data"""
# test shape checks - input value where shape is required but not passed
@pytest.mark.parametrize("data_policy, message", [  
    (DataPolicy.ImageInt, "image data type \\(DataPolicy.ImageInt\\) supplied without shape")     
])
def test_sample_data_shape_no_shape(data_policy, message):
    with pytest.raises(TypeError, match=message):
        sample_data(data_policy = data_policy)

# test shape checks - input value where shape is not np.array, tuple or list
@pytest.mark.parametrize("data_policy, shape, message", [  
    (DataPolicy.ImageInt, {25,24,1}, "Expected shape as list or tuple, got <class 'set'>")     
])
def test_sample_data_shape_incorrect_array_format(data_policy, shape, message):
    with pytest.raises(TypeError, match=message):
        sample_data(data_policy = data_policy,
                    shape = shape)

# test shape checks - input value where shape is not array of integers
@pytest.mark.parametrize("data_policy, shape, message", [  
    (DataPolicy.ImageInt, ("2","4","5"), "Shape should be array of integers, not <class 'str'>")     
])
def test_sample_data_shape_incorrect_format(data_policy, shape, message):
    with pytest.raises(TypeError, match=message):
        sample_data(data_policy = data_policy,
                    shape = shape)
        
# test shape checks - correct shape format
def test_sample_data_shape_correct():
    a = sample_data(DataPolicy.ImageInt,[2,4,5])
    b = sample_data(DataPolicy.ImageFloat,(2,4,5))

    assert a.shape == (2,4,5)
    assert b.shape == (2,4,5)

# test sample_data data_policy - input incorrect data_policy
@pytest.mark.parametrize("data_policy, shape, message", [
    (int, [1.0,2.4], "sample_data data_policy must be member of DataPolicy"),   
    (float, ("2","4","5"), "sample_data data_policy must be member of DataPolicy")     
])

def test_sample_data_type_incorrect(data_policy, shape, message):
    with pytest.raises(TypeError, match=message):
        sample_data(data_policy = data_policy,
                    shape = shape)
# test sample_data type - Input value of DataType type, output of expected  type

def test_sample_data_type_correct():
    test_image = sample_data(data_policy=DataPolicy.ImageInt,
                             shape=[2,3],
                             zero=False)
    assert test_image.dtype == DataPolicy.ImageInt.dtype
    assert test_image.shape == (2,3)

    test_image_zeros = sample_data(data_policy=DataPolicy.ImageFloat, 
                                   shape=[1,5,9], 
                                   zero=True)
    assert test_image_zeros.dtype == DataPolicy.ImageFloat.dtype
    assert test_image_zeros.shape == (1,5,9)
    assert test_image_zeros.min() == 0
    assert test_image_zeros.max() == 0

    test_value = sample_data(data_policy=DataPolicy.ValueFloat,
                                   zero=False)
    assert type(test_value) == DataPolicy.ValueFloat.dtype


    test_value_zero = sample_data(data_policy=DataPolicy.ValueInt,
                                   zero=True)
    assert type(test_value_zero) == DataPolicy.ValueInt.dtype
    assert test_value_zero == 0

def test_sample_data_min_max():
# value constraint check: For data_policy with min, max values, do random values conform to min and max
    a = (sample_data(DataPolicy.ImageInt,[200,300,400]))
    assert a.max() <= DataPolicy.ImageInt.max_value
    assert a.min() >= DataPolicy.ImageInt.min_value

"""test generate_test_data"""
# sample images|Function requiring sample 8-bit int image|Image loaded<br>Image has expected shape|
def test_8bit_int_image():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageInt, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=0,z=1,y=2,x=3))}
        )

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation,randomised_images=True)
    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and no parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 0

    # check image of expected type and size
    image = randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.uint8
    assert image.shape == (3,5,50,50)

    # create non-ramdom image data based on test_image_operation    
    non_randomised_data = generate_test_data(test_image_operation, randomised_images=False)
    assert isinstance(non_randomised_data,dict)
    assert "images" in non_randomised_data.keys()
    assert "parameters" in non_randomised_data.keys()
    assert len(non_randomised_data["images"]) == 1
    assert len(non_randomised_data["parameters"]) == 0
    image = non_randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.uint8
    assert image.shape == (3,5,444,331)

    

# sample images|Function requiring sample 8-bit float image|Image loaded<br>Image has expected shape|
def test_8bit_float_image():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageFloat, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=1,z=0,y=2,x=3))}
        )

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation,randomised_images=True)
    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and no parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 0

    # check image of expected size and type
    # default image of shape c=3, z=5,y=50,x=50 transposed to ZCYX
    image = randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.float64
    assert image.shape == (5,3,50,50)

    # create non-ramdom image data based on test_image_operation    
    non_randomised_data = generate_test_data(test_image_operation, randomised_images=False)
    assert isinstance(non_randomised_data,dict)
    assert "images" in non_randomised_data.keys()
    assert "parameters" in non_randomised_data.keys()
    assert len(non_randomised_data["images"]) == 1
    assert len(non_randomised_data["parameters"]) == 0
    image = non_randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.float64
    assert image.shape == (5,3,444,331)

# sample images|Function requiring sample binary image|Image loaded<br>Image has expected shape|
def test_binary_image():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageBinary, image_shape_constraints = Shape(c=1,z=1,y=-1,x=-1), image_map = Shape(c=1,z=0,y=2,x=3))}
        )

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation,randomised_images=True)
    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and no parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 0

    # check image of expected size, type and values
    # default image of shape c=1, z=5,y=50,x=50 transposed to ZCYX, C and Z limited to 1
    image = randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.uint8
    assert image.max() == np.uint8(1)
    assert image.min() == np.uint8(0)
    assert image.shape == (1,1,50,50)

    # create non-ramdom image data based on test_image_operation    
    non_randomised_data = generate_test_data(test_image_operation, randomised_images=False)
    assert isinstance(non_randomised_data,dict)
    assert "images" in non_randomised_data.keys()
    assert "parameters" in non_randomised_data.keys()
    assert len(non_randomised_data["images"]) == 1
    assert len(non_randomised_data["parameters"]) == 0
    image = non_randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.uint8
    assert image.max() == np.uint8(1)
    assert image.min() == np.uint8(0)
    assert image.shape == (1,1,444,331)

# sample images|Function requiring sample segmented image|Image loaded<br>Image has expected shape|
def test_segmented_image():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageBinary, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=0,z=1,y=2,x=3))}
        )

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation,randomised_images=True)
    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and no parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 0

    # check image of expected size, type and values
    # default image of shape c=1, z=5,y=50,x=50 transposed to ZCYX, C and Z limited to 1
    image = randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.uint8
    assert image.shape == (1,5,50,50)

    # create non-ramdom image data based on test_image_operation    
    non_randomised_data = generate_test_data(test_image_operation, randomised_images=False)
    assert isinstance(non_randomised_data,dict)
    assert "images" in non_randomised_data.keys()
    assert "parameters" in non_randomised_data.keys()
    assert len(non_randomised_data["images"]) == 1
    assert len(non_randomised_data["parameters"]) == 0
    image = non_randomised_data["images"]["input1"]
    assert isinstance(image,np.ndarray)
    assert image.dtype == np.uint8
    assert image.shape == (1,5,444,331)

# sample parameters|Function with DataFrame parameter and test_data|test_data used as expected|
def test_value_dataframe_test_data():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageBinary, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=0,z=1,y=2,x=3))},
        input_parameter_metadata={"parameter1":ParameterMetadata(data_policy=DataPolicy.DataFrame, user_input=False)}
        )

    df = pd.DataFrame(columns=["c","z","threshold"])
    df = df.set_index(["c","z"])
    df.loc[(0,0),"threshold"] = 5
    df.loc[(0,1),"threshold"] = 15
    df.loc[(1,0),"threshold"] = 55
    df.loc[(1,1),"threshold"] = 25
    setattr(test_image_operation,"test_data",{"parameter1":df})

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation,randomised_images=True)

    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and 1 parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 1
    assert "parameter1" in randomised_data["parameters"].keys()

    # check parameter type and value
    parameter = randomised_data["parameters"]["parameter1"]
    assert isinstance(parameter, pd.DataFrame)
    assert df.equals(parameter)
    
# sample parameters|Function with Value parameter and test_data|test_data used as expected|
def test_value_parameter_test_data():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageBinary, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=0,z=1,y=2,x=3))},
        input_parameter_metadata={"parameter1":ParameterMetadata(data_policy=DataPolicy.ValueInt, user_input=False)}
        )
    setattr(test_image_operation,"test_data",{"parameter1":5})

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation,randomised_images=True)

    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and 1 parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 1
    assert "parameter1" in randomised_data["parameters"].keys()

    # check parameter type and value
    parameter = randomised_data["parameters"]["parameter1"]
    assert isinstance(parameter, int)
    assert parameter == 5

# sample parameters|Function with DataFrame parameter and no test_data|TypeError - random data could not be created for parameter|
def test_value_dataframe_no_test_data():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageBinary, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=0,z=1,y=2,x=3))},
        input_parameter_metadata={"parameter1":ParameterMetadata(data_policy=DataPolicy.DataFrame, user_input=False)}
        )

    with pytest.raises(ValueError,match="test data could not be created for parameter"):
        generate_test_data(test_image_operation)

# sample parameters|Function with Value parameter and user_input|Default parameter created as expected|
def test_value_parameter_user_input():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageBinary, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=0,z=1,y=2,x=3))},
        input_parameter_metadata={"parameter1":ParameterMetadata(data_policy=DataPolicy.ValueFloat, user_input=True,ui_element="text",ui_element_options={"default":22})}
        )

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation)

    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and 1 parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 1
    assert "parameter1" in randomised_data["parameters"].keys()

    # check parameter type and value
    parameter = randomised_data["parameters"]["parameter1"]
    assert isinstance(parameter, float)
    assert parameter == 22

# sample parameters|Function with Value parameter and no user_input|Randomised parameter created as expected|
def test_value_parameter_random():
    test_image_operation = ImageOperation(
        name = "Test",
        id="test",
        category = "Testing",
        version = None,
        docs = None,
        alerts = None,
        input_image_metadata={"input1": ImageMetadata(data_policy = DataPolicy.ImageBinary, image_shape_constraints = Shape(c=-1,z=-1,y=-1,x=-1), image_map = Shape(c=0,z=1,y=2,x=3))},
        input_parameter_metadata={"parameter1":ParameterMetadata(data_policy=DataPolicy.ValueFloat, user_input=False)}
        )

    # create randomised image data based on test_image_operation
    randomised_data = generate_test_data(test_image_operation)

    # check output is a dictionary with keys "images" and "parameters"
    assert isinstance(randomised_data,dict)
    assert "images" in randomised_data.keys()
    assert "parameters" in randomised_data.keys()

    # check 1 image output and 1 parameters output
    assert len(randomised_data["images"]) == 1
    assert len(randomised_data["parameters"]) == 1
    assert "parameter1" in randomised_data["parameters"].keys()

    # check parameter type and value
    parameter = randomised_data["parameters"]["parameter1"]
    assert isinstance(parameter, float)

    randomised_data2 = generate_test_data(test_image_operation)

    assert randomised_data["parameters"]["parameter1"] != randomised_data2["parameters"]["parameter1"]