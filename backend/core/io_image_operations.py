from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape, transpose
from core.constants import DataPolicy, project_root_dir, backend_path
import tifffile
import czifile
from core.error_handling import ExportError
import os
import numpy as np
import skimage as ski


class LoadImage(ImageOperation):
    def __init__(self):
        super().__init__(
            name="Load Image",
            id="load_image",
            category="Input/Output",
            version="1.0.0",
            docs="Loads a tif or czi image given a path (as string) and shape as array of integers defining array dimensions of c, z, y and x in order",
            alerts=None,
            input_image_metadata={},
            input_parameter_metadata={"path": ParameterMetadata(data_policy=DataPolicy.ValueString, 
                                                                user_input=True, ui_element="file_open",
                                                                ui_element_options={"extensions":["tif","tiff","czi"],
                                                                                    "default": str(os.path.join(backend_path,"images","test_image_8bit.tif" ))}), 
                                      "shape": ParameterMetadata(data_policy=DataPolicy.ValueString, 
                                                                 user_input=True,
                                                                 ui_element = "text",
                                                                 ui_element_options={"default":"ZCYX"}),},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                     image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3))}, 
            )

    def execute(self):
        path = self.input_parameter["path"]
        shape = self.input_parameter["shape"].lower()

        # check file type
        _, file_type = os.path.splitext(path)
        # remove . from file_type, check if its in listed extensions in metadata
        if file_type[1:] not in self.input_parameter_metadata["path"].ui_element_options["extensions"]:
            raise ImportError(f"loading of '{file_type}' files not currently implemented")
        
        # import image file
        if file_type == ".tif" or file_type == ".tiff":
            try:
                imported_image = tifffile.imread(path)
            except Exception as e:
                raise ImportError(f"failed to import image from tiff file: {e}")

        elif file_type == ".czi":
            try:
                with czifile.CziFile("D:\\Lab\\Images\\210818 Par1\\Image 24 stage 13.czi") as czi:
                    image = czi.scenes[0]
                    # gets shape from metadata
                    shape = "".join(image.dims).lower()
                    imported_image = image.asarray()
            except Exception as e:
                raise ImportError(f"failed to import image from czi file: {e}")


        # convert image file to correct data_policy
        try:
            # image imorted as 8 bit 0-255 data, so validate as ImageInt
            if imported_image.dtype == "uint8":
                pass
            elif imported_image.dtype == "uint16":
                imported_image = np.uint8((imported_image/65535)*255)

            DataPolicy.ImageInt.validate(imported_image)

            # then convert to output metadata data_policy
            imported_image = DataPolicy.ImageInt._convert(data_policy=self.output_image_metadata["output"].data_policy, value=imported_image)

        except Exception as e:
            raise ImportError(f"failed to convert imported image into defined data_policy: {e}")

        """loaded image could have 2, 3 or 4 dimensions. This is defined by shape, which is a string made up of the included dimensions in order.
        For use in WorkFlow, the image must be converted to 4 dimensions, with currently missing dimensions of size 1"""
        # check number of image dimensions matches shape input
        if len(shape) != len(imported_image.shape):
            raise ValueError(f"when loading image, number of dimensions in image pixel array does not match expected shape: '{shape}' is not of length {(len(imported_image.shape))}")

        # check shape only includes expected dimension identifiers (given list in Shape.dimensions)
        for dimension in shape:
            print(shape,Shape.dimensions)
            if dimension not in Shape.dimensions:
                raise ValueError(f"when loading image, shape includes unexpected dimension identifier '{dimension}'")

        # check each dimension identifier only appears once
        for dimension in Shape.dimensions:
            if shape.count(dimension) > 1:
                raise ValueError(f"when loading image, shape includes duplicated dimension identifier '{dimension}")
        
        # check for missing dimensions and add to end 
        image_map = Shape(c=shape.find("c"), z=shape.find("z"), y=shape.find("y"), x=shape.find("x"))

        # loop through dimensions
        try:
            for dimension in Shape.dimensions:
                # if a dimension is not present (-1)
                if getattr(image_map, dimension) == -1:
                    new_shape = list(imported_image.shape)
                    new_shape.append(1)
                    imported_image = imported_image.reshape(new_shape)
                    setattr(image_map, dimension, len(imported_image.shape) - 1)
        except Exception as e:
            raise ImportError(f"error reshaping loaded image: {e}")

        # transpose to shape defined in output metadata
        try:
            imported_image = transpose(value=imported_image,
                                    current_shape=image_map,
                                    new_shape=self.output_image_metadata["output"].image_map)
        except Exception as e:
            raise ImportError(f"error transposing loaded image: {e}")

        self.output_image={"output":imported_image}
    
    def load_image(self, path, shape):
        self.input_parameter = {"path": path, "shape": shape}
        try:
            self.run_code()
            return self.output_image["output"]
        except Exception as e:
            raise ImportError(f"failed to load image {path}: {e}")

    def load_image_float(self, path, shape):
        self.input_parameter = {"path": path, "shape": shape}
        try:
            self.run_code()
            float_image = np.float64(self.output_image["output"]/255)
            return float_image
        except Exception as e:
            raise ImportError(f"failed to load image {path}: {e}")

    def load_image_binary(self, path, shape):
        self.input_parameter = {"path": path, "shape": shape}
        try:
            self.run_code()
            # convert to 0-1
            binary_image = np.uint8(self.output_image["output"]/255)
            return binary_image
        except Exception as e:
            raise ImportError(f"failed to load image {path}: {e}")

    def load_image_segmented(self, path, shape):
        self.input_parameter = {"path": path, "shape": shape}
        try:
            self.run_code()
            # convert to 0-1
            binary_image = self.output_image["output"]/255

            # segment binary image
            segmented_image = np.zeros_like(binary_image, np.uint8)
            for z, z_slice in enumerate(binary_image[0]):
                segmented_image[0][z] = ski.morphology.label(z_slice, connectivity = 1)
            
            return segmented_image
        except Exception as e:
            raise ImportError(f"failed to load image {path}: {e}")

