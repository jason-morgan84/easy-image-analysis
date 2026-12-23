
import 'package:frontend/notifiers.dart';
import 'package:material_ui/material_ui.dart';


Widget errorDialogue(BuildContext context, ErrorDialogueController controller) {
  return 
    AlertDialog(
      title: Text(controller.title ?? "Error"),
      content: SizedBox(width: 500, 
      child: Column(
        mainAxisAlignment: MainAxisAlignment.start,
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(controller.message ?? "Something went wrong"),
          SizedBox(height: 10, width: 500),
          if(controller.details.isNotEmpty)
          ExpansionTile(
            tilePadding: EdgeInsets.zero,
            title: Text('Show details', style: TextStyle(fontSize: 14, color: Theme.of(context).colorScheme.primary,),),
            children: [
              Column(crossAxisAlignment: CrossAxisAlignment.start, children:[
              Text(controller.details.join("\n"))])
            ]
          ),
        ]),),
      actions: <Widget>
      [
        // ok button - kills the dialog when ok is pressed
        TextButton
        (
          child: const Text('OK'),
          onPressed: ()
            {
              controller.killDialogue();
        }
    )
  ]
  );
}

