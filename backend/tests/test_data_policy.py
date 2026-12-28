import pytest
import numpy as np
from core.constants import DataPolicy
from core.data_policies import ImageInt, ImageFloat, ImageBinary, ValueInt, ValueFloat, DataFrame, ValueBool, ValueString
from core.generate_test_data import sample_data

"""test validate class"""
# test image or array formatted class without np.array
@pytest.mark.parametrize("data_policy, invalid_input, message", [
    (ImageInt, 2, "expected <class 'numpy.ndarray'> for DataPolicy.ImageInt"), # not an array
    (ImageFloat, [1,2],"expected <class 'numpy.ndarray'> for DataPolicy.ImageFloat, got <class 'list'>"), # unexpected list
])
def test_array_validation(data_policy, invalid_input, message):
    with pytest.raises(TypeError, match = message):
        data_policy.validate(invalid_input)

# test scalar class with list/tuple/np.array
@pytest.mark.parametrize("data_policy, invalid_input, message", [
    (ValueInt, [1,2], "expected data type of <class 'int'> for DataPolicy.ValueInt, got <class 'list'>"), # unexpected array
    (ValueInt, np.array([1,2,3]), "expected data type of <class 'int'> for DataPolicy.ValueInt, got <class 'numpy.ndarray'>"), # unexpected np array
    (ValueFloat, (1,2),"expected data type of <class 'float'> for DataPolicy.ValueFloat, got <class 'tuple'>"), # unexpected tuple
])
def test_scalar_validation(data_policy, invalid_input, message):
    with pytest.raises(TypeError, match = message):
        data_policy.validate(invalid_input)

# test class with incorrect data type
@pytest.mark.parametrize("data_policy, invalid_input, message", [
    (ValueInt, "2.0", "expected data type of <class 'int'> for DataPolicy.ValueInt, got <class 'str'>"), # not an array
    (ImageBinary, np.array([1,2,3],np.float64), "expected <class 'numpy.ndarray'> of <class 'numpy.uint8'> for DataPolicy.ImageBinary, got float64"), # not an array
    (ValueBool, np.array([1.0,1.1,1.2],np.float64),"expected data type of <class 'bool'> for DataPolicy.ValueBool"), # unexpected list
])
def test_incorrect_data_type(data_policy, invalid_input, message):
    with pytest.raises(TypeError, match = message):
        data_policy.validate(invalid_input)

# test class with max_value and input over max_value
@pytest.mark.parametrize("data_policy, invalid_input, message", [
    # test removed, can't have data over 255 for uint8
    # (ImageInt, np.array([0,1,5,290], np.uint8), "expected data type of <class 'numpy.uint8'> for DataPolicy.ValueInt, got <class 'str'>"), 
    (ImageFloat, np.array([0.5, 0.2, 1.5],np.float64),"array exceeds maximum value: DataPolicy.ImageFloat has max_value of 1.0, not 1.5"), # unexpected list
])
def test_data_over_max_value(data_policy, invalid_input, message):
    with pytest.raises(ValueError, match = message):
        data_policy.validate(invalid_input)

# test class with min_value and input below min_value
@pytest.mark.parametrize("data_policy, invalid_input, message", [
    # test removed, can't have data under 0 for uint8
    # (ImageInt, np.array([0,1,5,-5], np.uint8), "expected data type of <class 'numpy.uint8'> for DataType.ValueInt, got <class 'str'>"), 
    (ImageFloat, np.array([0.5, 0.2, -4.0],np.float64),"array below minimum value: DataPolicy.ImageFloat has min_value of 0.0, not -4.0"), # unexpected list
])
def test_data_under_min_value(data_policy, invalid_input, message):
    with pytest.raises(ValueError, match = message):
        data_policy.validate(invalid_input)

"""test to"""
# call to function with incorrect input (input data not supplied data_policy)
@pytest.mark.parametrize("dtype_call, invalid_input, dtype_to, message", [
    (ImageInt, sample_data(DataPolicy.ImageFloat,[1,2,3]), DataPolicy.ImageFloat,"data for conversion from DataPolicy.ImageInt to DataPolicy.ImageFloat does not meet constraints"), 
    (ImageBinary, sample_data(DataPolicy.ImageInt,[1,2,3,4]), DataPolicy.ImageInt, "data for conversion from DataPolicy.ImageBinary to DataPolicy.ImageInt does not meet constraints"),
],
    ids=["Image_int","image_binary"]
)
def test_to_incorrect_input(dtype_call, invalid_input,dtype_to, message):
    with pytest.raises(ValueError, match = message):
        dtype_call.to(invalid_input, dtype_to)

