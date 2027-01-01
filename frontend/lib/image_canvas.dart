import 'dart:async';
import 'dart:math';
import 'dart:typed_data';
import 'package:frontend/notifiers.dart';
import 'package:material_ui/material_ui.dart';
import 'dart:convert';
import 'app_http.dart';


class ImageData {
  late int zMax;
  late int cMax;
  late int yMax;
  late int xMax;
  late Uint8List imageBytes;

  ImageData.fromDict(Map<String, dynamic> json) {
    zMax = (json['z_max'] as int?) ?? 0;
    cMax = (json['c_max'] as int?) ?? 0;
    yMax = (json['y_max'] as int?) ?? 0;
    xMax = (json['x_max'] as int?) ?? 0;
    imageBytes = base64Decode(json['image_bytes']);
  }

  ImageData.blankImage({int maxZ = 1, int maxC = 1, int maxY = 512, int maxX = 512 }) {
    zMax = maxZ;
    cMax = maxC;
    yMax = maxY;
    xMax = maxX;
    // code for 1x1 black PNG
    imageBytes = base64Decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGNgYGAAAAAEAAH2FzhVAAAAAElFTkSuQmCC',
  );
  }
}

  Future <ImageData> getImageData(
    { required ImageStateController canvasController,
      required int canvasX, 
      required int canvasY}) async 
  {
    if (canvasController.nodeID != "" && canvasController.portID !="")
    {
      var response = await AppHttp.client.post(
        Uri.parse('${AppHttp.baseUrl}/image'),
      headers: <String, String>{
          'Content-Type': 'application/json; charset=UTF-8',
        },
      body: json.encode({
        "node": canvasController.nodeID, 
        "port": canvasController.portID,
        "overlay": canvasController.overlay,
        "overlay_node_id": canvasController.overlayNodeID,
        "overlay_port_id": canvasController.overlayPortID,
        "z": canvasController.z, 
        "c": canvasController.c,
        "canvas_x": canvasX,
        "canvas_y": canvasY,
        "centre_x": canvasController.xCentre, 
        "centre_y": canvasController.yCentre, 
        "zoom": canvasController.zoom,
        "canvas_id": canvasController.canvasID}),
      );
      // if connection completes sucessfully
      if (response.statusCode == 200) 
      {
        // get response
        var responseDecode = json.decode(response.body) as Map<String, dynamic>;

        // check image creation status return
        // if "completed", set isMock to false (real image) and return receivedImageData
        if (responseDecode["status"] == "completed" )
        {
          final receivedImageData = ImageData.fromDict(responseDecode);
          canvasController.isMock = false;
          canvasController.image = receivedImageData.imageBytes;
          return receivedImageData;
        }
        // if "overlay_failed" then an image was generated without a requested overlay.
        // turn off canvasController.overlay, pop an error dialogue, set isMock to false (real image)
        // and return receivedImageData (image without overlay)
        else if (responseDecode["status"] == "overlay_failed")
        {
          List<String> errorDetails = List<String>.from(responseDecode['error']);
          canvasController.overlay = false;
          errorController.popDialogue("Error", "Overlay could not be shown.", errorDetails);
          final receivedImageData = ImageData.fromDict(responseDecode);
          canvasController.isMock = false;
          canvasController.image = receivedImageData.imageBytes;
          return receivedImageData;
        }
        // else (should be status as "failed") no image was sucessfully created
        // pop error dialogue, set mock to true, overlay to false and return a blank image.
        else
        {
          List<String> errorDetails = List<String>.from(responseDecode['error']);
          errorController.popDialogue("Error", "Image data can't be loaded.", errorDetails);
          canvasController.isMock = true;
          canvasController.overlay = false;
          return ImageData.blankImage(maxC: canvasController.c, maxZ: canvasController.z, maxX: canvasX, maxY: canvasY);
        }
      }
      else 
      {
        errorController.popDialogue("Error", "Connection failed on generate image data.",[]);
        canvasController.isMock = true;
        return ImageData.blankImage(maxC: canvasController.c, maxZ: canvasController.z, maxX: canvasX, maxY: canvasY);
      }
    }
    else
    {
      canvasController.isMock = true;
      return ImageData.blankImage(maxC: canvasController.c, maxZ: canvasController.z, maxX: canvasX, maxY: canvasY);
    }
  }


