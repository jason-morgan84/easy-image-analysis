
import 'package:material_ui/material_ui.dart';






class TopMenuBar extends StatefulWidget {

const TopMenuBar({super.key});
@override
State<TopMenuBar> createState() => _MenuBar();
}

class _MenuBar extends State<TopMenuBar> {
  //int _c = 0;
  @override
  void initState() {
    super.initState();
  }

  @override
  Widget build(BuildContext context) {
  return Row(children:[
    Expanded(child: 
      MenuBar(children: [
          SubmenuButton(
            menuChildren: [
              MenuItemButton(onPressed: () {}, child: const Text('Save Pipeline')),
              MenuItemButton(onPressed: () {}, child: const Text('Load Pipeline')),
              MenuItemButton(onPressed: () {}, child: const Text('Clear Pipeline'))],
            child: const Text('File'),
              )],
              ),
              )]
              ,);
  } 
}