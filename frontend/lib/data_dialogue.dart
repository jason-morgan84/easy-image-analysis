import 'package:material_ui/material_ui.dart';

// ignore_for_file: invalid_use_of_internal_member
// ignore_for_file: implementation_imports
import 'package:flutter/src/widgets/_window.dart';



class DataWindowContent extends StatelessWidget {
  final String content;
  final DialogWindowController dataWindowController;

  const DataWindowContent(
    {
      super.key, 
      required this.dataWindowController,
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
              Text(content)
            ],
          ),
        ),
      ),
    );
  }
}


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

class CallbackDialogWindowControllerDelegate with DialogWindowControllerDelegate {
  CallbackDialogWindowControllerDelegate({required this.onDestroyed});

  @override
  void onWindowDestroyed() {
    onDestroyed();
    super.onWindowDestroyed();
  }

  final VoidCallback onDestroyed;
}