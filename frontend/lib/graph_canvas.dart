import 'package:material_ui/material_ui.dart';
import 'package:node_program_editor/node_program_editor.dart';
// ignore_for_file: invalid_use_of_internal_member
// ignore_for_file: implementation_imports
import 'package:flutter/src/widgets/_window.dart';
import 'dart:convert';
import 'notifiers.dart';
import 'app_http.dart';
import 'package:frontend/data_dialogue.dart';
import 'dart:io';
import 'package:flutter_file_explorer/flutter_file_explorer.dart';

// define a class to Type data imported from backend
class TypeListItem{
  late String name;
  late Color color;
  late List<String> compatibleWith;

  TypeListItem.fromDict(Map<String, dynamic> json) {
    name = (json['name'] as String?) ?? "";
    color = Color(int.parse('0xFF${json['color'].replaceAll('#', '')}'));
    compatibleWith = json['compatibleWith'] != null 
      ? List<String>.from(json['compatibleWith']) 
      : [];

  }
}

// groupings of types into formats
final List<String> imageTypes = ["ImageInt","ImageFloat","ImageBinary","ImageSegmented"];
final List<String> dataTypes = ["ValueInt","ValueFloat","String", "DataFrame"];
final List<String> segmentedTypes = ["ImageSegmented"];
final List<String> binaryTypes = ["ImageBinary"];

// define class to hold port data as part of Node descriptions imported from backend
class PortDescription{
  late String name;
  late String label;
  late String type;
  late bool isInput;
  
  PortDescription.fromDict(Map<String, dynamic> json) {
    name = (json['id'] as String?) ?? "";
    label = (json['name'] as String?) ?? "";
    type = (json['dtype'] as String?) ?? "";
    isInput = (json['is_input'] as bool?) ?? true;
  }
}

class ParameterDescription{
  late String name;
  late String label;
  late ParamType type;
  late Map<String,dynamic> options;
  late bool uiOnly;
  late bool readOnly;
  late bool showInNode;

  ParameterDescription.fromDict(Map<String, dynamic> json) {
    name = (json['id'] as String);
    label = [(json['name'] as String)[0].toUpperCase(),(json['name'] as String).substring(1)].join("");
    options = (json['user_input_options'] as Map<String,dynamic>);
    uiOnly = (json['ui_only'] as bool?) ?? false;
    readOnly = (json['ui_only'] as bool?) ?? false;
    showInNode = (options['show_in_node'] as bool?) ?? false;
    if ((json['user_input_method'] as String?) == "integer")
    {
      type = IntParam(min: options["slider"] == true ? options["min"] ??  0 : options["min"], 
                      max: options["slider"] == true ? options["max"] ??  0 : options["max"], 
                      step: options["step"] ?? 1, 
                      slider: options["slider"] ?? false,
                      unit: "");
    }
    else if ((json['user_input_method'] as String?) == "dropdown")
    {
      type = EnumParam.values(List<String>.from(options["values"]));
    }
    else if ((json['user_input_method'] as String?) == "file_open")
    {
      type = FilePathParam(extensions: List<String>.from(options["extensions"]), mode: FilePickMode.open);
    }
    else if ((json['user_input_method'] as String?) == "file_save")
    {
      type = FilePathParam(extensions: List<String>.from(options["extensions"]), mode: FilePickMode.save);
    }
    else if ((json['user_input_method'] as String?) == "bool")
    {
      type = BoolParam();
    }
    else
    {
      type = TextParam();
    }
  }
  
}


Set<String> categoryList = {};
Set maximisedCategories = {'Input/Output'};

// define class to hold descriptions of Nodes for canvas pallete (distinct from node lists in workflow), imported from backend
class NodeDescription{
  String id = "";
  String name = "";
  String category = "";
  String docs = "";
  String alerts = "";
  List<String> tags = [];
  late Map<String, PortDescription> ports;
  late Map<String, ParameterDescription> parameters;
  NodeDescription.setup({
    required this.id,
    required this.name,
    required this.category,
    required this.docs,
    required this.alerts,
    required this.ports,
    required this.parameters,
    required this.tags,
  });
  NodeDescription.fromDict(Map<String, dynamic> json) {
    id = (json['id'] as String?) ?? "";
    name = (json['name'] as String?) ?? "";
    category = (json['category'] as String?) ?? "";
    categoryList.add(category);
    docs = (json['docs'] as String?) ?? "";
    alerts = (json['alerts'] as String?) ?? "";
    ports = json['ports'] != null
        ? {
            for (final portJson in json['ports'] as List)
              for (final port in [PortDescription.fromDict(portJson)])
                port.name: port,
          }
        : {};
    parameters = json['parameters'] != null
      ? { for (final parameterJSON in json['parameters'] as List)
            for (final parameter in [ParameterDescription.fromDict(parameterJSON)])
              parameter.name: parameter,
      }
      : {};

    // gets list of all ports that present an output image, output data or output segmented data
    List<PortDescription> outputImagePort = ports.values.where((port) => port.isInput == false && imageTypes.contains(port.type)).toList();
    List<PortDescription> outputDataPort = ports.values.where((port) => port.isInput == false && dataTypes.contains(port.type)).toList();
    List<PortDescription> outputSegmentedPort = ports.values.where((port) => port.isInput == false && segmentedTypes.contains(port.type)).toList();
    List<PortDescription> outputBinaryPort = ports.values.where((port) => port.isInput == false && binaryTypes.contains(port.type)).toList();

    // adds tags to node, defining whether it has an image/data/segmented image output and whether it has multiple image/data/segmented outputs
    // whether it has image/data/segmented output defines what context menu options will appear (show data, show image, show overlay)
    // whether it has multiple defines whether a parameter will be shown to choose the default port
    tags = [
      if (outputImagePort.isNotEmpty) "imageOutput",
      if (outputImagePort.length>1) "multipleImageOutput",
      if (outputDataPort.isNotEmpty) "dataOutput",
      if (outputDataPort.length>1) "multipleDataOutput",
      if (outputSegmentedPort.isNotEmpty) "segmentedOutput",
      if (outputSegmentedPort.length>1) "multipleSegmentedOutput",
      if (outputBinaryPort.isNotEmpty) "binaryOutput",
      if (outputBinaryPort.length>1) "multipleBinaryOutput",
    ];

    // where multiple outputs of the same format are present, add parameter to choose the default
    if (tags.contains("multipleImageOutput"))
    {
      parameters["primary_image_output_ui_only"] = (ParameterDescription.fromDict({'id': "primary_image_output_ui_only", 'name': "Primary Image Output", 'user_input_method': "dropdown", 'user_input_options':{'values': outputImagePort.map((port) => port.label).toList()}, 'ui_only': true}));
    }
    if (tags.contains("multipleDataOutput"))
    {
      parameters["primary_data_output_ui_only"] = (ParameterDescription.fromDict({'id': "primary_data_output_ui_only", 'name': "Primary Data Output", 'user_input_method': "dropdown", 'user_input_options':{'values': outputDataPort.map((port) => port.label).toList()}, 'ui_only': true}));
    }
    if (tags.contains("multipleSegmentedOutput"))
    {
      parameters["primary_segmented_output_ui_only"] = (ParameterDescription.fromDict({'id': "primary_segmented_output_ui_only", 'name': "Primary Segmented Output", 'user_input_method': "dropdown", 'user_input_options':{'values': outputSegmentedPort.map((port) => port.label).toList()}, 'ui_only': true}));
    }
    if (tags.contains("multipleBinaryOutput"))
    {
      parameters["primary_binary_output_ui_only"] = (ParameterDescription.fromDict({'id': "primary_binary_output_ui_only", 'name': "Primary Binary Output", 'user_input_method': "dropdown", 'user_input_options':{'values': outputBinaryPort.map((port) => port.label).toList()}, 'ui_only': true}));
    }
  }
}

// get descriptions of nodes from API
Future<Map<String,NodeDescription>> getNodeDefinitionsList() async {
      var response = await AppHttp.client.get(
      Uri.parse('${AppHttp.baseUrl}/operations'),
    headers: {'Accept': 'application/json'},);
    if (response.statusCode == 200) {
      final decodedNodeDescription = (jsonDecode(response.body) as Map<String, dynamic>);
      Map<String, NodeDescription> imageOperationMap = {};
      for (var node in decodedNodeDescription.values)
      {
        var value = NodeDescription.fromDict(node);
        imageOperationMap[value.id] = value;
      }
      //Map<String, NodeDescription> imageOperationMap = {for (var value in decodedNodeDescription.values) NodeDescription.fromDict(value)};
      return imageOperationMap;
  } else {
    throw Exception('Failed to load ImageOperationListItem');
    }
}

Future<List<TypeListItem>> getTypeList() async {
      var response = await AppHttp.client.get(
      Uri.parse('${AppHttp.baseUrl}/types'),
    headers: {'Accept': 'application/json'},);
    if (response.statusCode == 200) {
    // If the server did return a 200 OK response,
    // then parse the JSON.
      final decodedType = (jsonDecode(response.body) as Map<String, dynamic>);
      List<TypeListItem> typeList = [for (var value in decodedType.values) TypeListItem.fromDict(value)];
      return typeList;
  } else {
    // If the server did not return a 200 OK response,
    // then throw an exception.
    throw Exception('Failed to load TypeListItem');
    }
}

late Map<String,NodeDescription> nodeDefinitionsList;


// extends NodeEditorController with custom commands for adding, deleting and editing nodes and
// adding and deleting connections to call relevant backend functions
class CustomNodeEditorController extends NodeEditorController
{
  int identifier = 0;

  // called when a node is added, communicates with backend and creates a node in WorkFlow
  void onNodeAdd(NodeInstance node) async
  {
      // tells backend to create a node and awaits response
      var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/new_node'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode({
        "image_operation": node.definition.type, 
        "id": node.id}),
    );
    // decodes response from json to map
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);
      if (responseDecode["status"] == "completed") 
      {
        // if node is associated with a warning, this is returned from the API and displayed to the user
        if(responseDecode["warning"]!=null)
        {
          errorController.popDialogue("Warning", responseDecode["warning"],[]);
        }

      }
      // if the response is not that a node with the correct id was created in backend, delete the node from frontend
      if (responseDecode["status"] != "completed")
      {
        deleteNode(node.id);
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "API failed to create node.", errorDetails);
      }
    }
    else
    {
      deleteNode(node.id);
      errorController.popDialogue("Error", "Connection failed on adding node.",[]);
    }
  }

  void onRemove(Iterable<NodeId> nodes, Iterable<EdgeId> edges) async
  {
      // tells backend to create a node and awaits response
      var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/remove'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode({"nodes": nodes.toList(), "edges": edges.toList()}),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);
      if (responseDecode["status"] == "failed")
      {
        // if removal wasn't sucessful on backend, undo removal on frontend
        undo();
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "API failed to remove element.", errorDetails);
      }
    }
    else
    {
      undo();
      errorController.popDialogue("Error", "Connection failed on graph element removal.",[]);
    }

  }
  
  void onConnectionAdd(Edge connection) async
  {
      var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/add_connection'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode({
        "id": connection.id,
        "source_node": connection.source.node, 
        "source_port": connection.source.port, 
        "target_node": connection.target.node,
        "target_port": connection.target.port}),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);
      if (responseDecode["status"] == "failed")
      {
        remove(edges:[connection.id]);
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "API failed to create connection.", errorDetails);
      }
      else if(responseDecode["warning"]!=null)
      {
        errorController.popDialogue("Warning", responseDecode["warning"],[]);
      }
    }
    else
    {
      remove(edges:[connection.id]);
      errorController.popDialogue("Error", "Connection failed on adding connection.",[]);
    }
  }
  
  void onSetParams(NodeId id, Map<String, Object?> values) async
  {
    var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/set_params'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode({"node_id": id.value, "values": values}),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);
      if (responseDecode["status"] == "failed")
      {
        undo();
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "API failed to update parameter.", errorDetails);
      }
    else
      {

      }
    }
    else
    {
      undo();
      errorController.popDialogue("Error", "Connection failed changing parameter.",[]);
    }
  }
  
  // tells the API to clear the WorkFlow. returns `failed` on error.
  void onClear() async
  {
    var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/clear'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode("clear"),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);
      if (responseDecode["status"] == "failed")
      {
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "API failed to clear pipeline.", errorDetails);
        //return "failed";
      }
      else
      {
        clear();
      }
    }
    else
    {
      errorController.popDialogue("Error", "Connection failed clearing pipeline.",[]);
    }
  }

  void onLoad(LogicDocument logic, DesignDocument design) async
  {
    var response = await AppHttp.client.post(
      Uri.parse('${AppHttp.baseUrl}/load'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: json.encode({"nodes":logic.nodes, "edges":logic.edges}),
    );
    if (response.statusCode == 200)
    {
      var responseDecode = json.decode(response.body);
      if (responseDecode["status"] == "failed")
      {
        
        List<String> errorDetails = List<String>.from(responseDecode['error']);
        errorController.popDialogue("Error", "API failed to load pipeline.", errorDetails);
      }
      else
      {
        load(logic, design);
      }
    }
    else
    {
      errorController.popDialogue("Error", "Connection failed loading pipeline.",[]);
    }

  }

  CustomNodeEditorController({
    required super.registry,
  });

  @override
  void remove({
    Iterable<NodeId> nodes = const [],
    Iterable<EdgeId> edges = const [],
    bool userAction = false,
  }) {
    // remove is used to remove edges, remove nodes and to remove selections (ie, a node with attached edges, a group of nodes)
    // This is done with as a single command with a single undo step.
    // Because this is a single command with a single undo, it needs to be sent to the backend as a single command with a single response

    super.remove(
      nodes: nodes,
      edges: edges,
      userAction: userAction
    );
    onRemove(nodes, edges);


  }
  
  @override
  NodeInstance addNode(
    String type, {
    required Offset position,
    Map<String, Object?>? params,
    NodeId? id,
    String? title,
    bool select = true,
  }) {
    // overrides addNode to custom ID on addition and run onNodeAdd
    // newID in format node.image_operation_name.integer
    String newID = ["node", type.toString(), identifier].join(".");
    // increment identifier
    identifier ++ ;

    // run normal addNode function
    final newNode = super.addNode(
      type,
      position: position,
      params: params,
      id: NodeId(newID),
      title: title,
      select: select,
    );

    // call onNodeAdd
    onNodeAdd(newNode);
    return(newNode);
  }

  @override
  Edge? connect(
    PortRef a,
    PortRef b, {
    EdgeStyle? style,
    String? label,
    bool userAction = false,
  })
  // overrides the connect function to create a new edge
  // this will have a default id in the form connection.######### which is created by the connect function
  // this id will then be passed to the backend, rather than using the previous iterating integer id method
  // there is an option to copy the entire connect code to the override to adjust how connection ids are generated, but doesn't seem
  // worth the effort
  {
    final Edge? edge = super.connect(a, b,
      style:style,
      label:label,
      userAction:userAction);

    if (edge != null){
      onConnectionAdd(edge);
    }
    return edge;
  }

  @override
  void setParams(NodeId id, Map<String, Object?> values) 
  {
    super.setParams(id, values);
    Map<String, Object?> backendParameters = {};
    for (var parameter in values.keys)
    {
      if (parameter != "primary_output_ui_only")
      {
        backendParameters[parameter] = values[parameter];
      }
    }
    onSetParams(id, backendParameters);
  }

  @override
  void undo() {
    // overrides undo for changes to nodes/edges
    // changes to id not needed (or possible here), as custom ID would have been created on initial element addition
    // logic:
    // if undoing an add command, c = AddElementsCommand -> opposite is remove
    // if undoing a remove command, c = RemoveElementsCommand -> opposite is add
    final c = history.takeUndo();
    if (c != null) {
      batch(() => c.revert(this));

      if (c is RemoveElementsCommand) {
        for (final node in c.nodes) {
          onNodeAdd(node);
        }
        for (final connection in c.edges){
          onConnectionAdd(connection);
        }
      }
      else if (c is AddElementsCommand)
      {
        final nodeIDs = [for (final node in c.nodes) node.id];
        final edgeIDs = [for (final edge in c.edges) edge.id];
        onRemove(nodeIDs, edgeIDs);
      }
      else if (c is SetParamsCommand)
      {
        onSetParams(c.id, c.before);
      }
    }
  }

  @override
  void redo() {
    // likewise for redo-ing undone additions
    // logic:
    // redoing an add command results in an c=AddElementsCommand
    // redoing a delete command results in c=RemoveElementsCommand
    final c = history.takeRedo();
    if (c != null) {
      batch(() => c.apply(this));

      if (c is AddElementsCommand) {
        for (final node in c.nodes) {
          onNodeAdd.call(node);
        }
          for (final connection in c.edges){
          onConnectionAdd(connection);
        }
      }
      else if (c is RemoveElementsCommand){
        final nodeIDs = [for (final node in c.nodes) node.id];
        final edgeIDs = [for (final edge in c.edges) edge.id];
        onRemove(nodeIDs, edgeIDs);
      }
      else if (c is SetParamsCommand)
      {
        onSetParams(c.id, c.after);
      }
    }
  }
  
  @override
  void addElements(
    List<NodeInstance> nodes,
    List<Edge> edges, {
    String label = 'Add',
  }) {
    // logically, this function might at some point be used to addElements, but I've not yet found a
    // situation where its called
    super.addElements(nodes, edges, label: label);

    for (final node in nodes) {
      onNodeAdd.call(node);
    }

  }
}

