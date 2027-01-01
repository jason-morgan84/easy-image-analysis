import 'dart:async';
import 'dart:io';
import 'dart:math';
import 'package:frontend/error_dialogue.dart';
import 'package:frontend/settings.dart';
import 'package:frontend/menu_bar.dart';
import 'package:material_ui/material_ui.dart';
import 'package:path/path.dart' as p;
import 'package:frontend/image_canvas.dart';
// ignore_for_file: invalid_use_of_internal_member
// ignore_for_file: implementation_imports
import 'package:flutter/src/widgets/_window.dart';
import 'graph_canvas.dart';
import 'notifiers.dart';
import 'app_http.dart';
import 'dart:ui';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:flutter/services.dart';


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

// service to listen for asynchronous graph updates from API
class UpdateListenerService {
  StreamSubscription<String>? _subscription;

  Future<void> listenForUpdates(
    void Function(Map updates) onUpdatesReceived,
  ) async {
    // Cancel any existing service
    await cancel();

    final request = http.Request(
      'GET',
      Uri.parse('${AppHttp.baseUrl}/update_response'),
    );

    try {
      final response = await AppHttp.client.send(request);

      // converts incoming stream data to readable format. Splits lines (given 
      // that data sent by FastAPI ResponseStream always ends with '\n\n') and takes the line starting with
      // 'data: ' strips off the 'data: ' and decodes the error message.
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

  // Cancels the stream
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
  runWidget(const MainWindow());
}

/// Exits the application when the user closes the window.
class ExitOnCloseDelegate with WindowControllerDelegate {
  @override
  void onWindowCloseRequested(WindowController controller) {
    ServicesBinding.instance.exitApplication(AppExitType.required);
  }
}

/// Displays a window and owns its [WindowController].
class MainWindow extends StatefulWidget {
  const MainWindow({super.key});

  @override
  State<MainWindow> createState() => _MainWindow();
}

class _MainWindow extends State<MainWindow> {
  final WindowController mainWindowController = WindowController(
    size: const Size(1650, 565),
    title: 'Easy Image Analysis',
    delegate: ExitOnCloseDelegate(),
  );

  @override
  void dispose() {
    mainWindowController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    // creates a WindowManager widget, which also handles a WindowRegistry of all downstream windows.
    return WindowManager(
      // sets initial open windows as MyHomePage
      initialWindows: [
        WindowEntry(
          controller: mainWindowController, 
          builder: (context) => MainView()
          )
        ]
      );
    }
}


class MainView extends StatefulWidget {
  const MainView({
    super.key
    });

  @override
  State<MainView> createState() => _MainViewState();
}

class _MainViewState extends State<MainView> {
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
    // gets window size for canvas sizing
    final Size windowSize = MediaQuery.sizeOf(context);
    return MaterialApp(
      theme: ThemeData(colorScheme: .fromSeed(seedColor: Colors.grey),),
      builder: (BuildContext context, Widget? child) {
    // ignore: deprecated_member_use
        return MaterialUiCompatibilityBridge(child: child!);},
        //todo: TopMenuBar not aligned left, scroll bars aren't actually visible
      home: Scaffold(
        body: Stack(
          children: [
            SingleChildScrollView(scrollDirection: Axis.horizontal, 
              child: SingleChildScrollView(scrollDirection: Axis.vertical,
                child:
                Column(
                  spacing: 5,
                  children: 
                  [
                    SizedBox(width: windowSize.width, child:
                    TopMenuBar()),
                    Center(
                      child: Row(
                        spacing: 5, 
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: 
                        [
                          // left image canvas
                          ListenableBuilder
                          (
                            listenable: leftCanvas,
                            builder: (BuildContext context, Widget? child) 
                            {
                              return ImageCanvas(imageController: leftCanvas);
                            },
                          ),
                          // right image canvas
                          ListenableBuilder
                          (
                            listenable: rightCanvas,
                            builder: (BuildContext context, Widget? child) 
                            {
                              return ImageCanvas(imageController: rightCanvas);
                            },
                          ),
                          // Workflow canvas
                          SizedBox
                          (
                            width: max
                              (
                                settings["graphSettings"]!["minWidth"]!.toDouble(), 
                                windowSize.width - 2*settings["canvasSettings"]!["minWidth"]!.toDouble() - 20
                              ),   
                            height: max
                              (
                                settings["graphSettings"]!["minHeight"]!.toDouble(), 
                                windowSize.height - 55
                              ),  
                            child: const WorkflowCanvas()
                          ),
                        ]),
                      ),
                    ]),
                  )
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
            )
          );
        


  }
}
