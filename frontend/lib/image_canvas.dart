import 'dart:math';
import 'dart:typed_data';
import 'package:frontend/notifiers.dart';
import 'package:flutter/material.dart';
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
}

  Future <ImageData> getImageData(String nodeID, String portID, String canvasID, int z, int c, int centreX, int centreY, double zoom) async {
    var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/image'),
    headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
    body: json.encode({
      "node": nodeID, 
      "port": portID, 
      "z": z, 
      "c": c, 
      "centre_x": centreX, 
      "centre_y": centreY, 
      "zoom": zoom,
      "canvas_id": canvasID}),
    );
    if (response.statusCode == 200) 
    {
      var responseDecode = json.decode(response.body) as Map<String, dynamic>;
      if (responseDecode["status"] == "completed" )
      {
        final receivedImageData = ImageData.fromDict(responseDecode);
        return receivedImageData;
      }
      else
      {
        errorController.popDialog("Error", "API failed to generate image data, with the following error messages: \n${responseDecode["error"].join("\n")}");
        throw Exception('Failed to load image data');
      }
    }
    else 
    {
      errorController.popDialog("Error", "Connection failed on generate image data");
      throw Exception('Failed to load image data');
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
  int _c = 0;
  late Future<ImageData> _imageFuture;
  @override
  void initState() {
    super.initState();
    _imageFuture = widget.imageFuture ?? getImageData(widget.imageController.nodeID ?? "", widget.imageController.portID ?? "", widget.imageController.canvasID ?? "", widget.imageController.Z ?? 0, _c, widget.imageController.xCentre, widget.imageController.yCentre, widget.imageController.zoom);
  }
  @override
  void didUpdateWidget(covariant ImageCanvas oldWidget) {
    super.didUpdateWidget(oldWidget);
    _imageFuture = widget.imageFuture ?? getImageData(widget.imageController.nodeID ?? "", widget.imageController.portID ?? "",  widget.imageController.canvasID ?? "", widget.imageController.Z ?? 0, _c, widget.imageController.xCentre, widget.imageController.yCentre, widget.imageController.zoom);
    }

  double _currentSliderValue = 1;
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
                  
                      },
                      // on double tap, zoom in and move centre
                      onDoubleTapDown:(TapDownDetails details)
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
                      },
                      // on right click, zoom out and move centre
                      onSecondaryTapDown:(TapDownDetails details)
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
                      },
                    child:
                      Image.memory(snapshot.data!.imageBytes, width: widget.canvasWidth, height: widget.canvasHeight, gaplessPlayback: true,)),
                    // slider
                    if (snapshot.data!.zMax != 1)
                      Positioned(bottom:0, left:0, right:0, child: Opacity(
                        opacity: 0.3,
                        child: Slider(
                          activeColor: Colors.grey.shade100,
                          max: snapshot.data!.zMax.toDouble(),
                          min: 1,
                          divisions: snapshot.data!.zMax,
                          value:_currentSliderValue,
                          onChanged: (double value)
                          {
                            setState(() 
                            {
                            _currentSliderValue = value;
                            // updates imageSelection to current port and node and slider value for z.
                            widget.imageController.updateImageSelection(widget.imageController.nodeID!, widget.imageController.portID!, value.toInt()-1);
                            });
                          }
                          )
                        )
                      ),
                    // row for zoom buttons
                    Positioned(right: 5, top: 5, child: 
                      Row(mainAxisAlignment: MainAxisAlignment.end, spacing: 5.0, children:
                      [                 
                        IconButton(
                          key: Key('fit_button_${widget.imageController.canvasID}'),
                          onPressed: () {
                            setState(() {
                              final yMax = snapshot.data!.yMax;
                              final xMax = snapshot.data!.xMax;
                              // updates imageController zoom to fit the largest of the images x or y dimensions to the canvas size
                              widget.imageController.updateZoom(newZoom: yMax > xMax ? widget.canvasHeight/yMax : widget.canvasWidth/xMax);
                            });
                          }, 
                          style: ButtonStyle(
                            backgroundColor:WidgetStateProperty.all(Colors.grey.shade100), 
                            shape: WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)))), 
                          icon: Icon(Icons.fit_screen, color: Colors.grey.shade800,)),

                        IconButton(
                          key: Key('1x_button_${widget.imageController.canvasID}'),
                          onPressed: () {
                            setState(() {
                              // updates imageController zoom to 1.0x
                              widget.imageController.updateZoom(newZoom: 1.0);
                            });
                          }, 
                          style: ButtonStyle(
                            backgroundColor:WidgetStateProperty.all(Colors.grey.shade100), 
                            shape: WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)))), 
                          icon: Icon(Icons.one_x_mobiledata, color: Colors.grey.shade800,)),
                          
                        IconButton(
                          key: Key('lock_button_${widget.imageController.canvasID}'),
                          onPressed: () {
                            setState(() {
                              if (widget.imageController.nodeID != null && widget.imageController.portID != null && widget.imageController.canvasID != null)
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