import 'package:flutter_test/flutter_test.dart';
// Replace 'your_app' with your actual package name from pubspec.yaml
import 'package:frontend/notifiers.dart';

void main() {
  late ErrorDialogueController controller;
  late int listenerCallCount;

  setUp(() {
    // setup fresh error controller to avoid problems when running all tests at once
    controller = ErrorDialogueController();
    listenerCallCount = 0;
    controller.addListener(() {
      listenerCallCount++;
    });
  });

  group('ErrorDialogController - popDialog & Listeners', () {
    test('notifies listeners on a valid error', () {
      controller.popDialogue(
        'Graph Error',
        'Failed to process image',
        ['Node 1 failed', 'Timeout occurred'],
      );

      expect(controller.visible, isTrue);
      expect(controller.title, 'Graph Error');
      expect(controller.message, 'Failed to process image');
      expect(controller.details, ['Node 1 failed', 'Timeout occurred']);
      expect(listenerCallCount, 1);
    });

    test('does not show dialog or notify listeners when main message is muted', () {
      controller.popDialogue(
        'Graph Error',
        'Cannot update graph without defined start nodes',
        ['Some detail'],
      );

      expect(controller.visible, isFalse);
      expect(controller.title, isNull);
      expect(controller.message, isNull);
      expect(listenerCallCount, 0);
    });

    test('filters out muted messages from details', () {
      controller.popDialogue(
        'Graph Error',
        'Partial failure',
        [
          'Cannot update graph without defined start nodes',
          'Valid detail error',
        ],
      );

      expect(controller.visible, isTrue);
      expect(controller.details, ['Valid detail error']);
      expect(listenerCallCount, 1);
    });

    test('does not show dialog or notify listeners when requireDetails is true and all details are muted', () {
      controller.popDialogue(
        'Graph Error',
        'Partial failure',
        ['Cannot update graph without defined start nodes'],
        requireDetails: true,
      );

      expect(controller.visible, isFalse);
      expect(controller.details, isEmpty);
      expect(listenerCallCount, 0);
    });

    test('killDialog sets visible to false and notifies listeners', () {
      // First open the dialog
      controller.popDialogue('Title', 'Message', []);
      expect(controller.visible, isTrue);
      expect(listenerCallCount, 1);

      // Now close it
      controller.killDialogue();
      expect(controller.visible, isFalse);
      expect(listenerCallCount, 2);
    });
  });
}