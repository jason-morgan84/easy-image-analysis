import 'dart:io';
import 'dart:typed_data';

import 'package:material_ui/material_ui.dart';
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
  bool overlay = false; // set when canvas has a segmented overlay
  String overlayNodeID = "";
  String overlayPortID = "";
  Uint8List? image;
  final String? canvasID;

  ImageStateController({required this.canvasID});

  void updateImageSelection({String nodeID = "", String portID = "", int z = 0, bool overlay = false, String overlayNodeID = "", String overlayPortID = ""})
  {
    this.nodeID = nodeID; 
    this.portID = portID; 
    this.z = z;
    this.overlay = overlay;
    this.overlayNodeID = overlayNodeID;
    this.overlayPortID = overlayPortID;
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
  
  Future<File> saveImage({required String path}) async
  {
    final file = File(path);
    return await file.writeAsBytes(image!, flush: true);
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
        "port_id": portID,
        "overlay": overlay,
        "overlay_node_id": overlayNodeID,
        "overlay_port_id": overlayPortID}),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);

      // if the API fails or communications fail, undoes locking/unlocking the canvas
      if (responseDecode["status"] == "failed")
      {
        isLocked = !isLocked;
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "Unable to lock canvas '$canvasID'", errorDetails);
        notifyListeners();
      }
      else if (responseDecode["status"] == "overlay_failed")
      {
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "Unable to lock overlay to canvas '$canvasID'", errorDetails);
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
      errorController.popDialogue("Error", "Connection failed locking canvas",[]);
      notifyListeners();
    }

  }
}

ImageStateController leftCanvas = ImageStateController(canvasID: "left_canvas");

ImageStateController rightCanvas = ImageStateController(canvasID: "right_canvas");


class ErrorDialogueController extends ChangeNotifier
{
  bool visible = false;
  String? title;
  String? message;
  List<String> details = [];
  List<String> mutedMessages = ["Cannot update graph without defined start nodes"];

  void popDialogue(String sentTitle, String sentMessage, List<String> sentDetails, {requireDetails = false})
  {
    // if the message would be a muted error message, then return
    if (mutedMessages.any(sentMessage.contains)) return;

    // remove any muted messages from details
    details = [];
    details.addAll(
      sentDetails.where((detail) => !mutedMessages.any(detail.contains)));

    // if details are required and there aren't any, return.
    if (requireDetails && details.isEmpty) return;

    // set message and title
    message = sentMessage;
    title = sentTitle;

    // make dialogue visible    
    visible = true;
    notifyListeners();
  }

  void killDialogue()
  {
    visible = false;
    notifyListeners();
  }
}

ErrorDialogueController errorController = ErrorDialogueController();

class FileMenuController extends ChangeNotifier
{
  String path = "";
  String command = "";

  void fileCommand({String command = "", String path = ""})
  {
    this.path = path;
    this.command = command;
    notifyListeners();
  }
}

FileMenuController fileController = FileMenuController();