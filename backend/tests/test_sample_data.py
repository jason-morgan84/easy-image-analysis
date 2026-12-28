import pytest
from core.constants import DataPolicy
from core.generate_test_data import sample_data
from core.data_checks import *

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