class ImageCanvas extends StatefulWidget {
  final ImageStateController imageController;
  final Future<ImageData>? imageFuture;

  // default heigh and width of canvas
  final double canvasWidth = 512;
  final double canvasHeight = 512;

  // list of zoom values that are iterated through on zooming in or out
  final List<double> zoomLevels = [0.1,0.11,0.14,0.17,0.2,0.25,0.29,0.33,0.4,0.5,0.67,0.8,1.0,1.25,1.5,2,2.5,3,3.5,4,5,6,7,8,9,10];
  
  ImageCanvas({
    super.key, 
    required this.imageController, 
    this.imageFuture
  });
  @override
    State<ImageCanvas> createState() => _ImageCanvasState();
}

class _ImageCanvasState extends State<ImageCanvas> {
  late Future<ImageData> _imageFuture;


  @override
  void initState() {
    super.initState();
    _imageFuture = widget.imageFuture ?? 
    getImageData(
      canvasController: widget.imageController,
      canvasX: widget.canvasHeight.toInt(),
      canvasY: widget.canvasWidth.toInt());
  }

  @override
  void dispose()
  {
    _trailingTimer?.cancel();
    super.dispose();
  }

  @override
  void didUpdateWidget(covariant ImageCanvas oldWidget) {
    super.didUpdateWidget(oldWidget);
      _imageFuture = widget.imageFuture ?? getImageData(
      canvasController: widget.imageController,
      canvasX: widget.canvasHeight.toInt(),
      canvasY: widget.canvasWidth.toInt());
    }

  // set up slider, current value and debounce timer variables
  double _currentSliderValue = 1;
  int debounceTimer = 0;
  int debounceBufferTime = 125;
  Timer? _trailingTimer;

