import numpy as np
import os
from PIL import Image
from core.error_handling import log
from core.graph_elements import Node
import cv2
from core.constants import project_root_dir, backend_path
from core.image_operation import ImageOperation
from fastapi.encoders import jsonable_encoder
import skimage as ski
lut_folder_location = os.path.join(backend_path, "luts")

zoom_min = 0.1
zoom_max = 10

class FrontendNodeDescription:
    def __init__ (self, id, name, category, docs, alerts ):
        self.id=id
        self.name=name
        self.category=category
        self.ports={}
        self.parameters = {}
        self.docs=docs
        self.alerts=alerts

    def __str__(self):
        return(f"{self.name} - id: {self.id}; category: {self.category}; ports: \n{[str(port) for port in self.ports]}; parameters: \n{[str(parameter) for parameter in self.parameters]};")

class FrontendTypeDescription:
    def __init__ (self, name, color, compatibleWith ):
        self.name=name
        self.color=color
        self.compatibleWith=compatibleWith

class FrontendPortDescription:
    def __init__ (self, name, id, dtype, user_input_method = "", user_input_options = {}, is_input=True):
        self.name=name
        self.id=id
        self.dtype=dtype
        self.is_input=is_input
        self.user_input_method = user_input_method
        self.user_input_options = user_input_options
    
    def __str__(self):
        return(f"     {self.name} - id: {self.id}; data_policy: {self.data_policy}; is_input: {self.is_input}; user_input_method: {self.user_input_method}; user_input_options: {self.user_input_options}")

def create_frontend_node_description(image_operation):
    """ 
    create a FrontendNodeDescription object for the given ImageOperation
    this will be used to send data to the frontend for display in the UI
    """
    # check input is an image_operation
    if not isinstance(image_operation, ImageOperation):
        raise TypeError(f"expected image_operation type, not {type(image_operation)}")

    # if input is an image_operation, all relevant attributes will already have been checked, no need to check again here

    # get data from ImageOperation
    id = image_operation.id
    name = image_operation.name
    category = image_operation.category
    docs = image_operation.docs
    alerts = image_operation.alerts
    ports = []
    parameters = []

    # create FrontendNodeDescription object
    frontend_node_description = FrontendNodeDescription(id, name, category, docs, alerts)

    test_node = Node(image_operation=image_operation, node_id="test_node")
    for port in test_node.input_ports.values():
        if port.metadata.user_input:
            #new_parameter = 
            parameters.append(FrontendPortDescription(id=port.port_id, 
                                                      name=port.port_name, 
                                                      dtype=port.metadata.data_policy.target_class.__name__, 
                                                      is_input=True,
                                                      user_input_method = port.metadata.ui_element,
                                                      user_input_options = port.metadata.ui_element_options if port.metadata.ui_element_options != None else {"options" : "default"}))
        else:
            ports.append(FrontendPortDescription(id=port.port_id, 
                                                 name=port.port_name, 
                                                 dtype=port.metadata.data_policy.target_class.__name__, 
                                                 is_input=True)
        )
    for port in test_node.output_ports.values():
        if port.metadata.user_input:
            parameters.append(FrontendPortDescription(id=port.port_id, 
                                                      name=port.port_name, 
                                                      dtype=port.metadata.data_policy.target_class.__name__, 
                                                      is_input=False)
        )
        else:
            ports.append(FrontendPortDescription(id=port.port_id, 
                                                 name=port.port_name, 
                                                 dtype=port.metadata.data_policy.target_class.__name__, 
                                                 is_input=False)
        )
    frontend_node_description.ports = ports
    frontend_node_description.parameters = parameters

    # checks that the description is serialisable for transmission to frontend - protects against hard to find issues when attempting to send via FastAPI
    try:
        jsonable_encoder(frontend_node_description)
    except Exception as e:
        raise ValueError(f"FrontendNodeDescription for '{image_operation.id}' contains non-JSON-serialisable data: {e}")

    return frontend_node_description

