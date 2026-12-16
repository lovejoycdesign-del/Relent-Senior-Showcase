// RELENT Shot 06 — Rig v4
// Precomp character at native 180x690 / 100% scale.
// CRITICAL FIX: set anchors (preserving visuals), then parent with
// keep-world — do NOT overwrite Position with joint deltas (that
// exploded the rig in v1–v3 when parent space ≠ assumed canvas space).
// ES3 only.

(function () {
  app.beginUndoGroup("RELENT Shot 06 Rig v4");

  var scriptFile = File($.fileName);
  var shotRoot = scriptFile.parent.parent;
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
    if (!jointsFile.exists) return {};
    jointsFile.open("r");
    var txt = jointsFile.read();
    jointsFile.close();
    var out = {};
    var re = /"([^"]+)"\s*:\s*\[\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\]/g;
    var m;
    while ((m = re.exec(txt)) !== null) {
      out[m[1]] = [parseFloat(m[2]), parseFloat(m[3])];
    }
    return out;
  }

  function deg(r) { return r * 180 / Math.PI; }

  // Move anchor without shifting the layer visually (comp space, unparented).
  function setAnchorKeepVisual(layer, jt) {
    var pos = layer.property("Position").value;
    var oldA = layer.property("Anchor Point").value;
    layer.property("Anchor Point").setValue(jt);
    layer.property("Position").setValue([
      pos[0] + (jt[0] - oldA[0]),
      pos[1] + (jt[1] - oldA[1])
    ]);
  }

  app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
  app.newProject();

  var J = readJoints();
  var CW = 180;
  var CH = 690;
  var CX = CW / 2;
  var CY = CH / 2;

  var charComp = app.project.items.addComp("CHAR_side_rig", CW, CH, 1, 6, 24);
  charComp.bgColor = [0, 0, 0];

  var order = [
    "thigh-far", "shin-far", "foot-far",
    "thigh-near", "shin-near", "foot-near",
    "torso", "arm-upper", "arm-lower", "hand", "head"
  ];
  var L = {};
  var i;
  for (i = 0; i < order.length; i++) {
    var item = importFootage(new File(charFolder.fsName + "/" + order[i] + ".png"));
    if (!item) continue;
    var lyr = charComp.layers.add(item);
    lyr.name = order[i];
    lyr.property("Anchor Point").setValue([CX, CY]);
    lyr.property("Position").setValue([CX, CY]);
    lyr.property("Scale").setValue([100, 100]);
    lyr.property("Rotation").setValue(0);
    L[order[i]] = lyr;
  }

  // 1) Set every joint anchor while layers are still unparented (keeps stack).
  var anchorMap = {
    "torso": "hip-near",
    "thigh-near": "hip-near",
    "shin-near": "knee-near",
    "foot-near": "ankle-near",
    "thigh-far": "hip-far",
    "shin-far": "knee-far",
    "foot-far": "ankle-far",
    "arm-upper": "shoulder",
    "arm-lower": "elbow",
    "hand": "wrist",
    "head": "head"
  };
  for (var name in anchorMap) {
    if (L[name] && J[anchorMap[name]]) {
      setAnchorKeepVisual(L[name], J[anchorMap[name]]);
    }
  }

  // 2) Parent leaf→root. Default parenting KEEDS world transform.
  //    Do not write Position afterwards.
  function parentKeepWorld(childName, parentName) {
    if (!L[childName] || !L[parentName]) return;
    L[childName].parent = L[parentName];
  }

  parentKeepWorld("thigh-near", "torso");
  parentKeepWorld("shin-near", "thigh-near");
  parentKeepWorld("foot-near", "shin-near");
  parentKeepWorld("thigh-far", "torso");
  parentKeepWorld("shin-far", "thigh-far");
  parentKeepWorld("foot-far", "shin-far");
  parentKeepWorld("arm-upper", "torso");
  parentKeepWorld("arm-lower", "arm-upper");
  parentKeepWorld("hand", "arm-lower");
  parentKeepWorld("head", "torso");

  function setRot(name, t, v) {
    if (!L[name]) return;
    L[name].property("Rotation").setValueAtTime(t, v);
  }
  function applyPose(t, p) {
    setRot("thigh-near", t, deg(p[0]));
    setRot("shin-near", t, deg(p[1]));
    setRot("foot-near", t, deg(p[2]));
    setRot("thigh-far", t, deg(p[3]));
    setRot("shin-far", t, deg(p[4]));
    setRot("foot-far", t, deg(p[5]));
    setRot("arm-upper", t, deg(p[6]));
    setRot("arm-lower", t, deg(p[7]));
    setRot("head", t, deg(p[8]));
  }

  // Neutral first (t=0) — all zeros so Checkpoint C is a clean assembly proof.
  var poses = {
    neutral: [0, 0, 0, 0, 0, 0, 0, 0, 0],
    contact: [0.32, -0.08, 0.05, -0.05, -0.55, 0.18, -0.16, 0.78, 0],
    down: [0.18, -0.42, -0.12, -0.28, -0.2, 0.28, -0.12, 0.82, -0.03],
    passing: [-0.05, -0.55, 0.18, 0.32, -0.08, 0.05, -0.16, 0.78, 0],
    up: [-0.28, -0.2, 0.28, 0.18, -0.42, -0.12, -0.2, 0.74, 0.03]
  };
  applyPose(0.0, poses.neutral);
  applyPose(0.5, poses.contact);
  applyPose(1.0, poses.down);
  applyPose(1.5, poses.passing);
  applyPose(2.0, poses.up);
  applyPose(2.5, poses.contact);
  applyPose(3.0, poses.down);
  applyPose(3.5, poses.passing);
  applyPose(4.0, poses.up);
  applyPose(4.5, poses.contact);
  applyPose(5.0, poses.down);
  applyPose(5.5, poses.passing);
  applyPose(6.0, poses.up);

  // Solo character proof comp — mid charcoal so cream skin/highlights read
  // (cream-on-cream made hands/edges look "missing" / exploded in review)
  var proof = app.project.items.addComp("CHAR_rig_PROOF", 960, 1080, 1, 6, 24);
  proof.bgColor = [48 / 255, 46 / 255, 42 / 255];
  var proofChar = proof.layers.add(charComp);
  proofChar.name = "CHAR_side_rig";
  proofChar.property("Scale").setValue([140, 140]);
  proofChar.property("Anchor Point").setValue(J["hip-near"] || [CX, CY]);
  proofChar.property("Position").setValue([480, 1000]);
  proof.markerProperty.setValueAtTime(0.0, new MarkerValue("C_NEUTRAL"));
  proof.markerProperty.setValueAtTime(0.5, new MarkerValue("D_CONTACT"));
  proof.markerProperty.setValueAtTime(1.0, new MarkerValue("D_DOWN"));
  proof.markerProperty.setValueAtTime(1.5, new MarkerValue("D_PASSING"));
  proof.markerProperty.setValueAtTime(2.0, new MarkerValue("D_UP"));

  // Shot comp
  var shot = app.project.items.addComp("RELENT_Shot06_CorktreeRd_Animated", 1920, 1080, 1, 6, 24);
  shot.bgColor = [232 / 255, 221 / 255, 197 / 255];

  var envItem = importFootage(new File(envFolder.fsName + "/00-env-clean.png"));
  if (envItem) {
    var envL = shot.layers.add(envItem);
    envL.name = "ENV_clean";
    envL.property("Position").setValue([960, 540]);
  }

  var charL = shot.layers.add(charComp);
  charL.name = "CHAR_side_rig";
  var scalePct = (940 / 662) * 100;
  charL.property("Scale").setValue([scalePct, scalePct]);
  charL.property("Anchor Point").setValue(J["hip-near"] || [CX, CY]);
  charL.property("Position").setValue([820, 1040]);

  shot.markerProperty.setValueAtTime(0.0, new MarkerValue("C_NEUTRAL"));
  shot.markerProperty.setValueAtTime(0.5, new MarkerValue("D_CONTACT"));
  shot.markerProperty.setValueAtTime(1.0, new MarkerValue("D_DOWN"));
  shot.markerProperty.setValueAtTime(1.5, new MarkerValue("D_PASSING"));
  shot.markerProperty.setValueAtTime(2.0, new MarkerValue("D_UP"));

  var projFile = new File(shotRoot.fsName + "/ae/RELENT_Shot06_CorktreeRd.aep");
  app.project.save(projFile);
  app.endUndoGroup();

  var logFile = new File(shotRoot.fsName + "/ae/build_animated.log");
  logFile.open("w");
  logFile.write("Rig v4 OK — parent keep-world, no Position overwrite\n" + projFile.fsName + "\n");
  logFile.close();
})();