class WorkflowCanvas extends StatefulWidget {
  final Future<List<dynamic>>? initDataFuture;
  const WorkflowCanvas({
    super.key,
    this.initDataFuture,
    });
  @override
    State<WorkflowCanvas> createState() => _WorkflowCanvasState();
}

class _WorkflowCanvasState extends State<WorkflowCanvas> {
  // Safe: Handled once per page lifecycle
  late CustomNodeEditorController controller;
  bool _isControllerInitialized = false;
  late final Future<void> _initDataFuture;
  

  void onMenuCommand() async {
    if (fileController.command == "clear")
    {
      // calls controller.onClear to clear graph on sucesfful API response
      controller.onClear();
    }
    else if (fileController.command == "save")
    {
      final logicJson = controller.exportLogic().toJsonString();         
      final designJson = controller.exportDesign().toJsonString();
      final output = [logicJson, designJson].join("****");
      final file = File(fileController.path);
      await file.writeAsString(output);
    }
    else if (fileController.command == "load")
    {
      final file = File(fileController.path);
      if (await file.exists())
      {
        final input = await file.readAsString();
        final logicJson = input.split("****")[0];
        final designJson = input.split("****")[1];
        final logic = LogicDocument.fromJsonString(logicJson);
        final design = DesignDocument.fromJsonString(designJson);
        // calls controller.onClear to load graph on sucesfful API response
        controller.onLoad(logic, design);


        
      }
      

    }

  }

