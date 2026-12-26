import 'package:material_ui/material_ui.dart';
import 'app_http.dart';
import 'dart:convert';
import 'package:frontend/notifiers.dart';
// ignore_for_file: invalid_use_of_internal_member
// ignore_for_file: implementation_imports
import 'package:flutter/src/widgets/_window.dart';



class DataWindowContent extends StatelessWidget {
  final DataData content;
  final String title;
  final DialogWindowController dataWindowController;

  const DataWindowContent(
    {
      super.key, 
      required this.dataWindowController,
      required this.title,
      required this.content
      });

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.ltr,
      child: Material(
        child: ConstrainedBox(
          constraints: const BoxConstraints(minWidth: 250, maxWidth: 600),
          child:
          Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              //AppBar(title: Text(content)),
              Text(title)
            ],
          ),
        ),
      ),
    );
  }
}
// extends standard DialogWindoerControllerDelegate (called on Dialog exit) to remove dialog from WindowRegister before it's destroyed
class UnregisterDialogWindowControllerDelegate extends DialogWindowControllerDelegate
{
  UnregisterDialogWindowControllerDelegate({required this.unRegister});
  @override
  void onWindowDestroyed()
  {
    unRegister();
    super.onWindowDestroyed();
  }
  final VoidCallback unRegister;
}

class DataData {
  late Map<String,dynamic> table;

  DataData.fromDict(Map<String, dynamic> json) {
    table = (json['table'] as Map<String,dynamic>);
  }

  DataData.sample()
  {
    table = {"item":["0","1","2","3"],"data":["22","51","41","55"]};
  }
}

Future <DataData> getDataData({required String nodeID, required String portID}) async 
{
  var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/data'),
    headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
    body: json.encode({
      "node": nodeID, 
      "port": portID,}),
    );
  // if connection completes sucessfully
  if (response.statusCode == 200) 
  {
    // get response
    var responseDecode = json.decode(response.body) as Map<String, dynamic>;

    // check status
    // if "completed" return receivedData
      if (responseDecode["status"] == "completed" )
      {
        final receivedData = DataData.fromDict(responseDecode);
        return receivedData;
      }
      else
      {
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "Data can't be loaded.", errorDetails);
        throw Exception('API failed to send data');
      }
  }
  else
  {
    errorController.popDialogue("Error", "Connection failed on generate image data.",[]);
    throw Exception('API connection failed on getting data');
  }
}