def import_luts(logger = [], path = lut_folder_location):
    lut_list = {}
    # get all files in lut folder
    files = os.listdir(path)

    # loop through files
    for file in files:
        name, extension = os.path.splitext(file)
        # check file is a png
        if extension != ".png":
            log(logger,ImportError,f"lut file not imported as not .png: '{file}'",None,"import_luts",str(file))
            continue

        # open file
        try:
            import_lut = Image.open(os.path.join(path, file))
        except Exception as e:
            log(logger,ImportError,f"lut file could not be opened '{file}': {e}",None,"import_luts",str(file))
            continue

        if import_lut.mode != 'RGB':
            log(logger,ImportError,f"lut file not 8-bit RGB image: '{file}'",None,"import_luts",str(file))
            continue

        # convert to np.array
        new_lut = np.array(import_lut)
        # input will be shape (1,256,3), so remove fist dimension
        new_lut = np.squeeze(new_lut, axis = 0)

        # check shape is correct
        if new_lut.shape != (256, 3):
            log(logger,ImportError,f"\nlut '{file}' discarded as not correct shape: {new_lut.shape}",None,"import_luts",str(file))
            continue

        # convert file name to user-visible name by replacing _ with space and converting to sentence case
        name = name.replace("_", " ").capitalize()

        # add to lut_list dictionary
        lut_list[name] = new_lut

    return lut_list

