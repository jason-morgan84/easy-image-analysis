from pathlib import Path
import sys

# Ensures the 'backend' folder is always on Python's search path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.data_checks import check_data_dictionary_value, check_metadata_dictionary, check_data_dictionary
from core.io_image_operations import SaveImage
from core.constants import DataPolicy, backend_path
from core.error_handling import ExportError
from core.image_operation_directory import ImageOperationDirectory
from core.generate_test_data import generate_test_data
import os
import traceback
import copy
import pandas

test_image_location = os.path.join(backend_path, "images")
test_image_output_location = os.path.join(backend_path, "image_operations", "image_operation_test_output")


class TestItem():
    def __init__(self, feedback_text, exception_text = None, results = "N\\A", test_file = ""):
        self.feedback_text = feedback_text
        self.exception_text = exception_text
        self.results = results
        self.test_file = test_file

#global import_function_errors
import_function_errors = [TestItem("Compatible function found","compatible module not found", "N\\A"),
        TestItem("Permitted import checks","module imports", "N\\A", "code_import_invalid"),
        TestItem("Version number checks","version number", "N\\A",  "incorrect_version"),
        TestItem("Function imported","no valid import function found", "N\\A",  "unexpected_version"),
        TestItem("Metadata for input image present","require input_image_metadata", "N\\A",  "missing_input_image"),
        TestItem("Metadata for output image or parameter present", "require output_image_metadata", "N\\A",  "code_output_metadata_missing"),
        TestItem("Metadata for input image is a dictionary", "expected metadata 'input_image_metadata' to be dictionary", "N\\A",  "code_input_image_metadata_not_dictionary"),
        TestItem("Metadata for input image is a dictionary of ImageMetadata", "for metadata dictionary 'input_image_metadata', expected values of type", "N\\A",  "code_input_image_metadata_not_dictionary_of_ImageMetadata"),
        TestItem("Metadata for input parameters* is a dictionary", "expected metadata 'input_parameter_metadata' to be dictionary",  "N\\A"),
        TestItem("Metadata for input parameters* is a dictionary of ParameterMetadata", "for metadata dictionary 'input_parameter_metadata', expected values of type", "N\\A",  "code_input_parameter_metadata_not_dictionary_parameter_metadata"),
        TestItem("Metadata for input parameters* has valid user_input flag (where required)", "user_input flag expected to be boolean", "N\\A",  "code_input_parameter_metadata_incorrect_user_input_flag"),
        TestItem("Metadata for input parameters* has defined UI element (where required)", "defined UI element required where user_input flag is True", "N\\A",  "code_input_parameter_metadata_missing_ui_element"),
        TestItem("Metadata for input parameters* has defined default value (where required)", "ui_element_options missing 'default' dictionary item for user_input", "N\\A",  "code_input_parameter_metadata_no_default_value"),
        TestItem("Metadata for input parameters* has compatible default value (where required)", "ui_element_options default value of incompatible type", "N\\A",  "code_input_parameter_metadata_incompatible_default_value"),
        TestItem("Metadata for output images* is a dictionary", "expected metadata 'output_image_metadata' to be dictionary","N\\A",  "code_output_image_metadata_not_dictionary"),
        TestItem("Metadata for output images* is a dictionary of ImageMetadata", "for metadata dictionary 'output_image_metadata', expected values of type","N\\A",  "code_output_image_metadata_not_dictionary_imagemetadata"),
        TestItem("Output image* is a dictionary", "expected data 'output_image' to be dictionary","N\\A",  "code_output_image_not_dictionary"),
        TestItem("Output image dictionary* has output image metadata dictionary", "data present with no metadata: 'output_image'","N\\A",  "code_output_image_no_metadata"),
        TestItem("Output image metadata dictionary* has output image dictionary", "metadata present with no data: 'output_image'","N\\A",  "code_output_image_metadata_with_no_data"),
        TestItem("Each output image* has a key-matched metadata description","key present in data dictionary 'output_image'","N\\A",  "code_output_image_data_with_no_metadata_key"),
        TestItem("Output images* have expected data type", "data dictionary value for 'output_image' does not pass data_policy validation","N\\A",  "code_output_image_data_wrong_type"),
        TestItem("Output images* have expected shape", "image shape for 'output_image' does not match metadata","N\\A",  "code_output_image_data_wrong_shape"),
        TestItem("Metadata for output parameters* is a dictionary", "expected metadata 'output_parameter_metadata' to be dictionary","N\\A",  "code_output_parameter_metadata_not_dictionary"),
        TestItem("Metadata for output parameters* is a dictionary of ParameterMetadata", "for metadata dictionary 'output_parameter_metadata', expected values of type", "N\\A", "code_output_parameter_metadata_not_dictionary_parametermetadata"),
        TestItem("Output parameter* is a dictionary","expected data 'output_parameter' to be dictionary","N\\A",  "code_output_parameter_not_dictionary"), 
        TestItem("Output parameter dictionary* has output parameter metadata dictionary", "data present with no metadata: 'output_parameter'","N\\A",  "code_output_parameter_no_metadata"),
        TestItem("Output parameter metadata dictionary* has output parameter dictionary", "metadata present with no data: 'output_parameter'","N\\A",  "code_output_parameter_metadata_with_no_data"),
        TestItem("Each output parameter* has a key-matched metadata description","key present in data dictionary 'output_parameter'","N\\A",  "code_output_parameter_data_with_no_metadata_key"),
        TestItem("Output parameters* have expected data type", "data dictionary value for 'output_parameter' does not pass data_policy validation","N\\A", "code_output_parameter_data_wrong_type"),
        TestItem("Function executes", "error executing operation","N\\A",  "code_invalid"),
        TestItem("Function does not alter input values", "operation altered input values", "N\\A",  "code_alters_input"),
        TestItem("Function failed testing with randomised data","failed module testing", "N\\A"),
        TestItem("Module can be imported to directory", "module failed to import", "N\\A")
        ]