class LoadImageBinary(LoadImage):
    def __init__(self):
        super().__init__()
        self.name="Load binary Image"
        self.id="load_image_binary"
        self.category="Input/Output"
        self.version="1.0.0"
        self.docs="Loads a binary image given a path (as string) and shape as array of integers defining array dimensions of c, z, y and x in order"
        self.alerts=None
        self.input_image_metadata={}
        self.input_parameter_metadata={"path": ParameterMetadata(data_policy=DataPolicy.ValueString, 
                                                            user_input=True, ui_element="file_open",
                                                                ui_element_options={"extensions":["tif","tiff"],
                                                                                    "default": str(os.path.join(backend_path,"images","test_image_binary.tif" ))}),  
                                    "shape": ParameterMetadata(data_policy=DataPolicy.ValueString, 
                                                                user_input=True,
                                                                ui_element = "text",
                                                                ui_element_options={"default":"ZYX"})}
        self.output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageBinary,
                                                     image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3))}

    def execute(self):
        return super().execute()      
            
class SaveImage(ImageOperation):
        def __init__(self):
            super().__init__(
                name="Save Image",
                id="save_image",
                category="Input/Output",
                version="1.0.0",
                docs="Saves an image given to a path",
                alerts=None,
                input_image_metadata={"input": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                        image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                        image_map=Shape(c=0, z=1, y=2, x=3))}, 
                input_parameter_metadata={"path": ParameterMetadata(data_policy=DataPolicy.ValueString, 
                                                                    user_input=True, 
                                                                    ui_element="file_save",
                                                                    ui_element_options={"extensions":["tif","tiff"],
                                                                                        "default": str(os.path.join(project_root_dir,"output.tif" ))}), 
                }
                )
            

        def execute(self):
            path = self.input_parameter["path"]
            image = self.input_image["input"]

            # check file type
            _, file_type = os.path.splitext(path)
            if file_type != ".tif":
                raise ImportError(f"saving non .tif files not currently implemented")

            # transpose to correct output order for imagej output
            output_image = transpose(value=image,
                                     current_shape=Shape(c=0, z=1, y=2, x=3),
                                     new_shape=Shape(c=1, z=0, y=2, x=3))
            
            try:
                tifffile.imwrite(path, output_image, metadata={'axes': 'ZCYX'},imagej=True)
            except Exception as e:
                raise ExportError(f"failed saving image: {e}")
            
        def save_image(self, image, path):
            self.input_parameter = {"path": path}
            self.input_image = {"input": image}
            try:
                self.run_code()
            except Exception as e:
                raise ImportError(f"failed to save image {path}: {e}")

class SaveData(ImageOperation):
        def __init__(self):
            super().__init__(
                name="Save Data",
                id="save_data",
                category="Input/Output",
                version="3.0.0",
                docs="Saves data as a csv",
                alerts=None,
                input_image_metadata={},
                input_parameter_metadata={"data": ParameterMetadata(data_policy=DataPolicy.DataFrame),
                                          "path": ParameterMetadata(data_policy=DataPolicy.ValueString, 
                                                                    user_input=True, 
                                                                    ui_element="file_save",
                                                                    ui_element_options={"extensions":["csv","txt"],
                                                                                        "default": str(os.path.join(project_root_dir,"data.csv"))}), 
                }
                )
            

        def execute(self):
            path = self.input_parameter["path"]
            data = self.input_parameter["data"]

            # check file type
            _, file_type = os.path.splitext(path)
            if file_type != ".txt" and file_type != ".csv":
                raise ValueError(f"data must be saved as a '.csv' or '.txt'")

            try:
                with open(path, "w") as f:
                    f.write(data.to_csv(lineterminator = "\n"))
            except Exception as e:
                raise ExportError(f"failed saving data: {e}")



start_nodes = ["load_image","load_image_binary","test_load_image_int", "test_load_image_float"]

io_imageoperations = {"load_image": LoadImage(),
                      "save_image": SaveImage(), 
                      "load_image_binary": LoadImageBinary(),
                      "save_data": SaveData()}