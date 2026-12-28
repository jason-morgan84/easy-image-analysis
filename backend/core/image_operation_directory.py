from core.image_operation import ImageOperation
import core.io_image_operations
import importlib
import pkgutil
import os
import sys
from core.error_handling import log, VersionError
from core.generate_test_data import generate_test_data
import ast
import inspect

class ImageOperationDirectory():
    """Key constants for importing ImageOperations"""
    package_folder = "image_operations" # name of base folder for ImageOperations packages
    backend_path = core.constants.backend_path
    permitted_imports = core.constants.permitted_imports.keys()
 
    def __init__(self, logger = None, testing = False):
        self.image_operation_list = {}
        self.testing = testing
        self.version_image_map = {"0": lambda attr: self.import_0(attr),
                                  "1": lambda attr: self.import_1(attr),
                                  "2": lambda attr: self.import_2(attr)}
        self.logger = logger if logger else []
        self.disallowed_modules = set()

    def __getitem__(self, item):
        return self.image_operation_list[item]

    def import_operations_dict(self):
        """imports all ImageOperation files from defined folder to image_operation_list.
        For each import, checks that only permitted libraries are imported and provides test input to look for output errors from ImageOperation class"""
        # get list of files to import
        path = os.path.join(self.backend_path, self.package_folder)
        folders = [name for name in os.listdir(path) if os.path.isdir(os.path.join(path,name)) and name[0]!="_"]

        # make sure backend_path is in sys.path for finding image_operations when compiled as exe
        if self.backend_path not in sys.path:
            sys.path.insert(0, self.backend_path)

        operations_dict = {}
        # iterates through the list of folders
        for folder in folders:
            # for each folder, imports package
            package = importlib.import_module(self.package_folder + "." + folder)

            # checks if folder should be ignored
            try:
                package_ignore = getattr(package, "ignore")
            except:
                package_ignore = False

            if package_ignore == True:
                continue

            current_category = getattr(package,"category")

            # compares whether package has test flag set to True, with ImageOperationDirectory test flag
            try:
                package_test = getattr(package, "test")
            except:
                package_test = False
            if package_test == self.testing:
                # iterates through each module (file) in package (folder)
                for _, name, ispkg in pkgutil.iter_modules(package.__path__):
                    # checks its not another package
                    if not ispkg:
                        try:
                            imported_function = self.import_file(folder = folder, name = name, logger = self.logger)
                        except Exception as e:
                            log(self.logger,ImportError, f"module failed to import '{name}': {e}","ImageOperationDirectory","import_operations_dict", name)
                            continue
                            
                        if imported_function:
                            operations_dict[name] = imported_function
                            operations_dict[name].id = name
                            operations_dict[name].category = current_category
                                
                                
        self.image_operation_list = operations_dict
        self.image_operation_list.update(core.io_image_operations.io_imageoperations)

    def import_file(self, folder, name, logger):
        # imports individual file
        location = ".".join((self.package_folder, folder, name)) if folder else ".".join((self.package_folder, name))
        try:
            sub_module = importlib.import_module(location)
        except Exception as e:
            raise ImportError(f"compatible module not found: {e}")

        """Before running the code, check for only allowed imports"""
        try:
            imported_modules = self.check_imports(inspect.getsource(sub_module))
        except Exception as e:
            raise ImportError(f"error checking module imports: {e}")
            
        self.disallowed_modules = imported_modules - self.permitted_imports
        if self.disallowed_modules:
            raise ImportError(f"non-permitted module imports found: {self.disallowed_modules}")

        """Next, check version is acceptable"""
        try:
            version = getattr(sub_module, "version")
        except Exception as e:
            raise AttributeError(f"no version number found: {e}")

        try: 
            major, _, _ = version.split(".")
        except Exception as e:
            raise ValueError(f"incorrect version number format: {e}")

        """ Once imports and version are checked, get actual ImageOperation class"""
        # iterates through each attribute in module
        for attribute_name in dir(sub_module):
            item = getattr(sub_module, attribute_name)
            # if its a class that is a subclass of ImageOperation, but not ImageOperation itself (which should never be in that folder anyway)
            if isinstance(item, type) and issubclass(item, ImageOperation) and item is not ImageOperation:
                """ Use major version number and version_image_map dictionary to import new dictionary item 
                # with key "name" and value based on return from relevant import function"""
                try:
                    import_function = self.version_image_map[major]
                except Exception as e:
                    raise ImportError(f"no valid import function found: {e}")
                
                try:
                    imported_function = import_function(item)
                except Exception as e:
                    raise ImportError(f"failed to import module: {e}")

                """check code has required inputs and outputs"""
                try:
                    self.check_inputs_outputs(imported_function)
                except Exception as e:
                    raise AttributeError(f"failed input/output checks: {e}")


                """test code to ensure it runs and gives expected output given sample input"""
                try:
                    generated_data = generate_test_data(imported_function)
                    setattr(imported_function,"input_image", generated_data["images"])
                    setattr(imported_function,"input_parameter",generated_data["parameters"])
                    imported_function.run_code()
                except Exception as e:
                    raise ImportError(f"failed module testing: {e}")
                
                imported_function.version = version
                return imported_function
    
    def import_0(self, attribute):
        """imports functions where major version is 0"""
        raise VersionError(f"ImportOperationDirectory not back compatible to major version 0, cannot import '{attribute}'")


    def import_1(self, image_op):
        """imports functions where major version is 1"""
        raise VersionError(f"ImportOperationDirectory not back compatible to major version 1, cannot import '{image_op}'")

    def import_2(self, image_op):
        """imports functions where major version is 2"""
        imported_image_op = image_op()
        return imported_image_op
    
    def check_imports(self, function):
        """gets a list of all modules imported into 'function' and 
        checks them against permitted module names"""

        imported_modules = set() # set to hold names of any imported modules
        ast_code = ast.parse(function) # parses imported code into ast nodes

        # Iterates through each ast node in ast_code.
        # Looks for nodes of the Import class and nodes of the ImportFrom class.
        # Where it finds them, adds the relevant module name to modules set
        for node in ast.walk(ast_code): 
            if isinstance (node, ast.Import):
                for alias in node.names:
                    imported_modules.add(alias.name.split('.')[0])
            elif isinstance (node, ast.ImportFrom):
                if node.module:
                    imported_modules.add(node.module.split('.')[0])
        # non-permited imports are any modules left after subtracting 
        # permitted imports from imported modules
        return imported_modules

    def check_inputs_outputs(self, function):
        # to import an ImageOperation, it must define an input image (through input_image_metadata dictionary) and an output 
        # (through either output_image_metadata or output_parameter_metadata dictionaries)
        if not function.input_image_metadata:
            raise AttributeError(f"imported ImageOperations require input_image_metadata")
              
        if not function.output_image_metadata and not function.output_parameter_metadata:
            raise AttributeError(f"imported ImageOperations require output_image_metadata or output_parameter_metadata")

        # if dictionaries exist, their format will have been checked by ImageOperation clas      







        