  @override
  void initState() 
  {
    super.initState();
    // initialises graph once on initialisation (avoids having graph accidently wiped on rebuild)
    _initDataFuture = (widget.initDataFuture ?? Future.wait([getNodeDefinitionsList(), getTypeList()])).then((data)
    {
      // get typeList from http
      final typeList = data[1];
      // get nodeDefinitionsList from http
      nodeDefinitionsList = data[0];
      // convert typeList to actual PortType instances
      final portTypes = {
        for (var type in typeList)
          type.name: PortType(type.name, color: type.color, compatibleWith: Set<String>.from(type.compatibleWith)),
      };
      // define node registry based on nodeDefinitionsList
      final registry = NodeRegistry(definitions: [
        for (var nodeDef in nodeDefinitionsList.values)
          NodeDefinition(
            type: nodeDef.id,
            title: nodeDef.name,
            defaultSize: Size(175,1),
            minSize: Size(50,1),
            showMenu: false,
            category: nodeDef.category, 
            variant: NodeVariant.dynamic,
            copyable: false,
            tags: nodeDef.tags,
            style: NodeStyle(headerColor: Color(0xFF888888)),
            ports: [
              for (var port in nodeDef.ports.values)
                if (port.isInput)
                  PortSpec.input(port.name, label: port.label, side: PortSide.top, type: portTypes[port.type] ?? PortType.any)
                else
                  PortSpec.output(port.name, label: port.label, side: PortSide.bottom, type: portTypes[port.type] ?? PortType.any),
            ],
            params: [
              for (var parameter in nodeDef.parameters.values)
                  ParamSpec(parameter.name, parameter.type, label: parameter.label, defaultValue: parameter.options["default"], showInNode: parameter.showInNode) // set showinNode to have visible parameter changers in node showInNode: true)
            ],
          ),
      ]);
      // create node pallete based on registry
      controller = CustomNodeEditorController(registry: registry);
      _isControllerInitialized = true;

      controller.canvasSettings.value = const CanvasSettings(
        gridStyle: GridStyle.none,     // none, dots, lines, cross
        gridSpacing: 20,                // also the snapping step
        majorEvery: 5,                  // major line every 5 cells (≤ 1 disables)
        snapToGrid: true,               // node moves and resizes
        snapEdgesToGrid: true,          // edge waypoints
        defaultEdgeStyle: EdgeStyle(pathType: EdgePathType.smoothStep),
        gridColor: null, majorGridColor: null, backgroundColor: null,
      );
    });

  fileController.addListener(onMenuCommand);
  }
  