  // function to update imageController z value if required
  void updateOnSlider (double value)
  {
    final newZ = value.toInt() - 1;
    if (newZ != widget.imageController.z)
    {
      widget.imageController.updateImageSelection(
      nodeID: widget.imageController.nodeID, 
      portID: widget.imageController.portID,
      z: value.toInt()-1,
      overlay: widget.imageController.overlay,
      overlayNodeID: widget.imageController.overlayNodeID,
      overlayPortID: widget.imageController.overlayPortID);
    }
  }
  @override
  Widget build(BuildContext context) {
  return Center(
      child: FutureBuilder(
        future: _imageFuture,
        builder: (context, snapshot) {
            if (snapshot.hasError) 
            {
              return Text('Error: ${snapshot.error}');
            } 
            else if (snapshot.hasData) 
            {
              // get data from snapshot
              return Center(
                child: Stack(
                  children: [
                    // image
                    GestureDetector(
                      // on single tap, move centre
                      onTapUp:(TapUpDetails details)
                      {
                        if (widget.imageController.isMock == false) // if the image displayed is not a mock image
                        {
                          // get offset from current centre and divide by zoom
                          final Offset localPos = details.localPosition;
                          final currentCentreX = widget.imageController.xCentre;
                          final currentCentreY = widget.imageController.yCentre;
                          final int distanceFromCentreX = ((localPos.dx - widget.canvasWidth/2)/widget.imageController.zoom).toInt(); 
                          final int distanceFromCentreY = ((localPos.dy - widget.canvasHeight/2)/widget.imageController.zoom).toInt();
                          int newCentreX = max(0, min(currentCentreX + distanceFromCentreX, snapshot.data!.xMax));
                          int newCentreY = max(0, min(currentCentreY + distanceFromCentreY, snapshot.data!.yMax));

                          //call update centre 
                          widget.imageController.updateCentre(newCentreX: newCentreX, newCentreY: newCentreY);
                        }
                  
                      },
                      // on double tap, zoom in and move centre
                      onDoubleTapDown:(TapDownDetails details)
                      {
                        if (widget.imageController.isMock == false) // if the image displayed is not a mock image
                        {
                          final Offset localPos = details.localPosition;
                          final currentCentreX = widget.imageController.xCentre;
                          final currentCentreY = widget.imageController.yCentre;
                          final int distanceFromCentreX = ((localPos.dx - widget.canvasWidth/2)/widget.imageController.zoom).toInt(); 
                          final int distanceFromCentreY = ((localPos.dy - widget.canvasHeight/2)/widget.imageController.zoom).toInt(); 
                          int newCentreX = max(0, min(currentCentreX + distanceFromCentreX, snapshot.data!.xMax));
                          int newCentreY = max(0, min(currentCentreY + distanceFromCentreY, snapshot.data!.yMax));
                          // if the current zoom is a value in zoomLevels, moves up one in the zoomLevels list (unless the end of the lsit has been reached)
                          // If the current zoom isn't in zoom levels, uses the first zoom in zoomLevels greater than zoom
                          try
                          {
                            widget.imageController.updateZoomAndCentre(
                              newCentreX: newCentreX, 
                              newCentreY: newCentreY, 
                              newZoom: widget.zoomLevels.contains(
                                      widget.imageController.zoom) ?
                                      widget.zoomLevels[widget.zoomLevels.indexOf(widget.imageController.zoom) + 1] : 
                                      widget.zoomLevels.firstWhere((item) => item > widget.imageController.zoom));
                          }
                          on RangeError {
                            widget.imageController.updateCentre(newCentreX: newCentreX, newCentreY: newCentreY);
                          }
                        }
                      },
                      // on right click, zoom out and move centre
                      onSecondaryTapDown:(TapDownDetails details)
                      {
                        if (widget.imageController.isMock == false) // if the image displayed is not a mock image
                        {
                          final Offset localPos = details.localPosition;
                          final int distanceFromCentreX = ((localPos.dx - widget.canvasWidth/2)/widget.imageController.zoom).toInt(); 
                          final int distanceFromCentreY = ((localPos.dy - widget.canvasHeight/2)/widget.imageController.zoom).toInt();
                          int newCentreX = max(0, min(widget.imageController.xCentre + distanceFromCentreX, snapshot.data!.xMax));
                          int newCentreY = max(0, min(widget.imageController.yCentre + distanceFromCentreY, snapshot.data!.yMax)); 

                          // on right click, if the current zoom is in zoomLevels, moves down one in the zoomLevels list
                          // (unless the end of the list has been reached). If the current zoom isn't in zoom levels, 
                          // uses the last zoom in zoomLevels lower than zoom
                          try
                          {
                            widget.imageController.updateZoomAndCentre(
                              newCentreX: newCentreX,
                              newCentreY: newCentreY,
                              newZoom: widget.zoomLevels.contains(widget.imageController.zoom) ?
                                      widget.zoomLevels[widget.zoomLevels.indexOf(widget.imageController.zoom) - 1] : 
                                      widget.zoomLevels.lastWhere((item) => item < widget.imageController.zoom));
                          }
                          on RangeError {
                            widget.imageController.updateCentre(newCentreX: newCentreX, newCentreY: newCentreY);
                          }
                        }
                      },
                    child:
                      Image.memory(
                        snapshot.data!.imageBytes, 
                        width: widget.canvasWidth, 
                        height: widget.canvasHeight, 
                        gaplessPlayback: true,
                        fit: BoxFit.fill, // this stretches the image to the canvas size - the image should always be the canvas size, but be aware it might cause problems
                        )),
                    // slider
                    if (snapshot.data!.zMax > 1 && !widget.imageController.isMock)
                      Positioned(bottom:0, left:0, right:0, child: Opacity(
                        opacity: 0.3,
                        child: Slider(
                          activeColor: Colors.grey.shade100,
                          max: snapshot.data!.zMax.toDouble(),
                          min: 1,
                          divisions: snapshot.data!.zMax-1,
                          value:(_currentSliderValue <= snapshot.data!.zMax.toDouble() && _currentSliderValue >= 1) ? _currentSliderValue : 1,
                          onChanged: (double value)
                          {
                            final int currentTime = DateTime.now().millisecondsSinceEpoch;
                            setState(() 
                            {
                              _currentSliderValue = value;
                            });
                            _trailingTimer?.cancel();
                            // if more than debounceBufferTime has elapsed since last update, update and reset debounceTimer
                            if ((currentTime - debounceTimer) > debounceBufferTime)
                            {
                              // update z to value
                              updateOnSlider(value);
                              debounceTimer = DateTime.now().microsecondsSinceEpoch;
                            }
                            else
                            {
                              // set a timer, if the slider is held beyond that timer without more changes, update the image
                              _trailingTimer = Timer( Duration(milliseconds: debounceBufferTime),
                                () => updateOnSlider(value));
                            }
                          },
                          // when slider is released update image
                          onChangeEnd: (double value) 
                          {
                            setState(() 
                            {
                              _currentSliderValue = value;
                              updateOnSlider(value);
                              _trailingTimer?.cancel();
                            });
                          },)
                        )
                      ),
                    // row for control buttons
                    Positioned(right: 5, top: 5, child: 
                      Row(mainAxisAlignment: MainAxisAlignment.end, spacing: 5.0, children:
                      [       
                        // zoom to fit button          
                        IconButton(
                          key: Key('fit_button_${widget.imageController.canvasID}'),
                          onPressed: () {
                            setState(() {
                              if (widget.imageController.isMock == false) 
                              {
                                final yMax = snapshot.data!.yMax;
                                final xMax = snapshot.data!.xMax;
                                // updates imageController zoom to fit the largest of the images x or y dimensions to the canvas size
                                widget.imageController.updateZoom(newZoom: yMax > xMax ? widget.canvasHeight/yMax : widget.canvasWidth/xMax);
                              }
                            });
                          }, 
                          style: ButtonStyle(
                            backgroundColor:WidgetStateProperty.all(Colors.grey.shade100), 
                            shape: WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)))), 
                          icon: Icon(Icons.fit_screen, color: Colors.grey.shade800,)),
                        // 1x zoom button
                        IconButton(
                          key: Key('1x_button_${widget.imageController.canvasID}'),
                          onPressed: () {
                            setState(() {
                              // updates imageController zoom to 1.0x
                              if (widget.imageController.isMock == false) {
                                widget.imageController.updateZoom(newZoom: 1.0);}
                            });
                          }, 
                          style: ButtonStyle(
                            backgroundColor:WidgetStateProperty.all(Colors.grey.shade100), 
                            shape: WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)))), 
                          icon: Icon(Icons.one_x_mobiledata, color: Colors.grey.shade800,)),
                        // lock image button
                        IconButton(
                          key: Key('lock_button_${widget.imageController.canvasID}'),
                          onPressed: () {
                            setState(() {
                              if (widget.imageController.isMock == false) 
                              {
                                widget.imageController.isLocked = !widget.imageController.isLocked;
                                widget.imageController.onLockImage();
                              }
                            });
                          }, 
                          style: ButtonStyle(
                            backgroundColor:WidgetStateProperty.all(Colors.grey.shade100), 
                            shape: WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)))), 
                          icon: Icon(widget.imageController.isLocked ? Icons.lock : Icons.lock_open, color: Colors.grey.shade800,)),
                      ]))
                ] ));
            }
            else 
            {
              return const Text('No data available');
            } 
          },
        )

    );
  } 
}