import 'dart:async';
import 'dart:io';
import 'package:frontend/error_dialogue.dart';
import 'package:path/path.dart' as p;
import 'package:material_ui/material_ui.dart';
import 'package:frontend/image_canvas.dart';
import 'graph_canvas.dart';
import 'notifiers.dart';
import 'app_http.dart';
import 'dart:ui';
import 'package:http/http.dart' as http;
import 'dart:convert';

Process? _backendProcess;

// starts up API when running as a packaged program
Future<void> startBackend() async {
  // Gets root EasyImageAnalysis folder when running as .exe and finds backend_server.exe path from there
  final exeDir = File(Platform.resolvedExecutable).parent.path;
  final backendExe = p.join(exeDir, 'backend', 'backend_server.exe');

  // Auto start backendExe when it package is built (when backendExe exists)
  if (File(backendExe).existsSync()) {
    _backendProcess = await Process.start(
      backendExe,
      [],
      workingDirectory: p.join(exeDir, 'backend'),
    );
  }

    // Check for communication with API via check_ready
    for (int i = 0; i < 50; i++) {
      try {
        final response = await AppHttp.client.get(
          Uri.parse('${AppHttp.baseUrl}/check_ready'),
        );
        if (response.statusCode == 200) break;
      } catch (_) {
        await Future.delayed(const Duration(milliseconds: 200));
      }
    }
  
}

class UpdateListenerService {
  StreamSubscription<String>? _subscription;

  Future<void> listenForUpdates(
    void Function(Map updates) onUpdatesReceived,
  ) async {
    // Cancel any existing subscription before starting a new one
    await cancel();

    final request = http.Request(
      'GET',
      Uri.parse('${AppHttp.baseUrl}/update_response'),
    );

    try {
      final response = await AppHttp.client.send(request);

      // converts incoming stream data to readable format. Splits lines (given new line in data sent using FastAPI stream with two \ns),
      // only takes the line starting with data, strips off the 'data: ' and decodes the error message.
      _subscription = response.stream
          .transform(utf8.decoder)
          .transform(const LineSplitter())
          .listen(
            (line) {
              if (line.startsWith('data: ')) {
                final jsonString = line.substring(6);
                final decoded = jsonDecode(jsonString);
                onUpdatesReceived(decoded);
              }
            },
            onError: (e) {
              debugPrint('SSE stream error: $e');
            },
          );
    } catch (e) {
      debugPrint('SSE connection error: $e');
    }
  }

  /// Cancels the stream without closing the shared AppHttp.client
  Future<void> cancel() async {
    await _subscription?.cancel();
    _subscription = null;
  }
}

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await startBackend();

  // Kill backend_server.exe when the Flutter window closes
  AppLifecycleListener(
    onExitRequested: () async {
      _backendProcess?.kill();
      return AppExitResponse.exit;
    },
  );
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});
  
  // This widget is the root of your application.
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Easy Image Analysis',
      theme: ThemeData(

        colorScheme: .fromSeed(seedColor: Colors.grey),
      ),
      home: const MyHomePage(title: 'Easy Image Analysis'),
    );
  }
}

class MyHomePage extends StatefulWidget {
  const MyHomePage({super.key, required this.title});
  final String title;

  @override
  State<MyHomePage> createState() => _MyHomePageState();
}

class _MyHomePageState extends State<MyHomePage> {
  final UpdateListenerService _updateService = UpdateListenerService();
  
  @override
  void initState() {
    super.initState();
    _updateService.listenForUpdates((updates) {
      if (!mounted) return;

            
        // if update_graph was completed sucesffuly, update canvas' if nodeID is in list of affected downstream nodes
        if (updates["downstream_nodes"].contains(leftCanvas.nodeID) || updates["downstream_nodes"].contains(leftCanvas.overlayNodeID))
        {
          leftCanvas.updateImageSelection(nodeID: leftCanvas.nodeID, portID: leftCanvas.portID, z: leftCanvas.z, overlay: leftCanvas.overlay, overlayNodeID: leftCanvas.overlayNodeID, overlayPortID: leftCanvas.overlayPortID);
        }
        if (updates["downstream_nodes"].contains(rightCanvas.nodeID) || updates["downstream_nodes"].contains(rightCanvas.overlayNodeID))
        {
          rightCanvas.updateImageSelection(nodeID: rightCanvas.nodeID, portID: rightCanvas.portID, z: rightCanvas.z, overlay: rightCanvas.overlay, overlayNodeID: rightCanvas.overlayNodeID, overlayPortID: rightCanvas.overlayPortID);
        }
        

      // if update_graph was not compelted sucessfully, show error message
      if (updates["status"] == "failed") {
         errorController.popDialogue("Update Error", "Error updating graph.", List<String>.from(updates["errors"] ?? []), requireDetails: true); 
         }
      else if (updates["status"] == "overlay_failed")
      {
        
      }
      
      /*ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(errors.join('\n')),
          backgroundColor: Colors.redAccent,
        ),
      );*/
    });
  }

  @override
  void dispose() {
    // Clean up the stream listener, leaving AppHttp.client intact
    _updateService.cancel();
    super.dispose();
  }
 
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        toolbarHeight: 50,
        backgroundColor: Colors.blueGrey.shade400,//Theme.of(context).colorScheme.inversePrimary,
        title: Text(widget.title),
      ),
      body: Stack(
        children: [
          Center(
            child: Row(spacing: 5, mainAxisAlignment: MainAxisAlignment.center,
            children: [
              // left image canvas
              ListenableBuilder(
                listenable: leftCanvas,
                builder: (BuildContext context, Widget? child) 
                {
                  return ImageCanvas(imageController: leftCanvas);
                },
              ),
              // right image canvas
              ListenableBuilder(
                listenable: rightCanvas,
                builder: (BuildContext context, Widget? child) 
                {
                  return ImageCanvas(imageController: rightCanvas);
                },
              ),
              // Workflow canvas
              SizedBox(
                width: 600,   // Provide a defined width
                height: 512,  // Provide a defined height
                child: WorkflowCanvas()
              ),
            ]),
          ),
          // error message - only visible when testErrorController.visible is true
          
          ListenableBuilder(
            listenable: errorController, 
            builder: (BuildContext context, Widget? child)
            {
              if (errorController.visible)
              {
                return Stack(
                  children:
                  [
                    ModalBarrier(color:Colors.black54, dismissible: false,),
                    errorDialogue(context, errorController)
                  ]);
                }
                else 
                {
                  return const SizedBox.shrink();
                }
              }),
        ])

    );
  }
}
