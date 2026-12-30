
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
                }, child: const Text('Clear Pipeline'))],
            child: const Text('File'),
              )],
              ),
              )]
              ,);
  } 
}