def create_image(input_image, overlay_image, overlay_lut = "Red", luts_input = None, z=0, centre_y=0, centre_x=0, zoom=1.0,canvas_x=512,canvas_y=512):
    # inputs:
    #   input_image: np.ndarray of np.uint in format CZYX
    #   luts: dictionary of form {channel: lut_name} where channel is an integer representing an input_image channel number and lut_name is a key from lut_lists
    #   top: for panning, y value of top of image to be generated as an int
    #   left: for panning, x value of left of image to be generated as an int
    #   zoom: how zoomed in the image is as a float

    """ERROR HANDLING - Exceptions raised on errors creating the base image, not on creating overlay. If overlay creation fails, aims to return
    non-overlaid image."""
    # tracks status of overlay - if its not "", somethings gone wrong, but still want to try to generate basic image
    overlay_status = ""

    """check input types"""
    # check input image is an np.array of np.uint8
    if not isinstance(input_image, np.ndarray):
        raise TypeError(f"expected input_image as np.ndarray, not {type(input_image)}")
    if input_image.dtype != np.uint8:
        raise TypeError(f"expected input_image as np.ndarray of np.uint8, not {input_image.dtype}")

    # check overlay image is an np.array of np.uint8
    if overlay_image is not None:
        if not isinstance(overlay_image, np.ndarray):
            overlay_status = f"cannot create overlay, expected overlay as np.ndarray, not {type(input_image)}"
        elif overlay_image.dtype != np.uint8:
            overlay_status = f"cannot create overlay, expected overlay as np.ndarray of np.uint8, not {input_image.dtype}"
    
    # get dimension sizes of input_image
    image_size_c, image_size_z, image_size_y, image_size_x = input_image.shape
    image_size = {"c": image_size_c,
                  "z": image_size_z,
                  "y": image_size_y,
                  "x": image_size_x}

    # if overlay is needed and no overlay errors presented, get dimensions sizes of overlay_image and check against input_image
    if overlay_image is not None and overlay_status == "":
        # get dimension sizes of input_image
        overlay_image_size_c, overlay_image_size_z, overlay_image_size_y, overlay_image_size_x = overlay_image.shape
        if (image_size_z != overlay_image_size_z):
            overlay_status = f"error creating overlay: overlay Z ('{overlay_image_size_z}') does not match image Z ('{image_size_z}')"
        elif (image_size_y != overlay_image_size_y):
            overlay_status = f"error creating overlay: overlay Z ('{overlay_image_size_y}') does not match image Z ('{image_size_y}')"
        elif (image_size_x != overlay_image_size_x):
            overlay_status = f"error creating overlay: overlay Z ('{overlay_image_size_x}') does not match image Z ('{image_size_x}')"
                

    # Define lut dictionary for each channel
    luts = {}
    # load LUTs
    loaded_luts = import_luts()

    # set default LUTs
    default_luts = {0:loaded_luts["Magenta hot"],
                    1:loaded_luts["Cyan hot"],
                    2:loaded_luts["Yellow"],
                    3:loaded_luts["Greys"],
                    4:loaded_luts["Magenta hot"],
                    5:loaded_luts["Cyan hot"]}

    # check overlay_lut is loaded_luts key
    if overlay_image is not None and overlay_lut not in loaded_luts.keys():
        overlay_status = f"Overlay LUT ('{overlay_lut}') not in list of loaded LUTs"

    # if no luts_input, set LUTs as default LUTs
    if not luts_input:
        for c in range(image_size_c):
            luts[c] = default_luts[c]
    # if luts_input is a dictionary, check keys integer channel values within acceptable range, check values are all loaded_luts keys, then set luts dictionary to
    # each channel value
    elif isinstance(luts_input,dict):
        for key, value in luts_input.items():
            if not isinstance(key, int):
                raise TypeError(f"expected luts_input keys as integers, not '{type(key)}'")
            if key < 0 or key > image_size_c:
                raise ValueError(f"luts_input dictionary contains out of range key: {key}") 
            if not isinstance(value, str):
                raise TypeError(f"expected luts_input values as strings, not '{type(value)}'")
            if value not in loaded_luts.keys():
                raise ValueError(f"expected luts_input values as LUT id, not '{value}'") 
        for c in range(image_size_c):
            luts[c] = luts_input[c]

    # if luts_input is a string, check its in loaded_luts keys and set all channel luts to that LUT
    elif isinstance(luts_input, str):
        if luts_input in loaded_luts.keys():
            for c in range(image_size_c):
                luts[c] = loaded_luts[luts_input]
        else:
            raise ValueError(f"expected luts_input as LUT id, not '{luts_input}'") 
        
    # if its not a string or a dictionary, return a type error
    else:
        raise TypeError(f"expected luts_input as dictionary or string, not {type(input_image)}") 

    # check centre_y and centre_x integers within expected range
    # Limit values to within range of 0 - dimension_max
    if not isinstance(centre_y, (int, np.integer)):
        raise TypeError(f"expected centre_y as integer, not {type(centre_y)}")
    if centre_y < 0 or centre_y > image_size_y:
        #centre_y = max(0, min(centre_y,image_size_y))
        raise ValueError(f"centre_y out of range for image size")
    if not isinstance(centre_x, (int, np.integer)):
        raise TypeError(f"expected centre_x as integer, not {type(centre_x)}")
    if centre_x < 0 or centre_x > image_size_x:
        #centre_x = max(0, min(centre_x,image_size_x))
        raise ValueError(f"centre_x out of range for image size")
    
    # check zoom is a float within min, max zoom values and is not < 0
    if not isinstance(zoom, (float,np.floating)):
        raise TypeError(f"expected zoom as float, not {type(zoom)}")
    if zoom <= 0:
        raise ValueError(f"zoom cannot be 0 or less, got {zoom}")
    if zoom < zoom_min:
        raise ValueError(f"zoom less than minimum allowed value: {zoom} < {zoom_min}")
    if zoom > zoom_max:
        raise ValueError(f"zoom greater than maximum allowed value: {zoom} > {zoom_max}")

    # check z is an integer and within dimensions of image
    if not isinstance(z, (int, np.integer)):
        raise TypeError(f"expected z as integer, not {type(z)}")
    if z < 0 or z > (image_size_z - 1):
        raise ValueError(f"z outside image dimensions: {z} must be greater than 0 and less than {image_size_z - 1}")

    """add overlay"""
    if overlay_image is not None and overlay_status == "":
        # create new channel for overlay, of size 1xZYX
        overlay = np.zeros([1,image_size_z,image_size_y,image_size_x], np.uint8)
        try:
            # loop through zs, getting segment boundaries
            for channel in overlay_image:
                for z_n, slice in enumerate(channel):
                    labels = ski.segmentation.find_boundaries(slice,mode='thick')
                    overlay[0][z_n] = labels*255
            # concantenate overlay channel to the end of input_image
            input_image = np.concatenate([input_image, overlay])


            # increase image_size_c by 1
            image_size_c += 1
            
        except Exception as e:
            overlay_status = f"Could not add overlay: {e}"

        if overlay_status == "":
            # if everything has gone smoothly, add overlay lut to lut list as extra channel
            luts[image_size_c-1] = loaded_luts[overlay_lut]


    """shape image"""
    # reduce to required z slices
    input_image = input_image[:,z,:,:]

    # adjust viewport dimension by zoom (and adjust to avoid odd values):
    viewport_size_y = int(canvas_y / zoom)                     
    viewport_size_y = viewport_size_y if viewport_size_y % 2 == 0 else viewport_size_y - 1
    viewport_size_x = int(canvas_x / zoom)
    viewport_size_x = viewport_size_x if viewport_size_x % 2 == 0 else viewport_size_x - 1

    # position viewport if viewport is smaller than image dimension 
    # want to make sure viewport doesn't go past edge of the image 
    # if viewport is larger or equal to image, the image will just be centred
    viewport_actual_centre_y = centre_y
    half_viewport_size_y = viewport_size_y // 2                                        
    if viewport_size_y < image_size_y:                                                  
        if centre_y + half_viewport_size_y > image_size_y:                              
            viewport_actual_centre_y = image_size_y - half_viewport_size_y              
        elif centre_y - half_viewport_size_y < 0:
            viewport_actual_centre_y = half_viewport_size_y

    # likewise for x dimension
    viewport_actual_centre_x = centre_x
    half_viewport_size_x = viewport_size_x // 2
    if viewport_size_x < image_size_x:
        if centre_x + half_viewport_size_x > image_size_x:
            viewport_actual_centre_x = image_size_x - half_viewport_size_x
        elif centre_x - half_viewport_size_x < 0:
            viewport_actual_centre_x = half_viewport_size_x
   
    # calculate region of image to be extracted
    # if y dimension for viewport is bigger than image, get whole image then pad
    # extracted rgb image size limited to size of input image
    if viewport_size_y >= image_size_y:                                         
        start_y = 0
        end_y = image_size_y
        rgb_size_y = image_size_y
        y_pad = (viewport_size_y - image_size_y)//2
    # if y dimension for viewport is smaller than image, get image on either side of viewport centre and don't pad
    # extracted rgb image size matches size of viewport
    elif viewport_size_y < image_size_y:
        start_y = viewport_actual_centre_y - half_viewport_size_y               
        end_y = start_y + viewport_size_y                                       
        rgb_size_y = end_y - start_y                                            
        y_pad = 0

    # likewise for x dimension
    if viewport_size_x >= image_size_x:
        start_x = 0
        end_x = image_size_x
        rgb_size_x = image_size_x
        x_pad = (viewport_size_x - image_size_x) // 2
    elif viewport_size_x < image_size_x:
        start_x = viewport_actual_centre_x - half_viewport_size_x
        end_x = start_x + viewport_size_x
        rgb_size_x = end_x - start_x
        x_pad = 0

    # create np.array for extraction
    # created as uint16 to avoid issues with values over 255
    rgb_image = np.zeros((rgb_size_y, rgb_size_x, 3), np.uint16)

    # loop through each channel and lut
    for channel, lut in luts.items():
        # get lut values for region of input image to be grabbed (as uint16 to avoid issues with values over 255)
        lut_mapped = lut[input_image[channel, start_y:end_y, start_x:end_x]].astype(np.uint16)
        # add each channel lut_map to rgb image and clip to 255
        rgb_image = np.clip(rgb_image + lut_mapped, 0, 255)
    # pad as required
    rgb_image = np.pad(rgb_image, pad_width=((y_pad, y_pad), (x_pad, x_pad), (0,0)))
    # return to uint8
    rgb_image = rgb_image.astype(np.uint8)

    # resize rgb_image given zoom value
    if zoom > 1:
        rgb_image = cv2.resize(rgb_image, (canvas_x, canvas_y), interpolation=cv2.INTER_NEAREST)
    elif zoom < 1:
        rgb_image = cv2.resize(rgb_image, (canvas_x, canvas_y), interpolation=cv2.INTER_AREA)
    else:
        rgb_image = cv2.resize(rgb_image, (canvas_x, canvas_y))


    return rgb_image, image_size, overlay_status

    
        