  @override
  void dispose() {
    if (_isControllerInitialized) {
      controller.dispose();
    }
    fileController.removeListener(onMenuCommand);
    super.dispose();
  }



  @override
  Widget build(BuildContext context) {

  return Scaffold(
    body: Center(
      child: FutureBuilder<void>(
        future: _initDataFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const CircularProgressIndicator();
            } 
            else if (snapshot.hasError) {
              return Text('Error: ${snapshot.error}');
              } 
              else{
                final nodePallete = NodePalette(
                  controller: controller,
                  mode: NodePaletteMode.drag,        // click, drag or both
                  layout: NodePaletteLayout.compact,    // list, grid or compact
                  showSearch: true,
                  showFilters: false,                 // category chips + port type filter
                  //title: 'Image Operations',
                  filter: (def) => !def.tags.contains('hidden'),
                  categoryOrder: ['Input/Output'],
                  initiallyCollapsed: categoryList.difference(maximisedCategories),
                  itemBuilder: null,                 // custom item (tap / drag still handled)
                  headerBuilder: null,               // custom category header
                  );
                
                // Once the canvas is defined, need to add nodeMenuActions for right click context menu for nodes,
                // to allow option to present image in either left or right canvas.
                // NOTE: canvas contains nodeMenuActions: Extra actions of the node overlay / context menu.
                // menus contains NodeMenuAction, a custom action of the node menu. Create nodeMenuActions then add as nodeMenuActions list in canvas

                // nodeMenuActions.isVisible used to target specific menu items to specific node types using tags, for example:
                //      isVisible: (node) => node.definition.tags.contains("imageOutput")
                // will make NodeMenuAction only visible if the nodes definition has tag "imageOutput"

                void showNode(NodeId node, bool overlay, String direction)
                {
                  final Map<String,ImageStateController> imageControllerMap = {'left': leftCanvas, 'right': rightCanvas}; 
                  late String portId;

                  // if overlay == true, then this is adding an overlay over an existing image, so imageController.portId and nodeId stay the same
                  // and overlayNode and overlayPort are updated
                  if (overlay)
                  {
                    // if imageController.overlay == True, then toggle overlay off
                    if (imageControllerMap[direction]!.overlay) 
                    {
                      imageControllerMap[direction]!.overlay = false;
                      imageControllerMap[direction]!.updateImageSelection(
                        nodeID: imageControllerMap[direction]!.nodeID, 
                        portID: imageControllerMap[direction]!.portID, 
                        z: imageControllerMap[direction]!.z,
                        overlay: false);
                    }
                    else
                    {
                      // get portId - if node is tagged as multipleSegmentedOutput, use paramter to get default port ID.
                      // if node is not tagged as multipleSegmentedOutput, only one output port with type ImageSegmented, so grab that
                      portId = controller.graph.node(node)!.definition.tags.contains("multipleSegmentedOutput") ? 
                        controller.graph.node(node)!.params["primary_segmented_output_ui_only"].toString() :
                        controller.graph.node(node)!.ports.firstWhere((port) => (port.isOutput && segmentedTypes.contains(port.type.name)) || (port.isOutput && binaryTypes.contains(port.type.name))).id;

                      // update imageController with same nodeId and PortID but new OverlayNodeId and OverlayPortId
                      imageControllerMap[direction]!.updateImageSelection(
                        nodeID: imageControllerMap[direction]!.nodeID, 
                        portID: imageControllerMap[direction]!.portID, 
                        z: imageControllerMap[direction]!.z,
                        overlay: true,
                        overlayNodeID: node.value,
                        overlayPortID: portId);
                    }
                  }
                  // if overlay == false, then this is changing the image and imageController.nodeId and portId are updated
                  else
                  {
                    // get portId - if node is tagged as multipleImageOutput, use paramter to get default port ID.
                    // if node is not tagged as multipleImageOutput, only one image output port, so grab that
                    portId = controller.graph.node(node)!.definition.tags.contains("multipleImageOutput") ? 
                    controller.graph.node(node)!.params["primary_image_output_ui_only"].toString() :
                    controller.graph.node(node)!.ports.firstWhere((port) => port.isOutput && imageTypes.contains(port.type.name)).id;

                    // update imageController with new nodeId and PortID and same OverlayNodeId and OverlayPortId
                    imageControllerMap[direction]!.updateImageSelection(
                      nodeID:  node.value, 
                      portID: portId, 
                      z: 0, // set to 0 to take into account changes in z-dimension size
                      overlay: imageControllerMap[direction]!.overlay,
                      overlayNodeID: imageControllerMap[direction]!.overlayNodeID,
                      overlayPortID: imageControllerMap[direction]!.overlayPortID );
                  }

                  if (imageControllerMap[direction]!.isLocked == true)
                  {
                    errorController.popDialogue("Warning", "$direction canvas is currently locked, unlock to see updated image.",[]);
                  }

                }
                
                void showData(NodeId node) async
                {
                  // gets a WindowRegistry from context passed down from MainView
                  final WindowRegistry windowRegistry = WindowRegistry.of(context);
                  late String portId;

                  // get portId - if node is tagged as multipleDataOutput, use paramter to get default port ID.
                  // if node is not tagged as multipleDataOutput, only one output port with type as a dataType, so grab that
                  portId = controller.graph.node(node)!.definition.tags.contains("multipleDataOutput") ? 
                    controller.graph.node(node)!.params["primary_data_output_ui_only"].toString() :
                    controller.graph.node(node)!.ports.firstWhere((port) => port.isOutput && dataTypes.contains(port.type.name)).id;
                  
                  // try to get the Data from getDataData
                  late DataData? data;
                  data = await getDataData(nodeID: node.value, portID: portId);

                  // if getDataData didn't fail
                  if(data != null)
                  {
                    // gets title (currently from node title (eg, Measure))
                    final String title = controller.graph.node(node)!.definition.title.toString();
                    // sets up WindowEntry and controller for dialog window
                    late final WindowEntry entry;
                    final DialogWindowController dataController;
                    dataController = DialogWindowController.shrinkWrap(
                      resizable: true, //switch size and resiable lines and remove shrinkwrap for fixed size
                      //size: const Size(400, 400), 
                      delegate: UnregisterDialogWindowControllerDelegate(unRegister: () => windowRegistry.unregister(entry)),
                      title: title,
                      //parent: windowController, // this line makes the widget modal v modeless
                      );
                      // defines actual content of the window
                    entry = WindowEntry(controller: dataController, builder: (BuildContext context) => 
                      DataWindowContent(dataWindowController: dataController, title: title, content: data!)); 
                    // registers the window
                    windowRegistry.register(entry);
                  }

                }
                
                final leftCanvasImageCommand = NodeMenuAction(icon: Icons.arrow_left, 
                                                          label: "View Left",
                                                          isVisible: (node) => node.definition.tags.contains("imageOutput"),
                                                          onSelected: (controller, node) => showNode(node.id, false, "left"),);       

                final rightCanvasImageCommand = NodeMenuAction(icon: Icons.arrow_right, 
                                                          label: "View Right", 
                                                          isVisible: (node) => node.definition.tags.contains("imageOutput"),
                                                          onSelected: (controller, node) => showNode(node.id, false, "right"),);
                
                final leftCanvasOverlayCommand = NodeMenuAction(icon: Icons.arrow_circle_left_outlined, 
                                                          label: "Toggle Overlay Left",
                                                          isVisible: (node) => node.definition.tags.indexWhere(["segmentedOutput","binaryOutput"].contains) > -1,//node.definition.tags.contains("segmentedOutput"),
                                                          onSelected: (controller, node) => showNode(node.id, true, "left"),); 

                final rightCanvasOverlayCommand = NodeMenuAction(icon: Icons.arrow_circle_right_outlined, 
                                                          label: "Toggle Overlay Right",
                                                          isVisible: (node) => node.definition.tags.indexWhere(["segmentedOutput","binaryOutput"].contains) > -1,
                                                          onSelected: (controller, node) => showNode(node.id, true, "right"),);

                final showDataCommand = NodeMenuAction(icon: Icons.table_rows_outlined, 
                                                          label: "Show Data",
                                                          isVisible: (node) => node.definition.tags.contains("dataOutput"),
                                                          onSelected: (controller, node) => showData(node.id),); 
                final canvas = 
                NodeCanvas(
                  controller: controller, 
                  // defines services for Node Editor menu (double click a node/right click and edit)
                  services: NodeEditorServices(
                    // the widget used for editing parameters defined as FilePathParam - allows a load/save dialogue to open
                    pickFile: (context, param) async => param.mode == FilePickMode.open ? 
                      await FileExplorer.open(context, fileTypes: [FileTypeFilter(label: param.extensions.join(", "), extensions: param.extensions)],):
                      await FileExplorer.save(context, initialFileName: "",fileTypes: [FileTypeFilter(label: param.extensions.join(", "), extensions: param.extensions)],)
                    ),
                    // add custome Node right click context menu options, defined above
                  nodeMenuActions: [leftCanvasImageCommand, rightCanvasImageCommand,leftCanvasOverlayCommand,rightCanvasOverlayCommand, showDataCommand],);

                final output = Row(spacing: 2, children: [
                  Expanded(child:
                    Container(decoration: BoxDecoration(
                                          borderRadius: BorderRadius.all(Radius.circular(4)),
                                          shape: BoxShape.rectangle,
                                          border: Border.all(
                                            color: Colors.grey.shade600,
                                            width: 2,)
                                            ),
                                          child: canvas,)),
                  SizedBox(width: 200, 
                  child: 
                    Container(decoration: BoxDecoration(
                      borderRadius: BorderRadius.all(Radius.circular(4)),
                      shape: BoxShape.rectangle,
                      border: Border.all(color: Colors.grey.shade600, width:2)),
                      child: nodePallete 
                    )),                  
                  ]);
                return output;
                } 
              },
            )
    )
    );
  } 
}


