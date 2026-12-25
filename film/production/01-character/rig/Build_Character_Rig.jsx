/*
  RELENT front-view cutout rig for After Effects.
  Run with File > Scripts > Run Script File, or:
  AfterFX.exe -r "this file"
  Parents, anchors, and a 24fps walk starter. No third-party plugin required.
*/
(function () {
  var root = "C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/film/production/01-character/layers/front/";
  var savePath = "C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/film/production/01-character/rig/RELENT_Character_Rig.aep";
  var order = [
    "thigh-l", "shin-l", "foot-l", "thigh-r", "shin-r", "foot-r",
    "arm-upper-l", "arm-lower-l", "hand-l", "arm-upper-r", "arm-lower-r", "hand-r",
    "torso", "head"
  ];
  var joints = {
    "head": [117, 150],
    "shoulder-l": [48, 160], "shoulder-r": [184, 160],
    "elbow-l": [30, 246], "elbow-r": [202, 246],
    "wrist-l": [28, 326], "wrist-r": [204, 326],
    "hip-l": [78, 378], "hip-r": [154, 378],
    "knee-l": [68, 522], "knee-r": [164, 522],
    "ankle-l": [62, 616], "ankle-r": [170, 616],
    "torso": [116, 378]
  };
  var pivot = {
    "head": "head",
    "torso": "torso",
    "arm-upper-l": "shoulder-l", "arm-upper-r": "shoulder-r",
    "arm-lower-l": "elbow-l", "arm-lower-r": "elbow-r",
    "hand-l": "wrist-l", "hand-r": "wrist-r",
    "thigh-l": "hip-l", "thigh-r": "hip-r",
    "shin-l": "knee-l", "shin-r": "knee-r",
    "foot-l": "ankle-l", "foot-r": "ankle-r"
  };
  var parentOf = {
    "head": "torso",
    "arm-upper-l": "torso", "arm-upper-r": "torso",
    "arm-lower-l": "arm-upper-l", "arm-lower-r": "arm-upper-r",
    "hand-l": "arm-lower-l", "hand-r": "arm-lower-r",
    "thigh-l": "torso", "thigh-r": "torso",
    "shin-l": "thigh-l", "shin-r": "thigh-r",
    "foot-l": "shin-l", "foot-r": "shin-r"
  };

  function keepAnchor(layer, point) {
    var anchor = layer.property("Anchor Point");
    var position = layer.property("Position");
    var was = anchor.value;
    var at = position.value;
    anchor.setValue(point);
    position.setValue([at[0] + (point[0] - was[0]), at[1] + (point[1] - was[1])]);
  }

  app.beginUndoGroup("RELENT character rig");
  var comp = app.project.items.addComp("RELENT_front_rig", 1920, 1080, 1, 8, 24);
  var layers = {};
  var i;
  for (i = 0; i < order.length; i++) {
    var name = order[i];
    var file = new File(root + name + ".png");
    if (!file.exists) {
      alert("Missing layer: " + file.fsName);
      app.endUndoGroup();
      return;
    }
    var item = app.project.importFile(new ImportOptions(file));
    item.name = name;
    var layer = comp.layers.add(item);
    layer.name = name;
    keepAnchor(layer, joints[pivot[name]]);
    layers[name] = layer;
  }
  for (i = 0; i < order.length; i++) {
    var child = order[i];
    if (parentOf[child]) layers[child].parent = layers[parentOf[child]];
  }

  function swing(layer, frame, degrees) {
    var prop = layer.property("Rotation");
    prop.setValueAtTime(frame / 24, degrees);
  }
  var left = layers["thigh-l"];
  var right = layers["thigh-r"];
  var armL = layers["arm-upper-l"];
  var armR = layers["arm-upper-r"];
  var frames = [0, 12, 24, 36, 48];
  for (i = 0; i < frames.length; i++) {
    var sign = i % 2 === 0 ? 1 : -1;
    swing(left, frames[i], 18 * sign);
    swing(right, frames[i], -18 * sign);
    swing(armL, frames[i], -16 * sign);
    swing(armR, frames[i], 16 * sign);
  }

  var out = new File(savePath);
  app.project.save(out);
  app.endUndoGroup();
})();
