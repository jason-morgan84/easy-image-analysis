from enum import Enum, auto
import os
import sys

# defines working directory for testing in python and fully built versions
if getattr(sys, "frozen", False):
    # if frozen (running as compiled python code) then running as EasyImageAnalysis/backend/backend_server.exe and backend_path is same as file path
    backend_path = os.path.dirname(os.path.abspath(sys.executable))
else:
    # if not frozen: 
    main_file = getattr(sys.modules.get("__main__"), "__file__", None)
    if main_file and os.path.basename(main_file) == "main.py":
        # then its either being run as EasyImageAnalysis/backend/main.py so backend_path is the same as file path
        backend_path = os.path.dirname(os.path.abspath(main_file))
    else:
        # or its being run through EasyImageAnalysis/backend/core or EasyImageAnalysis/backend/tests, and backend_path is up a directory
        backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# project_root_dir is always one level above backend_path
project_root_dir = os.path.abspath(os.path.join(backend_path, ".."))
log_file = os.path.join(backend_path,"log.txt")

# defines permitted imports for imported ImageOperations. 
# keys are used to define what imports are allowed when importing ImageOperations in ImageOperationDirectory
# values are used in build script (build_release.ps1) to ensure libraries that may not be currently in use but can be used by future ImageOperations are available.
permitted_imports = {
    "core": None,
    "math": None,
    "numpy": "numpy",
    "scipy": "scipy",
    "skimage": "skimage",
    "ndimage": "scipy",   # Covered by scipy, kept if plugins write `from scipy import ndimage`
    "PIL": "PIL",         # Note: Pillow's import name is `PIL`, not `pillow`!
}

# other imports that need including by collect when compiling a build but that aren't allowed in imports
other_imports = {
    "tifffile": "tifffile"
}

# defines DataPolicy enum listing all policies describing allowed data types in one place
class DataPolicy(Enum):
    ImageInt = auto()    
    ImageFloat = auto()  
    ImageBinary = auto()       
    ValueInt = auto()      
    ValueFloat = auto()  
    ValueString = auto()
    ArrayFloat = auto()
    ArrayInt = auto()


    @classmethod
    def policies(cls) -> set:
        return {cls.ImageInt, cls.ImageFloat, cls.ImageBinary,
                cls.ValueInt, cls.ValueFloat, cls.ValueString,
                cls.ArrayInt, cls.ArrayFloat}
                

    # allows resolving of target class from DataType (e.g, can access DataType.ValueInt.to_numpy() as DataType.ValueInt.target_class.to_numpy()
    @property
    def target_class(self):
        from core.type_policies import ImageInt, ImageFloat, ImageBinary, ValueInt, ValueFloat, ArrayInt, ArrayFloat, ValueString
        
        
        mapping = {
            DataPolicy.ImageInt: ImageInt,
            DataPolicy.ImageFloat: ImageFloat,
            DataPolicy.ImageBinary: ImageBinary,
            DataPolicy.ValueInt: ValueInt,
            DataPolicy.ValueFloat: ValueFloat,
            DataPolicy.ValueString: ValueString,
            DataPolicy.ArrayInt: ArrayInt,
            DataPolicy.ArrayFloat: ArrayFloat
        }
        
        cls_ = mapping.get(self)
        if cls_ is None:
            raise NotImplementedError(f"No class mapped for data type: {self.name}")
        return cls_

    # Automatically gets attribute lookups from the underly enum target class
    # ie, can do DataType.ImageInt.numpy rather than DataType.Type.target_class.numpy
    def __getattr__(self, name):
        
       # Prevents infinite recursion during Enum initialization
        if name.startswith("_") and name.endswith("_"):
            raise AttributeError(name)

        # returns attribute if it exists
        target = self.target_class
        if hasattr(target, name):
            return getattr(target, name)

        # otherwise, returns error
        raise AttributeError(f"target class {target.__name__} has no attribute {name}")

