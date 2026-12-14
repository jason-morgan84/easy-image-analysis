import 'package:http/http.dart' as http;
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/image_canvas.dart';
import 'package:frontend/notifiers.dart';
import 'package:http/testing.dart';
import 'dart:convert';
import 'dart:typed_data';

void main() {
  late List<http.Request> recordedRequests;
  late Future<http.Response> Function(http.Request) mockHandler;


  setUp(() {
    recordedRequests = [];
    mockHandler = (request) async => http.Response('{}', 200);
    AppHttp.client = MockClient((request) async {
      recordedRequests.add(request);
      return mockHandler(request);
    });
  });

  tearDown(() {
    // Restore the real client after each test
    AppHttp.client = http.Client();
  });
  group('getImageData',(){
    test('getImageData returns expected values', () async 
      {
        mockHandler = (request) async {
          if (request.url.path == '/image') 
          {
            final body = json.decode(request.body);
            return http.Response(
              json.encode({
                "status": "completed",
                "z_max": 5,
                "c_max": 3,
                "x_max": 512,
                "y_max": 256,
                "image_bytes": base64Encode(Uint8List.fromList(List.generate(512 * 512, (index) => index % 256))),
                "node": body["id"],
              }),
              200,
            );
          }
          return http.Response('Not Found', 404);
        };
        errorController.visible=false;
        leftCanvas.isMock= false;
        leftCanvas.nodeID = "test_node";
        leftCanvas.portID ="test_port";

        final ImageData image = await getImageData(
          canvasController: leftCanvas,
          canvasX: 512,
          canvasY: 512);

        // check payload is as expected
        final payload = json.decode(recordedRequests[0].body);
        expect(payload["node"],"test_node");
        expect(payload["port"],"test_port");
        expect(payload["z"],0);
        expect(payload["c"],1);
        expect(payload["centre_x"],256);
        expect(payload["centre_y"],256);
        expect(payload["zoom"],1.0);

        // check returned ImageData class is as expected
        expect(image.zMax, 5); 
        expect(image.cMax, 3); 
        expect(image.yMax, 256); 
        expect(image.xMax, 512); 
        expect(image.imageBytes.length, 512 * 512);

        expect(errorController.visible, false);

      });
      test('getImageData shows error dialogue when API fails to generate image', () async 
      {
        mockHandler = (request) async {
          if (request.url.path == '/image') 
          {
            return http.Response(
              json.encode({
                "status": "failed",
                "error": ["error message"]
              }),
              200,
            );
          }
          return http.Response('Not Found', 404);
        };
        errorController.visible = false;
        leftCanvas.isMock= false;
        leftCanvas.nodeID = "test_node";
        leftCanvas.portID = "test_port";

        await getImageData(canvasController: leftCanvas, canvasX: 512, canvasY: 512);

        expect(errorController.visible, true);
      });
      test('getImageData shows error dialogue when connection fails', () async 
      {
        mockHandler = (request) async {
          if (request.url.path == '/image') 
          {
            final body = json.decode(request.body);
            return http.Response(
              json.encode({
                "status": "completed",
                "z_max": 5,
                "c_max": 3,
                "image_bytes": base64Encode(Uint8List.fromList(List.generate(512 * 512, (index) => index % 256))),
                "node": body["id"],
              }),
              500,
            );
          }
          return http.Response('Not Found', 404);
        };
        leftCanvas.isMock= false;
        leftCanvas.nodeID = "test_node";
        leftCanvas.portID = "test_port";

        errorController.visible = false;
        await getImageData(canvasController: leftCanvas, canvasX: 512, canvasY: 512);
        expect(errorController.visible, true);

      });
  });
  group('onLockImage', ()
  {
    test('onLockImage returns expected values',() async {
      mockHandler = (request) async {
        if (request.url.path == '/lock_image') 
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
        errorController.visible = false;
      
      await leftCanvas.onLockImage();
      final payload = json.decode(recordedRequests[0].body);
      expect(payload["is_locked"],false);
      expect(payload["canvas_id"],"left_canvas");
      expect(errorController.visible, false);
    });
    test('onLockImage reverts is_locked on API failure',() async {
      mockHandler = (request) async {
        if (request.url.path == '/lock_image') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error": ["Error"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible = false;
      
      await leftCanvas.onLockImage();
      final payload = json.decode(recordedRequests[0].body);
      expect(payload["is_locked"],false);
      expect(payload["canvas_id"],"left_canvas");

      expect(leftCanvas.isLocked, true);
      expect(errorController.visible, true);
    });
    test('onLockImage reverts is_locked on connection failure',() async {
      mockHandler = (request) async {
        if (request.url.path == '/lock_image') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
            }),
            400,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible = false;
      leftCanvas.isLocked = false;
      await leftCanvas.onLockImage();
      final payload = json.decode(recordedRequests[0].body);
      expect(payload["is_locked"],false);
      expect(payload["canvas_id"],"left_canvas");

      expect(leftCanvas.isLocked, true);
      expect(errorController.visible, true);
    });
  });
}