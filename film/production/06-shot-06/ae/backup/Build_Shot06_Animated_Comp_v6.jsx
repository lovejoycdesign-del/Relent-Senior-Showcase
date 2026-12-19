// RELENT Shot 06 — Rig v6
// - character_v6 organic masks (sprite-clipped; black foot-platform stripped)
// - Stationary camera on approved Checkpoint A env
// - Keep-world parenting (preserve v4/v5 fix)
// - Ground to sole_y (cream sole bottom), not hip/ankle/bbox
// - Human scale vs architecture (~580px)
// - 8-pose walk (contact/down/passing/up + opposites)
// ES3 only.

(function () {
  app.beginUndoGroup("RELENT Shot 06 Rig v6");

  var scriptFile = File($.fileName);
  var shotRoot = scriptFile.parent.parent;
  var envFolder = new Folder(shotRoot.fsName + "/layers/environment");
  var approvedEnv = new File(shotRoot.fsName + "/approved/shot-06-env-clean-APPROVED.png");
  var charFolder = new Folder(shotRoot.fsName + "/layers/character_v6");
  var jointsFile = new File(charFolder.fsName + "/joints.json");
  var soleFile = new File(charFolder.fsName + "/sole_y.txt");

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

  function readSole() {
    if (!soleFile.exists) return 2820;
    soleFile.open("r");
    var t = soleFile.read();
    soleFile.close();
    var n = parseFloat(t);
    return isNaN(n) ? 2820 : n;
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
  var soleY = readSole();
  var CW = 1040;
  var CH = 3080;
  var CX = CW / 2;
  var CY = CH / 2;

  var charComp = app.project.items.addComp("CHAR_side_rig", CW, CH, 1, 6, 24);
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
  // PocketWalk: limited arm swing; full leg cycle + opposite half
  // pose = [thighN, shinN, footN, thighF, shinF, footF, armU, armL, head, torsoBobDeg]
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
    if (L["torso"]) {
      // subtle vertical bob via position Y offset from rest
      var base = L["torso"].property("Position").value;
      // store rest on first call
      if (typeof applyPose._restY === "undefined") applyPose._restY = base[1];
      var bob = (p.length > 9) ? p[9] : 0;
      L["torso"].property("Position").setValueAtTime(t, [base[0], applyPose._restY + bob]);
    }
  }

  var poses = {
    // radians; bob in pixels (precomp space, small)
    neutral: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    contact: [0.38, -0.05, 0.08, -0.12, -0.62, 0.22, -0.04, 0.06, 0.02, 0],
    down: [0.22, -0.48, -0.14, -0.32, -0.22, 0.30, 0.02, 0.08, -0.02, 8],
    passing: [-0.08, -0.58, 0.20, 0.36, -0.06, 0.06, -0.03, 0.05, 0, 2],
    up: [-0.32, -0.18, 0.30, 0.20, -0.48, -0.10, -0.05, 0.04, 0.03, -6],
    // opposite half (legs swapped)
    contact2: [-0.12, -0.62, 0.22, 0.38, -0.05, 0.08, 0.04, 0.04, -0.02, 0],
    down2: [-0.32, -0.22, 0.30, 0.22, -0.48, -0.14, 0.02, 0.06, 0.02, 8],
    passing2: [0.36, -0.06, 0.06, -0.08, -0.58, 0.20, 0.03, 0.05, 0, 2],
    up2: [0.20, -0.48, -0.10, -0.32, -0.18, 0.30, -0.02, 0.04, -0.03, -6]
  };

  // Markers at 0.25s steps for 8 poses after neutral
  applyPose(0.00, poses.neutral);
  applyPose(0.25, poses.contact);
  applyPose(0.50, poses.down);
  applyPose(0.75, poses.passing);
  applyPose(1.00, poses.up);
  applyPose(1.25, poses.contact2);
  applyPose(1.50, poses.down2);
  applyPose(1.75, poses.passing2);
  applyPose(2.00, poses.up2);
  applyPose(2.25, poses.contact);
  applyPose(2.50, poses.down);
  applyPose(2.75, poses.passing);
  applyPose(3.00, poses.up);
  applyPose(3.25, poses.contact2);
  applyPose(3.50, poses.down2);
  applyPose(3.75, poses.passing2);
  applyPose(4.00, poses.up2);
  applyPose(4.25, poses.contact);
  applyPose(4.50, poses.down);
  applyPose(4.75, poses.passing);
  applyPose(5.00, poses.up);
  applyPose(5.25, poses.contact2);
  applyPose(5.50, poses.down2);
  applyPose(5.75, poses.passing2);
  applyPose(6.00, poses.up2);

  var hip = J["hip-near"] || [CX, CY];
  var headTop = 224; // approx padded
  var contentH = soleY - headTop;
  if (contentH < 1) contentH = CH * 0.75;

  // Proof — tall, full body
  var proof = app.project.items.addComp("CHAR_rig_PROOF", 1080, 1800, 1, 6, 24);
  proof.bgColor = [48 / 255, 46 / 255, 42 / 255];
  var proofChar = proof.layers.add(charComp);
  proofChar.name = "CHAR_side_rig";
  var proofScale = (1100 / contentH) * 100;
  proofChar.property("Scale").setValue([proofScale, proofScale]);
  proofChar.property("Anchor Point").setValue(hip);
  var proofGround = 1650;
  var proofPosY = proofGround - (soleY - hip[1]) * (proofScale / 100);
  proofChar.property("Position").setValue([540, proofPosY]);
  var solid = proof.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "GROUND_REF", 1080, 3, 1);
  solid.property("Position").setValue([540, proofGround]);
  solid.moveToEnd();

  proof.markerProperty.setValueAtTime(0.00, new MarkerValue("C3_NEUTRAL"));
  proof.markerProperty.setValueAtTime(0.25, new MarkerValue("D3_CONTACT"));
  proof.markerProperty.setValueAtTime(0.50, new MarkerValue("D3_DOWN"));
  proof.markerProperty.setValueAtTime(0.75, new MarkerValue("D3_PASSING"));
  proof.markerProperty.setValueAtTime(1.00, new MarkerValue("D3_UP"));
  proof.markerProperty.setValueAtTime(1.25, new MarkerValue("D3_CONTACT2"));
  proof.markerProperty.setValueAtTime(1.50, new MarkerValue("D3_DOWN2"));
  proof.markerProperty.setValueAtTime(1.75, new MarkerValue("D3_PASSING2"));
  proof.markerProperty.setValueAtTime(2.00, new MarkerValue("D3_UP2"));

  // Main shot — stationary approved env, human scale
  var shot = app.project.items.addComp("RELENT_Shot06_CorktreeRd_Animated", 1920, 1080, 1, 6, 24);
  shot.bgColor = [232 / 255, 221 / 255, 197 / 255];

  var envFile = approvedEnv.exists ? approvedEnv : new File(envFolder.fsName + "/00-env-clean.png");
  var envItem = importFootage(envFile);
  if (envItem) {
    var envL = shot.layers.add(envItem);
    envL.name = "ENV_clean";
    envL.property("Position").setValue([960, 540]);
  }

  var charL = shot.layers.add(charComp);
  charL.name = "CHAR_side_rig";
  // ~340px tall — human scale vs Corktree doors/stoops (not second-story height)
  var shotScale = (340 / contentH) * 100;
  charL.property("Scale").setValue([shotScale, shotScale]);
  charL.property("Anchor Point").setValue(hip);
  var groundY = 980;
  var shotPosY = groundY - (soleY - hip[1]) * (shotScale / 100);
  charL.property("Position").setValue([900, shotPosY]);

  // Soft elliptical contact shadow (not a hard rectangle)
  var shadow = shot.layers.addSolid([8 / 255, 8 / 255, 8 / 255], "CONTACT_SHADOW", 160, 28, 1);
  shadow.property("Position").setValue([900, groundY + 4]);
  shadow.property("Opacity").setValue(28);
  var shMask = shadow.Masks.addProperty("Mask");
  shMask.maskMode = MaskMode.ADD;
  var shShape = new Shape();
  shShape.vertices = [[-70, 0], [0, -10], [70, 0], [0, 10]];
  shShape.inTangents = [[0, -8], [30, 0], [0, 8], [-30, 0]];
  shShape.outTangents = [[0, 8], [-30, 0], [0, -8], [30, 0]];
  shShape.closed = true;
  shMask.property("Mask Path").setValue(shShape);
  shMask.property("Mask Feather").setValue([12, 8]);
  shadow.moveAfter(charL);

  shot.markerProperty.setValueAtTime(0.00, new MarkerValue("C3_NEUTRAL"));
  shot.markerProperty.setValueAtTime(0.25, new MarkerValue("D3_CONTACT"));
  shot.markerProperty.setValueAtTime(0.50, new MarkerValue("D3_DOWN"));
  shot.markerProperty.setValueAtTime(0.75, new MarkerValue("D3_PASSING"));
  shot.markerProperty.setValueAtTime(1.00, new MarkerValue("D3_UP"));
  shot.markerProperty.setValueAtTime(1.25, new MarkerValue("D3_CONTACT2"));
  shot.markerProperty.setValueAtTime(1.50, new MarkerValue("D3_DOWN2"));
  shot.markerProperty.setValueAtTime(1.75, new MarkerValue("D3_PASSING2"));
  shot.markerProperty.setValueAtTime(2.00, new MarkerValue("D3_UP2"));

  var projFile = new File(shotRoot.fsName + "/ae/RELENT_Shot06_CorktreeRd.aep");
  app.project.save(projFile);
  app.endUndoGroup();

  var logFile = new File(shotRoot.fsName + "/ae/build_animated.log");
  logFile.open("w");
  logFile.write(
    "Rig v6 OK stationary-A\n" +
    "precomp " + CW + "x" + CH + " soleY=" + soleY + "\n" +
    "proofScale=" + proofScale + " proofPosY=" + proofPosY + "\n" +
    "shotScale=" + shotScale + " shotPosY=" + shotPosY + " groundY=" + groundY + "\n" +
    projFile.fsName + "\n"
  );
  logFile.close();
})();
