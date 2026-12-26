import 'dart:convert';
import 'package:flutter/gestures.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/image_canvas.dart';
import 'package:frontend/notifiers.dart';

void main() {
  late Future<http.Response> Function(http.Request) mockHandler;
  late List<http.Request> recordedRequests;
  const String valid1x1PngBase64 ='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg==';

  setUp(() {
    // Auto-confirm /new_node so dragging a node from NodePalette keeps it on the canvas
    recordedRequests = [];
    mockHandler = (request) async => http.Response('{}', 200);
    AppHttp.client = MockClient((request) async {
      recordedRequests.add(request);
      return mockHandler(request);
    });
    // reset leftCanvas
    leftCanvas.isMock = false;
    leftCanvas.nodeID = ''; // or null, depending on your type
    leftCanvas.portID = '';
    leftCanvas.xCentre = 256;
    leftCanvas.yCentre = 256;
    leftCanvas.z = 0;
    leftCanvas.zoom = 1.0;
    leftCanvas.isLocked = false;
    leftCanvas.overlay = false;
    errorController.visible = false;
  });

  tearDown(() {
    AppHttp.client = http.Client();
  });

  testWidgets('ImageCanvas loads z-stack image data and renders the image',
      (WidgetTester tester) async 
  {
    mockHandler = (request) async {
        if (request.url.path == '/image') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "z_max": 5,
              "c_max": 3,
              "image_bytes": valid1x1PngBase64,
            }),
            200,
          );
        }
        
        return http.Response('Not Found', 404);
      };
    leftCanvas.isMock = false;
    leftCanvas.nodeID = "test_node";
    leftCanvas.portID = "test_port";
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListenableBuilder(
            listenable: leftCanvas,
            builder: (context, _) => ImageCanvas(imageController: leftCanvas),
          ),
        ),
      ),
    );

    // check loading text shows while waiting and no other widgets
    expect(find.byType(Text), findsOneWidget);
    expect(find.byType(Image), findsNothing);
    expect(find.byType(Slider), findsNothing);
   
    await tester.pumpAndSettle();

    // check  NodeCanvas & NodePalette are present and the loading indicator are not
    expect(find.byType(Image), findsOneWidget);
    expect(find.byType(Slider), findsOneWidget);

  });
    testWidgets('ImageCanvas loads single z-slice image data and renders the image',
      (WidgetTester tester) async 
  {
      mockHandler = (request) async {
        if (request.url.path == '/image') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "z_max": 1,
              "c_max": 3,
              "image_bytes": valid1x1PngBase64,
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
    leftCanvas.isMock = false;
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);


    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListenableBuilder(
            listenable: leftCanvas,
            builder: (context, _) => ImageCanvas(imageController: leftCanvas),
          ),
        ),
      ),
    );

    // check loading text shows while waiting and no other widgets
    expect(find.byType(Text), findsOneWidget);
    expect(find.byType(Image), findsNothing);
    expect(find.byType(Slider), findsNothing);
    
    await tester.pumpAndSettle();

    // check  NodeCanvas & NodePalette are present and the loading indicator are not
    expect(find.byType(Image), findsOneWidget);
    expect(find.byType(Slider), findsNothing);

  });
    testWidgets('ImageCanvas unflags overlay and pops ErrorDialogue on API overlay failure',
      (WidgetTester tester) async 
  {
      mockHandler = (request) async {
        if (request.url.path == '/image') 
        {
          return http.Response(
            json.encode({
              "status": "overlay_failed",
              "z_max": 5,
              "c_max": 3,
              "error": ["something went wrong"],
              "image_bytes": valid1x1PngBase64,
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
    leftCanvas.isMock = false;
    leftCanvas.nodeID = "test_node";
    leftCanvas.portID = "test_port";
    // set overlay to true (will check its turned to false)
    leftCanvas.overlay = true;

    // check errorController.visible is false (no error message shown) - will check its turned to true
    expect(errorController.visible, false);
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListenableBuilder(
            listenable: leftCanvas,
            builder: (context, _) => ImageCanvas(imageController: leftCanvas),
          ),
        ),
      ),
    );

    
    await tester.pumpAndSettle();

    expect(leftCanvas.isMock, false);
    expect(leftCanvas.overlay, false);
    expect(errorController.visible, true);
    // check NodeCanvas & NodePalette are present and the loading indicator are not
    expect(find.byType(Image), findsOneWidget);
    expect(find.byType(Slider), findsOneWidget);



  });
  testWidgets('ImageCanvas updates when imageController is updated externally',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 4,
          "c_max": 3,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }
    return http.Response('Not Found', 404);
  };
  // set canvas values so request is made
  leftCanvas.isMock = false;
  leftCanvas.nodeID = "test_node";
  leftCanvas.portID = "test_port";

  tester.view.physicalSize = const Size(1920, 1080);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.resetPhysicalSize);

  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: ListenableBuilder(
          listenable: leftCanvas,
          builder: (context, _) => ImageCanvas(imageController: leftCanvas),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();

  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:2);  
  await tester.pumpAndSettle();

  final payload = json.decode(recordedRequests[1].body);
  expect(payload["node"],"test_node");
  expect(payload["port"],"test_port");
  expect(payload["z"],2);


  // check  NodeCanvas & NodePalette are present and the loading indicator are not
  expect(find.byType(Image), findsOneWidget);
  expect(find.byType(Slider), findsOneWidget);

  });
  testWidgets('ImageCanvas updates when z-stack slider is updated',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }
    return http.Response('Not Found', 404);
  };
    // set canvas values so request is made
  leftCanvas.isMock = false;
  leftCanvas.nodeID = "test_node";
  leftCanvas.portID = "test_port";

  tester.view.physicalSize = const Size(1920, 1080);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.resetPhysicalSize);

  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: ListenableBuilder(
          listenable: leftCanvas,
          builder: (context, _) => ImageCanvas(imageController: leftCanvas),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();

  // set current z value to 0
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  

  await tester.pumpAndSettle();

  // check the slider is there
  final sliderFinder = find.byType(Slider);
  expect(sliderFinder, findsOneWidget);

  // tap the slider (will be in the middle, so z should equal 2 (centre of 0,1,2,3,4))
  await tester.tap(sliderFinder);
  await tester.pumpAndSettle();

  final payload = json.decode(recordedRequests[2].body);
  expect(payload["node"],"test_node");
  expect(payload["port"],"test_port");
  expect(payload["z"],2);

  });

  testWidgets('ImageController updates when lock button pressed',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }
    else if (request.url.path == '/lock_image') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
            }),
            200,
          );
        }
    return http.Response('Not Found', 404);
  };
  tester.view.physicalSize = const Size(1920, 1080);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.resetPhysicalSize);

  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: ListenableBuilder(
          listenable: leftCanvas,
          builder: (context, _) => ImageCanvas(imageController: leftCanvas),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();

  // set current z value to 0
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  
  await tester.pumpAndSettle();

  expect(leftCanvas.isLocked, false);

  // check the slider is there
  final buttonFinder = find.byKey(const Key('lock_button_left_canvas'));
  expect(buttonFinder, findsOneWidget);

  await tester.tap(find.byKey(const Key('lock_button_left_canvas')));
  await tester.pumpAndSettle();

  expect(leftCanvas.isLocked, true);

  });
  testWidgets('ImageController updates when zoom fit button pressed',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }

    return http.Response('Not Found', 404);
  };
  tester.view.physicalSize = const Size(1920, 1080);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.resetPhysicalSize);

  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: ListenableBuilder(
          listenable: leftCanvas,
          builder: (context, _) => ImageCanvas(imageController: leftCanvas),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();

  // set current z value to 0
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  
  await tester.pumpAndSettle();

  leftCanvas.zoom = 0.5;
  expect(leftCanvas.zoom, 0.5);

  // check the button is there
  final buttonFinder = find.byKey(const Key('fit_button_left_canvas'));
  expect(buttonFinder, findsOneWidget);

  await tester.tap(find.byKey(const Key('fit_button_left_canvas')));
  await tester.pumpAndSettle();

  expect(leftCanvas.zoom, isNot(equals(0.5)));

  });