# call to function with non-permitted conversion
@pytest.mark.parametrize("dtype_call, invalid_input, dtype_to, message", [
    (ValueInt, sample_data(DataPolicy.ValueInt), DataPolicy.ValueFloat,"type conversions not yet implemented"), 
    (ImageFloat, sample_data(DataPolicy.ImageFloat,[1,2,3,4]), DataPolicy.ImageBinary, "conversion from DataPolicy.ImageFloat to DataPolicy.ImageBinary not permitted"),
   
],
    ids=["value_int","image_binary"]
)
def test_to_non_permitted_dtype(dtype_call, invalid_input,dtype_to, message):
    with pytest.raises(ValueError, match = message):
        dtype_call.to(invalid_input, dtype_to)


"""test _convert"""
# test conversions from ImageInt
@pytest.mark.parametrize("input, dtype_to", [
    (sample_data(DataPolicy.ImageInt,[1,2,3]), DataPolicy.ImageFloat), 
    (sample_data(DataPolicy.ImageInt, [1,2,3]), DataPolicy.ImageInt), 
],
    ids=["image_float","image_int"]
)
def test_convert_image_int(input, dtype_to):
    a = input
    a[0][0][0] = 0
    test_image = ImageInt.to(a, dtype_to)
    a[0][0][0] = 1
    dtype_to.validate(test_image)
    assert test_image.shape == (1,2,3)
    assert test_image[0][0][0] != 1

# test conversions from ImageFloat
@pytest.mark.parametrize("input, dtype_to", [
    (sample_data(DataPolicy.ImageFloat,[1,2,3]), DataPolicy.ImageFloat), 
    (sample_data(DataPolicy.ImageFloat, [1,2,3]), DataPolicy.ImageInt), 
],
    ids=["image_float","image_int"]
)
def test_convert_image_float(input, dtype_to):
    a = input
    a[0][0][0] = 0
    test_image = ImageFloat.to(a, dtype_to)
    a[0][0][0] = 1
    dtype_to.validate(test_image)
    assert test_image.shape == (1,2,3)
    assert test_image[0][0][0] != 1

# test conversions from ImageBinary
@pytest.mark.parametrize("input, dtype_to", [
    (sample_data(DataPolicy.ImageBinary,[1,2,3]), DataPolicy.ImageFloat), 
    (sample_data(DataPolicy.ImageBinary, [1,2,3]), DataPolicy.ImageInt), 
    (sample_data(DataPolicy.ImageBinary, [1,2,3]), DataPolicy.ImageBinary),
],
    ids=["image_float","image_int","image_bianry"]
)
def test_convert_image_binary(input, dtype_to):
    a = input
    a[0][0][0] = 0
    test_image = ImageBinary.to(a, dtype_to)
    a[0][0][0] = 1
    dtype_to.validate(test_image)
    assert test_image.shape == (1,2,3)
    assert test_image[0][0][0] != 1

# test for drift within ImageTypes
@pytest.mark.parametrize("DataType, Input, OutputType", [
    (DataPolicy.ImageInt, np.array([1, 2], np.uint8), DataPolicy.ImageFloat),      
    (DataPolicy.ImageFloat, np.array([0.1, 1.0], np.float64), DataPolicy.ImageInt),       
])
def test_for_value_drift_image_types(DataType, Input, OutputType):
    a = Input
    for i in range (5):
        b = DataType.to(value=a, data_policy=OutputType)
        a = OutputType.to(value=b, data_policy=DataType)
    c = Input
    for i in range (15):
        d = DataType.to(value=c, data_policy=OutputType)
        c = OutputType.to(value=d, data_policy=DataType)

    assert(a[0]== c[0])
    assert(a[1]== c[1])

# goes through each member of DataType, checks that the required class variables have been 
# properly set
@pytest.mark.parametrize("enum_member", list(DataPolicy))
def test_all_datatype_classes_have_required_attributes(enum_member):

    
    assert enum_member.policy_reference is not None, f"'{enum_member.__name__}.policy_reference' is not defined"
    assert enum_member.policy_reference == enum_member, f"'{enum_member.__name__}.policy_reference' ({enum_member.policy_reference}) does not match Enum member {enum_member}"
    #assert enum_member.dtype is not None, f"'{enum_member.__name__}.dtype' is not defined"











