
import 'dart:io';

import 'package:material_ui/material_ui.dart';
import 'package:flutter_file_explorer/flutter_file_explorer.dart';
import 'package:frontend/notifiers.dart';




class TopMenuBar extends StatefulWidget 
{
  const TopMenuBar({super.key});
  @override
  State<TopMenuBar> createState() => _MenuBar();
}

class _MenuBar extends State<TopMenuBar> 
{
  //int _c = 0;
  @override
  void initState() {
    super.initState();
  }

  @override
  Widget build(BuildContext context)  {
  return Row(children:[
    Expanded(child: 
      MenuBar(children: [
          SubmenuButton(
            menuChildren: [
              MenuItemButton(onPressed: () async
                {
                  final savePath = await FileExplorer.save(context, initialFileName: "pipeline.pip",fileTypes: const [FileTypeFilter(label: 'Pipline Files (*.pip)', extensions: ['pip']),],);
                  if (savePath!= null){
                    fileController.fileCommand(command: "save", path: savePath);}
                }, 
                child: const Text('Save Pipeline')),
              MenuItemButton(onPressed: () async
                {
                  final loadPath = await FileExplorer.open(context, fileTypes: const [FileTypeFilter(label: 'Pipline Files (*.pip)', extensions: ['pip']),],);
                  if (loadPath!= null) {
                    fileController.fileCommand(command: "load", path: loadPath);}
                }, 
                child: const Text('Load Pipeline')),
              MenuItemButton(onPressed: () 
                {
                  fileController.fileCommand(command: "clear", path: "");
                }, child: const Text('Clear Pipeline')),
                PopupMenuDivider(),
              SubmenuButton(
                menuChildren:[
                  MenuItemButton(onPressed: () async
                  {
                    final controller = leftCanvas;
                    if (controller.isMock == false && controller.image != null)
                    {
                      final savePath = await FileExplorer.save(context, initialFileName: "image.png",fileTypes: const [FileTypeFilter(label: '*.png', extensions: ['png']),],);
                      try
                      {
                        controller.saveImage(path: savePath!);
                      }
                      catch (e)
                      {
                        errorController.popDialogue("Save Error", "Error saving image: $e", []);
                      }
                    }
                    else
                    {
                      errorController.popDialogue("Missing Image", "Left canvas has no image present to save",[]);
                    }
                  }, child: const Text('Left Canvas')),
                  MenuItemButton(onPressed: () async 
                  {
                    final controller = rightCanvas;
                    if (controller.isMock == false && controller.image != null)
                    {
                      final savePath = await FileExplorer.save(context, initialFileName: "image.png",fileTypes: const [FileTypeFilter(label: '*.png', extensions: ['png']),],);
                      try
                      {
                      controller.saveImage(path: savePath!);
                      }
                      catch (e)
                      {
                        errorController.popDialogue("Save Error", "Error saving image: $e", []);
                      }
                    }
                    else
                    {
                      errorController.popDialogue("Missing Image", "Right canvas has no image present to save",[]);
                    }
                  }, child: const Text('Right Canvas')),
                  ],
                 child: const Text('Save Image'),),
                 PopupMenuDivider(),
                 MenuItemButton(onPressed: () 
                {
                  exit(0);
                }, child: const Text('Quit')),

                ],
                
            child: const Text('File'),
              )],
              ),
              )]
              ,);
  } 
}