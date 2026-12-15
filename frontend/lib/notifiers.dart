import 'package:flutter/material.dart';
import 'dart:convert';
import 'app_http.dart';


// imageStateController exists to notify listeners controlling ImageCanvas widgets to update when changing the selected image source, zoom, z-slice etc,
// and to handle ImageCanvas lock status
class ImageStateController extends ChangeNotifier 
{
  String nodeID = "";
  String portID = "";
  int z = 0;
  int c = 1;
  double zoom = 1.0;
  int xCentre = 256;
  int yCentre = 256;
  bool isLocked = false;
  bool isMock = true; // set when canvas is showign a mock image (no data to show following instantiation or error) - does not allow zooming or panning etc
  final String? canvasID;

  ImageStateController({required this.canvasID});

  void updateImageSelection(String nodeID, String portID, int z)
  {
    this.nodeID = nodeID; 
    this.portID = portID; 
    this.z = z;
    notifyListeners();
  }

  void updateZoom({required double newZoom})
  {
    zoom = newZoom;
    notifyListeners();
  }

  void updateCentre({required int newCentreX, required int newCentreY})
  {
    
    xCentre = newCentreX;
    yCentre = newCentreY;
    notifyListeners();
  }

  void updateZoomAndCentre({required int newCentreX, required int newCentreY, required double newZoom})
  {
    xCentre = newCentreX;
    yCentre = newCentreY;
    zoom = newZoom;
    notifyListeners();
  }
  
  Future<void> onLockImage() async 
  { 
    var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/lock_image'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode({
        "is_locked": isLocked, 
        "canvas_id": canvasID, 
        "node_id": nodeID, 
        "port_id": portID}),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);

      // if the API fails or communications fail, undoes locking/unlocking the canvas
      if (responseDecode["status"] == "failed")
      {
        isLocked = !isLocked;
        errorController.popDialog("Error", "API failed locking canvas.", "${responseDecode["error"].join("\n")}");
        notifyListeners();
      }
      else 
      { 
        notifyListeners();
      }
    }
    else
    {
      isLocked = !isLocked;
      errorController.popDialog("Error", "Connection failed locking canvas","");
      notifyListeners();
    }

  }
}

ImageStateController leftCanvas = ImageStateController(canvasID: "left_canvas");

ImageStateController rightCanvas = ImageStateController(canvasID: "right_canvas");


class ErrorDialogController extends ChangeNotifier
{
  bool visible = false;
  String? title;
  String? message;
  String details = "";

  void popDialog(String title, String message, String details)
  {
    this.title = title; 
    this.message = message; 
    this.details = details;
    visible = true;
    notifyListeners();
  }

  void killDialog()
  {
    visible = false;
    notifyListeners();
  }
}

ErrorDialogController errorController = ErrorDialogController();