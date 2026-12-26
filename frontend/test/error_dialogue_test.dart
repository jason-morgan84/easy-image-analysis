
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/error_dialogue.dart';
import 'package:frontend/notifiers.dart';

void main() {

  late ErrorDialogueController controller;

  setUp(() {
    // setup fresh error controller to avoid problems when running all tests at once
    controller = ErrorDialogueController();
    });

  group('errorDialogue',(){
    testWidgets('errorDialogue contains expected message with no details', (WidgetTester tester) async 
      {
        //set up controller
        controller.title = "test message";
        controller.message = "something bad has happened";
        controller.details = [];
        controller.visible = true;

        await tester.pumpWidget(
          MaterialApp(
            home: Scaffold(
              body: ListenableBuilder(
                listenable: leftCanvas,
                builder: (context, _) => errorDialogue(context, controller),
              ),
            ),
          ),
        );

        // checks expected widgets are present
        expect(find.byType(AlertDialog), findsOneWidget);
        expect(find.byType(Text), findsExactly(3));
        expect(find.byType(TextButton), findsOneWidget);
        expect(find.byType(ExpansionTile), findsNothing);

        // checks text widgets have expected values
        expect(find.bySemanticsLabel("OK"),findsOneWidget);
        expect(find.bySemanticsLabel("test message"),findsOneWidget);
        expect(find.bySemanticsLabel("something bad has happened"),findsOneWidget);

      });

      testWidgets('errorDialogue contains expected message with details', (WidgetTester tester) async 
      {
        //set up controller
        controller.title = "test message";
        controller.message = "something bad has happened";
        controller.details = ["detail one", "detail two"];
        controller.visible = true;

        await tester.pumpWidget(
          MaterialApp(
            home: Scaffold(
              body: ListenableBuilder(
                listenable: leftCanvas,
                builder: (context, _) => errorDialogue(context, controller),
              ),
            ),
          ),
        );

        // checks expected widgets are present
        expect(find.byType(AlertDialog), findsOneWidget);
        expect(find.byType(Text), findsExactly(4));
        expect(find.byType(TextButton), findsOneWidget);
        expect(find.byType(ExpansionTile), findsOneWidget);

        // checks text widgets have expected values
        expect(find.bySemanticsLabel("OK"),findsOneWidget);
        expect(find.bySemanticsLabel("test message"),findsOneWidget);
        expect(find.bySemanticsLabel("something bad has happened"),findsOneWidget);
        expect(find.bySemanticsLabel("Show details"),findsOneWidget);

        // click "Show details"
        final showDetails = find.bySemanticsLabel("Show details");
        expect(showDetails, findsOneWidget);

        // tap the ok button
        await tester.tap(showDetails);
        await tester.pumpAndSettle();

        // details now visible
        expect(find.byType(Text), findsExactly(5));
        expect(find.bySemanticsLabel(controller.details.join("\n")),findsOneWidget);

      });

      testWidgets('OK button sets visible to False', (WidgetTester tester) async 
      {
        //set up controller
        controller.title = "test message";
        controller.message = "something bad has happened";
        controller.details = [];
        controller.visible = true;

        await tester.pumpWidget(
          MaterialApp(
            home: Scaffold(
              body: ListenableBuilder(
                listenable: leftCanvas,
                builder: (context, _) => errorDialogue(context, controller),
              ),
            ),
          ),
        );

        expect(controller.visible,true);
        final okButton = find.byType(TextButton);
        expect(okButton, findsOneWidget);

        // tap the ok button
        await tester.tap(okButton);
        await tester.pumpAndSettle();
        
        expect(controller.visible, false);
      });
  });
}