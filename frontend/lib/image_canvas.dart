import 'dart:typed_data';
import 'package:frontend/notifiers.dart';
import 'package:flutter/material.dart';
import 'dart:convert';
import 'app_http.dart';


/*
LOCK IMAGE LOGIC:
* Each canvas has its own "Lock Image" button.
* When pressed, the button calls onLockImage().
    * Button is a visible toggle
* This communicates with the API, giving it the identifier of that canvas (left or right) and the current node/port.
* The API then saves the entire output image (all channels, all z-slinces) to a dictionary (with key the canvas identifier)
* On changing anything to do with that node (z-slice, channels, zoom, pan) the API checks if the canvas is locked.
* If the canvas is locked (defined by dictionary key matching current canvas identifier being present), 
  it uses the saved image to generate a new image for the frontend.
* Once the canvas is unlocked, the key for that canvas is removed from the dictionary.

TODO:
* DONE - Create "Lock Image" button.
* DONE - update getImageData() to carry canvas identifier.
* DONE - create onLockImage() function
* unit test onLockImage() function
* DONE - create API response to onLockImage()
* DONE - unit test API response to onLockImage()
* DONE - Update API get_image() function to check for locked canvas
* DONE - unit test API get_image() function changes
* Update specification with logic
*/
class ImageData {
  late int zMax;
  late int cMax;
  late Uint8List imageBytes;

  ImageData.fromDict(Map<String, dynamic> json) {
    zMax = (json['z_max'] as int?) ?? 0;
    cMax = (json['c_max'] as int?) ?? 0;
    imageBytes = base64Decode(json['image_bytes']);
  }
}

class ImageCanvas extends StatefulWidget {
  final ImageStateController imageController;
  const ImageCanvas({super.key, required this.imageController});
  @override
    State<ImageCanvas> createState() => _ImageCanvasState();
}
class _ImageCanvasState extends State<ImageCanvas> {
  // Safe: Handled once per page lifecycle
  int _z = 0;
  int _c = 0;
  int _centre_y = 256;
  int _centre_x = 256;
  double _zoom = 1.0;
  bool _isLocked = false;

  Future <ImageData> getImageData(String nodeID, String portID, int z, int c, int centreX, int centreY, double zoom) async {
    final response = await http.post(
    Uri.parse('http://127.0.0.1:8000/image'),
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
      "canvas_id": widget.imageController.canvasID}),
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
        throw Exception('Failed to load image data');
      }
    }
    else 
    {
      throw Exception('Failed to load image data');
    }
  }

  Future<void> onLockImage() async 
  { 
    var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/lock_image'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode({
        "is_locked": _isLocked, 
        "canvas_id": widget.imageController.canvasID, 
        "node_id": widget.imageController.nodeID, 
        "port_id": widget.imageController.portID}),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);
      if (responseDecode["status"] == "failed")
      {
        _isLocked = !_isLocked;
      }
    }
    else
    {
      _isLocked = !_isLocked;
    }

  }

  late Future<ImageData> _imageFuture;
  @override
  void initState() {
    super.initState();
    _imageFuture = widget.imageFuture ?? getImageData(widget.imageController.NodeID ?? "", widget.imageController.PortID ?? "", _z, _c, _centre_x, _centre_y, _zoom);
  }
  @override
  void didUpdateWidget(covariant ImageCanvas oldWidget) {
    super.didUpdateWidget(oldWidget);
    _imageFuture = widget.imageFuture ?? getImageData(widget.imageController.NodeID ?? "", widget.imageController.PortID ?? "", widget.imageController.Z ?? 0, _c, _centre_x, _centre_y, _zoom);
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
              return Center(child: Stack(
                children: [
                  Image.memory(snapshot.data!.imageBytes, width: 512, height: 512, gaplessPlayback: true,),
                  IconButton(
                    onPressed: () {
                      setState(() {
                        _isLocked = !_isLocked;
                        onLockImage();
                      });
                    }, 
                    style: ButtonStyle(
                      backgroundColor:WidgetStateProperty.all(Colors.grey.shade100), 
                      shape: WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)))), 
                    icon: Icon(_isLocked ? Icons.lock : Icons.lock_open, color: Colors.grey.shade800,)),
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
                          widget.imageController.updateImageSelection(widget.imageController.nodeID!, widget.imageController.portID!, value.toInt()-1);
                          });
                        }
                        )
                      )
                    )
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