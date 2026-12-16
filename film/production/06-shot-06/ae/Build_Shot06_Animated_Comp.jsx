// RELENT Shot 06 — Rig v5
// - Hi-res padded cutouts (layers/character_v5, 780x2310)
// - Keep-world parenting (preserve v4 fix; do NOT rewrite Position after parent)
// - Foot-grounded placement (v4 bug: hip placed at groundY clipped legs)
// ES3 only.

(function () {
  app.beginUndoGroup("RELENT Shot 06 Rig v5");

  var scriptFile = File($.fileName);
  var shotRoot = scriptFile.parent.parent;
  var envFolder = new Folder(shotRoot.fsName + "/layers/environment");
  var charFolder = new Folder(shotRoot.fsName + "/layers/character_v5");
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
  // v5 canvas
  var CW = 780;
  var CH = 2310;
  var CX = CW / 2;
  var CY = CH / 2;

  var charComp = app.project.items.addComp("CHAR_side_rig", CW, CH, 1, 6, 24);
  // Viewer color only — nested alpha must stay transparent (no fill solid)
  charComp.bgColor = [48 / 255, 46 / 255, 42 / 255];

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

  // Hands-in-pocket walk (arms mostly locked)
  var poses = {
    neutral: [0, 0, 0, 0, 0, 0, 0, 0, 0],
    contact: [0.32, -0.08, 0.05, -0.05, -0.55, 0.18, -0.02, 0.05, 0],
    down: [0.18, -0.42, -0.12, -0.28, -0.2, 0.28, 0, 0.08, -0.02],
    passing: [-0.05, -0.55, 0.18, 0.32, -0.08, 0.05, -0.02, 0.05, 0],
    up: [-0.28, -0.2, 0.28, 0.18, -0.42, -0.12, -0.04, 0.02, 0.02]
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

  var hip = J["hip-near"] || [CX, CY];
  var ankle = J["ankle-near"] || [CX, CH - 40];
  // Sole sits below ankle joint — ground to FOOT BOTTOM not ankle
  // Original foot art bottom ~688 @1x → padded v5 y = 688*3+120 = 2184
  var footBottom = 2184;
  var headTop = 168; // padded head top approx
  var contentH = footBottom - headTop;
  if (contentH < 1) contentH = CH * 0.8;

  // Proof comp — tall enough for full body + margin
  var proof = app.project.items.addComp("CHAR_rig_PROOF", 1080, 1800, 1, 6, 24);
  proof.bgColor = [48 / 255, 46 / 255, 42 / 255];
  var proofChar = proof.layers.add(charComp);
  proofChar.name = "CHAR_side_rig";
  var proofScale = (1100 / contentH) * 100; // ~1100px tall body
  proofChar.property("Scale").setValue([proofScale, proofScale]);
  proofChar.property("Anchor Point").setValue(hip);
  // Feet (soles) on visible ground line with margin below
  var proofGround = 1650;
  var proofPosY = proofGround - (footBottom - hip[1]) * (proofScale / 100);
  proofChar.property("Position").setValue([540, proofPosY]);
  // Ground reference line
  var solid = proof.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "GROUND_REF", 1080, 4, 1);
  solid.property("Position").setValue([540, proofGround]);
  solid.moveToEnd();

  proof.markerProperty.setValueAtTime(0.0, new MarkerValue("C2_NEUTRAL"));
  proof.markerProperty.setValueAtTime(0.5, new MarkerValue("D2_CONTACT"));
  proof.markerProperty.setValueAtTime(1.0, new MarkerValue("D2_DOWN"));
  proof.markerProperty.setValueAtTime(1.5, new MarkerValue("D2_PASSING"));
  proof.markerProperty.setValueAtTime(2.0, new MarkerValue("D2_UP"));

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
  // Do not collapse transformations — breaks nested anchor/position for this rig
  // Match approved still prominence (~900px tall head-to-sole)
  var shotScale = (900 / contentH) * 100;
  charL.property("Scale").setValue([shotScale, shotScale]);
  charL.property("Anchor Point").setValue(hip);
  // Leave street visible under soles (not flush to frame bottom)
  var groundY = 1000;
  var shotPosY = groundY - (footBottom - hip[1]) * (shotScale / 100);
  charL.property("Position").setValue([900, shotPosY]);

  shot.markerProperty.setValueAtTime(0.0, new MarkerValue("C2_NEUTRAL"));
  shot.markerProperty.setValueAtTime(0.5, new MarkerValue("D2_CONTACT"));
  shot.markerProperty.setValueAtTime(1.0, new MarkerValue("D2_DOWN"));
  shot.markerProperty.setValueAtTime(1.5, new MarkerValue("D2_PASSING"));
  shot.markerProperty.setValueAtTime(2.0, new MarkerValue("D2_UP"));

  var projFile = new File(shotRoot.fsName + "/ae/RELENT_Shot06_CorktreeRd.aep");
  app.project.save(projFile);
  app.endUndoGroup();

  var logFile = new File(shotRoot.fsName + "/ae/build_animated.log");
  logFile.open("w");
  logFile.write(
    "Rig v5 OK\n" +
    "precomp " + CW + "x" + CH + "\n" +
    "proofScale=" + proofScale + " proofPosY=" + proofPosY + "\n" +
    "shotScale=" + shotScale + " shotPosY=" + shotPosY + " groundY=" + groundY + "\n" +
    projFile.fsName + "\n"
  );
  logFile.close();
})();
