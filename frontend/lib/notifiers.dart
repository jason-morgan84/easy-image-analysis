import 'package:flutter/material.dart';

class ImageStateController extends ChangeNotifier {
  String? nodeID;
  String? portID;
  int? Z;
  final String? canvasID;

  ImageStateController({required this.canvasID});

  void updateImageSelection(String nodeID, String portID, int z)
  {
    this.nodeID = nodeID; 
    this.portID = portID; 
    Z = z;
    notifyListeners();
  }
}

ImageStateController leftCanvas = ImageStateController(canvasID: "left_canvas");

ImageStateController rightCanvas = ImageStateController(canvasID: "right_canvas");