testWidgets('ImageController updates when zoom 1x button pressed',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "y_max": 512,
          "x_max": 512,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }

    return http.Response('Not Found', 404);
  };
  leftCanvas.isMock = false;
  tester.view.physicalSize = const Size(1920, 1080);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.resetPhysicalSize);

  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: ListenableBuilder(
          listenable: leftCanvas,
          builder: (context, _) => ImageCanvas(imageController: leftCanvas),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();

  // set current z value to 0
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  
  await tester.pumpAndSettle();

  leftCanvas.zoom = 0.5;
  expect(leftCanvas.zoom, 0.5);

  // check the button is there
  final buttonFinder = find.byKey(const Key('1x_button_left_canvas'));
  expect(buttonFinder, findsOneWidget);

  await tester.tap(find.byKey(const Key('1x_button_left_canvas')));
  await tester.pumpAndSettle();

  expect(leftCanvas.zoom, 1.0);

  });
  testWidgets('ImageController updates zoom on double click button pressed',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }

    return http.Response('Not Found', 404);
  };
  tester.view.physicalSize = const Size(1920, 1080);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.resetPhysicalSize);

  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: ListenableBuilder(
          listenable: leftCanvas,
          builder: (context, _) => ImageCanvas(imageController: leftCanvas),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();

  // set current z value to 0
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  
  await tester.pumpAndSettle();

  leftCanvas.zoom = 0.5;
  expect(leftCanvas.zoom, 0.5);

  final imageCanvas = find.byType(ImageCanvas);

  await tester.tap(imageCanvas);
  await tester.pump(const Duration(milliseconds: 50));
  await tester.tap(imageCanvas);
  await tester.pumpAndSettle();

  expect(leftCanvas.zoom, 0.67);

  });

    testWidgets('ImageController updates zoom on right click',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }

    return http.Response('Not Found', 404);
  };
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListenableBuilder(
            listenable: leftCanvas,
            builder: (context, _) => ImageCanvas(imageController: leftCanvas),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    // set current z value to 0
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  
    await tester.pumpAndSettle();

    leftCanvas.zoom = 0.5;
    expect(leftCanvas.zoom, 0.5);

    final imageCanvas = find.byType(ImageCanvas);

    await tester.tap(imageCanvas, buttons: kSecondaryButton);
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 0.4);

  });
  
  testWidgets('ImageController updates pan on single click',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "x_max": 512,
          "y_max": 512,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }

    return http.Response('Not Found', 404);
  };
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListenableBuilder(
            listenable: leftCanvas,
            builder: (context, _) => ImageCanvas(imageController: leftCanvas),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    // set current z value to 0
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  
    await tester.pumpAndSettle();

    leftCanvas.zoom = 1;
    expect(leftCanvas.zoom, 1);
    expect(leftCanvas.xCentre, 256);
    expect(leftCanvas.yCentre, 256);

    final imageCanvas = find.byType(ImageCanvas);

    // Get the centre coordinates of ImageCanvas
    final Offset centre = tester.getCenter(imageCanvas);

    // tapping at the centre shouldn't affect zoom, x_centre or y_centre
    await tester.tapAt(centre);
    // wait to avoid double taps
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 50));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 1);
    expect(leftCanvas.xCentre, 256);
    expect(leftCanvas.yCentre, 256);

    //tapping to the right of centre should affect zoom but should affect x_centre
    final TestGesture gesture = await tester.startGesture(centre + const Offset(4, 0));
    await tester.pump(const Duration(milliseconds: 50));
    await gesture.up();

    // wait to avoid double taps
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 100));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 1);
    expect(leftCanvas.xCentre, 260);
    expect(leftCanvas.yCentre, 256);

    //tapping below centre should affect zoom but should affect x_centre
    final TestGesture gesture2 = await tester.startGesture(centre + const Offset(0, -10));
    await tester.pump(const Duration(milliseconds: 50));
    await gesture2.up();

    // wait to avoid double taps
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 100));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 1);
    expect(leftCanvas.xCentre, 260);
    expect(leftCanvas.yCentre, 246);


  });
  testWidgets('ImageController updates pans and zooms on double click and right click',
    (WidgetTester tester) async 
  {
    mockHandler = (request) async {
    if (request.url.path == '/image') 
    {
      return http.Response(
        json.encode({
          "status": "completed",
          "z_max": 5,
          "c_max": 3,
          "x_max": 512,
          "y_max": 512,
          "image_bytes": valid1x1PngBase64,
        }),
        200,
      );
    }

    return http.Response('Not Found', 404);
  };
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListenableBuilder(
            listenable: leftCanvas,
            builder: (context, _) => ImageCanvas(imageController: leftCanvas),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    // set leftCanvas
  leftCanvas.updateImageSelection(nodeID: "test_node", portID: "test_port", z:0);  
    await tester.pumpAndSettle();


    leftCanvas.zoom = 1;
    expect(leftCanvas.zoom, 1);
    expect(leftCanvas.xCentre, 256);
    expect(leftCanvas.yCentre, 256);

    final imageCanvas = find.byType(ImageCanvas);

    // Get the centre coordinates of ImageCanvas
    final Offset centre = tester.getCenter(imageCanvas);

    //double tapping to the right of centre should zoom and pan
    await tester.tapAt(centre + const Offset(4, 0));
    await tester.pump(const Duration(milliseconds: 50));
    await tester.tapAt(centre + const Offset(4, 0));
    await tester.pumpAndSettle();

    // wait to complete double tap
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 100));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 1.25);
    expect(leftCanvas.xCentre, 260);
    expect(leftCanvas.yCentre, 256);

    //double tapping below centre should zoom and pan
    await tester.tapAt(centre + const Offset(0, 25));
    await tester.pump(const Duration(milliseconds: 50));
    await tester.tapAt(centre + const Offset(0, 25));
    await tester.pumpAndSettle();

    // wait to complete double tap
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 100));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 1.5);
    expect(leftCanvas.xCentre, 260);
    expect(leftCanvas.yCentre, 276); // moved down 25/1.25 (zoom when calculation carried out)

    //double tapping above left of centre should zoom and pan
    await tester.tapAt(centre + const Offset(-30, -30));
    await tester.pump(const Duration(milliseconds: 50));
    await tester.tapAt(centre + const Offset(-30, -30));
    await tester.pumpAndSettle();

    // wait to complete double tap
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 100));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 2);
    expect(leftCanvas.xCentre, 240); // moved up and left by 30/1.5 (zoom when calculation carried out)
    expect(leftCanvas.yCentre, 256);

    //right tapping above left of centre should zoom out and pan
    await tester.tapAt(centre + const Offset(-20, -20), buttons: kSecondaryButton);
    await tester.pumpAndSettle();

    // wait to avoid double tap
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 100));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 1.5);
    expect(leftCanvas.xCentre, 230); // moved up and left by 20/2 (zoom when calculation carried out)
    expect(leftCanvas.yCentre, 246);

    //right tapping below left of centre should zoom out and pan
    await tester.tapAt(centre + const Offset(-15, 15), buttons: kSecondaryButton);
    await tester.pumpAndSettle();

    // wait to avoid double tap
    await tester.pump(kDoubleTapTimeout + const Duration(milliseconds: 100));
    await tester.pumpAndSettle();

    expect(leftCanvas.zoom, 1.25);
    expect(leftCanvas.xCentre, 220); // moved up and left by 15/1.5 (zoom when calculation carried out)
    expect(leftCanvas.yCentre, 256);
  });
}