def test_image_operation(image_operation_name, image_operation_folder, sample_image=None):
    #global import_function_errors
    # carry out pre-import tests:
    function_errors = copy.deepcopy(import_function_errors)
    error_text = None
    imported_function = None
    test_results = None
    
    # import function
    try:
        imported_function = ImageOperationDirectory().import_file(folder = image_operation_folder, name = image_operation_name, logger =[])
    except Exception as import_exception:
        error_text = traceback.format_exc()

    for error in function_errors:
        if not error_text:
            error.results = "Pass"
        elif error_text and error.exception_text not in error_text:
            error.results = "Pass"
        else:
            error.results = error_text
            break

    if imported_function:
        # test imported function on sample data
        test_results = TestItem("Module tested with sample data")
        try:
            generated_data = generate_test_data(imported_function, randomised_images=False)
            setattr(imported_function,"input_image", generated_data["images"])
            setattr(imported_function,"input_parameter",generated_data["parameters"])
            imported_function.run_code()
            test_results.results = "Pass"
        except Exception as sample_data_exception:
            error_text = traceback.format_exc()
            test_results.results = error_text

        # output to file
        function_errors.append(test_results)

    # get results into readable format
    lines = []
    first_line = f"ImageOperation Test Results for '{image_operation_name}'"
    lines.append(first_line)
    lines.append(f"\n{len(first_line)*"-"}\n\n")

    max_length = max(len(item.feedback_text) for item in function_errors)
    for item in function_errors:

        padded_text = item.feedback_text.ljust(max_length)
        if item.results == "Pass" or item.results == "N\\A":
            lines.append(f"{padded_text} : {item.results}\n")
        else:
            # if failed test, then item.results will be the error message
            # this is chained up through classes, separated by colons
            # show error message in readable format separated by line
            lines.append(f"{padded_text} : Fail\n")
            error_message = item.results.split(": ")
            for n, section in enumerate(error_message):
                lines.append(f"{"\t"*n}└─> {section}\n")
                lines.append("\n")
    lines.append("* where present\n")
    
    # give path to saved output image/give output parameter data for test image
    if test_results:
        if test_results.results == "Pass":
            if imported_function.output_image:
                for key in imported_function.output_image.keys():
                    lines.append(f"\nOutput image '{key}' saved to {os.path.join(test_image_output_location, imported_function.id + "_" + key + "_output.tif")}")
            if imported_function.output_parameter:
                lines.append("\nOutput Data\n-----------")
                for key, value in imported_function.output_parameter.items():
                    if not imported_function.output_parameter_metadata[key].data_policy.dcontainer:
                        lines.append(f"\nOutput parameter '{key}': {value}")
                    elif imported_function.output_parameter_metadata[key].data_policy.dcontainer == pandas.DataFrame:
                        lines.append(f"\nOutput parameter '{key}':\n{value.to_string()}")
                    else:
                        lines.append(f"\nOutput parameter '{key}':")
                        for item in value:
                            lines.append(f"\n{item}")

    with open(os.path.join(test_image_output_location, f"test_{image_operation_name}.txt"), "w", encoding="utf-8") as file:
        file.writelines(lines)

    # saves any output images
    if imported_function and imported_function.output_image:
        try:
            for key, value in imported_function.output_image.items():
                image_to_save = imported_function.output_image_metadata[key].data_policy._convert(value = value, data_policy=DataPolicy.ImageInt)
                SaveImage().save_image(image = image_to_save, 
                                    path = os.path.join(test_image_output_location, imported_function.id +"_"+ key + "_output.tif"))
                print(os.path.join(test_image_output_location, imported_function.id +"_"+ key + "_output.tif"))
        except Exception as e:
            raise(ExportError(f"error saving image '{key}': {e}"))

    return function_errors

if __name__ == "__main__":
    import sys

    name = sys.argv[1] if len(sys.argv) > 1 else "sample_operation"
    folder = sys.argv[2] if len(sys.argv) > 2 else ""
    print(f"Testing {folder}\\{name}")
    results = test_image_operation(name, folder)
    print(f"Test complete for '{name}'. Output report generated.")

