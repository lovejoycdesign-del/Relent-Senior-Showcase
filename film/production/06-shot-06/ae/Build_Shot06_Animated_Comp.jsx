// RELENT Shot 06 — build editable animated composition in After Effects
// Run: File > Scripts > Run Script File…
// Or: AfterFX.exe -r "path/to/this.jsx"
// ES3 only. Creates project + 6s / 24fps / 1920x1080 comp with walk keyframes.

(function () {
  app.beginUndoGroup("RELENT Shot 06 Animated Comp");

  var scriptFile = File($.fileName);
  var shotRoot = scriptFile.parent.parent; // 06-shot-06
  var envFolder = new Folder(shotRoot.fsName + "/layers/environment");
  var charFolder = new Folder(shotRoot.fsName + "/layers/character");
  var jointsFile = new File(charFolder.fsName + "/joints.json");

  function importFootage(file) {
    if (!file.exists) return null;
    var io = new ImportOptions(file);
    if (!io.canImportAs(ImportAsType.FOOTAGE)) return null;
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }

  function readJoints() {
    if (!jointsFile.exists) return null;
    jointsFile.open("r");
    var txt = jointsFile.read();
    jointsFile.close();
    // Minimal parse for {"shoulder":[x,y],...} — AE ExtendScript has no JSON.parse in older builds
    var out = {};
    var re = /"([^"]+)"\s*:\s*\[\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\]/g;
    var m;
    while ((m = re.exec(txt)) !== null) {
      out[m[1]] = [parseFloat(m[2]), parseFloat(m[3])];
    }
    return out;
  }

  var joints = readJoints();
  var comp = app.project.items.addComp("RELENT_Shot06_CorktreeRd_Animated", 1920, 1080, 1, 6, 24);
  comp.bgColor = [8 / 255, 8 / 255, 8 / 255];

  // Environment
  var envItem = importFootage(new File(envFolder.fsName + "/00-env-clean.png"));
  var fgItem = importFootage(new File(envFolder.fsName + "/03-foreground.png"));
  var envLayer = null;
  var fgLayer = null;
  if (envItem) {
    envLayer = comp.layers.add(envItem);
    envLayer.name = "ENV_clean";
    // Camera-follow drift (position X)
    envLayer.property("Position").setValueAtTime(0, [960 - 40, 540]);
    envLayer.property("Position").setValueAtTime(6, [960 - 280, 540]);
  }
  if (fgItem) {
    fgLayer = comp.layers.add(fgItem);
    fgLayer.name = "ENV_corktree_sign";
    fgLayer.property("Position").setValueAtTime(0, [960 - 10, 540]);
    fgLayer.property("Position").setValueAtTime(6, [960 - 60, 540]);
  }

  // Character parts (bottom → top draw order when added; AE stacks newest on top)
  var order = [
    "thigh-far", "shin-far", "foot-far",
    "thigh-near", "shin-near", "foot-near",
    "torso", "arm-upper", "arm-lower", "hand", "head"
  ];
  var layers = {};
  var i;
  for (i = 0; i < order.length; i++) {
    var item = importFootage(new File(charFolder.fsName + "/" + order[i] + ".png"));
    if (!item) continue;
    var lyr = comp.layers.add(item);
    lyr.name = "CHAR_" + order[i];
    layers[order[i]] = lyr;
  }

  // Scale character to approved prominence (~900px tall / 662 torso height)
  var scalePct = (900 / 662) * 100;
  var groundY = 1035;
  var heroX = 780;
  var torso = layers["torso"];
  if (torso) {
    torso.property("Scale").setValue([scalePct, scalePct]);
    // Anchor toward hip if joints known
    if (joints && joints["hip-near"]) {
      torso.property("Anchor Point").setValue(joints["hip-near"]);
    }
    torso.property("Position").setValue([heroX, groundY - 40]);
  }

  function setScaleAll() {
    var k;
    for (k in layers) {
      if (layers.hasOwnProperty(k) && k !== "torso") {
        layers[k].property("Scale").setValue([scalePct, scalePct]);
      }
    }
  }
  setScaleAll();

  // Parent chain (approximate cutout rig)
  function parentTo(childName, parentName, jointName) {
    var child = layers[childName];
    var parent = layers[parentName];
    if (!child || !parent) return;
    child.parent = parent;
    if (joints && joints[jointName]) {
      child.property("Anchor Point").setValue(joints[jointName]);
    }
  }

  parentTo("shin-far", "thigh-far", "knee-far");
  parentTo("foot-far", "shin-far", "ankle-far");
  parentTo("thigh-far", "torso", "hip-far");
  parentTo("shin-near", "thigh-near", "knee-near");
  parentTo("foot-near", "shin-near", "ankle-near");
  parentTo("thigh-near", "torso", "hip-near");
  parentTo("arm-upper", "torso", "shoulder");
  parentTo("arm-lower", "arm-upper", "elbow");
  parentTo("hand", "arm-lower", "wrist");
  parentTo("head", "torso", "head");

  // Walk keyframes — contact / down / passing / up (degrees)
  // One cycle ~ 24f at 24fps; loop across 6s
  function deg(rad) { return rad * 180 / Math.PI; }

  function setRotKeys(layer, keyTimes, keyVals) {
    if (!layer) return;
    var rot = layer.property("Rotation");
    var t;
    for (t = 0; t < keyTimes.length; t++) {
      rot.setValueAtTime(keyTimes[t], keyVals[t]);
    }
  }

  // Pocket walk sample over one second, then repeat by expression
  var times = [0, 0.25, 0.5, 0.75, 1.0];
  // near leg
  setRotKeys(layers["thigh-near"], times, [deg(0.32), deg(0.18), deg(-0.05), deg(-0.28), deg(0.32)]);
  setRotKeys(layers["shin-near"], times, [deg(-0.08), deg(-0.42), deg(-0.55), deg(-0.2), deg(-0.08)]);
  setRotKeys(layers["foot-near"], times, [deg(0.05), deg(-0.12), deg(0.18), deg(0.28), deg(0.05)]);
  // far leg (phase +0.5)
  setRotKeys(layers["thigh-far"], times, [deg(-0.05), deg(-0.28), deg(0.32), deg(0.18), deg(-0.05)]);
  setRotKeys(layers["shin-far"], times, [deg(-0.55), deg(-0.2), deg(-0.08), deg(-0.42), deg(-0.55)]);
  setRotKeys(layers["foot-far"], times, [deg(0.18), deg(0.28), deg(0.05), deg(-0.12), deg(0.18)]);
  // pocketed arm
  setRotKeys(layers["arm-upper"], times, [deg(-0.16), deg(-0.12), deg(-0.16), deg(-0.2), deg(-0.16)]);
  setRotKeys(layers["arm-lower"], times, [deg(0.78), deg(0.82), deg(0.78), deg(0.74), deg(0.78)]);
  setRotKeys(layers["head"], times, [deg(0), deg(-0.04), deg(0), deg(0.04), deg(0)]);

  // Loop rotations with expression
  function loopExpr(layer) {
    if (!layer) return;
    layer.property("Rotation").expression =
      "loopOut('cycle');";
  }
  var names = ["thigh-near","shin-near","foot-near","thigh-far","shin-far","foot-far","arm-upper","arm-lower","head"];
  for (i = 0; i < names.length; i++) loopExpr(layers[names[i]]);

  // Hero travels forward slightly; env already drifts
  if (torso) {
    torso.property("Position").setValueAtTime(0, [720, groundY - 40]);
    torso.property("Position").setValueAtTime(6, [940, groundY - 40]);
  }

  // Save project next to ae folder
  var projFile = new File(shotRoot.fsName + "/ae/RELENT_Shot06_CorktreeRd.aep");
  app.project.save(projFile);

  app.endUndoGroup();
  alert("Shot 06 animated comp built and saved:\n" + projFile.fsName + "\n\nVerify walk, parenting, and env drift in the timeline.");
})();
