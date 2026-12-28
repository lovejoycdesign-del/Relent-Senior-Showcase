// I23–I24 — Null-driven soft-segment articulation (script-stable)
// Continuous I22 clean artwork, feathered alpha splits, independent joint Rotation keys.
// CC Bend It property API returned Object-is-invalid on AE 26.5 — documented in method report.
(function () {
  var folder = File($.fileName).parent;
  var shot = folder.parent.parent;
  var segDir = new Folder(shot.fsName + "/layers/character_I22_I24/clean/segments");
  var logFile = new File(folder.fsName + "/prod_log.txt");
  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
  }
  function removeComp(name) {
    for (var i = app.project.numItems; i >= 1; i--) {
      var it = app.project.item(i);
      if (it instanceof CompItem && it.name === name) it.remove();
    }
  }
  function imp(name) {
    var f = new File(segDir.fsName + "/" + name);
    if (!f.exists) {
      flush("MISSING " + f.fsName);
      return null;
    }
    var io = new ImportOptions(f);
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }
  function addLayer(comp, item, name) {
    var L = comp.layers.add(item);
    L.name = name;
    return L;
  }
  try {
    flush("P05 START null joint rigs");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (/CorktreeRd|STACK_ONLY|RIG_v/i.test(cur)) {
      flush("P05 ABORT " + cur);
      return;
    }

    var armUpper = imp("arm_upper.png");
    var armFore = imp("arm_forearm.png");
    var armHand = imp("arm_hand.png");
    var legThigh = imp("leg_thigh.png");
    var legShin = imp("leg_shin.png");
    var legFoot = imp("leg_foot.png");
    if (!armUpper || !armFore || !armHand || !legThigh || !legShin || !legFoot) {
      flush("P05 FAIL missing segments");
      return;
    }
    flush("P05 segments imported");

    removeComp("I23_ARM_ARTICULATION");
    removeComp("I24_LEG_ARTICULATION");
    removeComp("I22_ARM_TRANSPARENCY_GRID");

    var fps = 24;
    var dur = 5;
    var aw = armUpper.width;
    var ah = armUpper.height;
    var pad = 400;
    var acw = aw + pad * 2;
    var ach = ah + pad * 2;

    // Transparency inspection
    var grid = app.project.items.addComp("I22_ARM_TRANSPARENCY_GRID", acw, ach, 1, 1, fps);
    grid.bgColor = [0.78, 0.78, 0.78];
    var g1 = addLayer(grid, armUpper, "arm_upper");
    var g2 = addLayer(grid, armFore, "arm_forearm");
    var g3 = addLayer(grid, armHand, "arm_hand");
    g1.property("Position").setValue([acw / 2, ach / 2]);
    g2.property("Position").setValue([acw / 2, ach / 2]);
    g3.property("Position").setValue([acw / 2, ach / 2]);
    flush("P05 grid OK");

    // ===== ARM =====
    var armComp = app.project.items.addComp("I23_ARM_ARTICULATION", acw, ach, 1, dur, fps);
    armComp.bgColor = [48 / 255, 46 / 255, 42 / 255];

    var shoulderNull = armComp.layers.addNull();
    shoulderNull.name = "NULL_SHOULDER";
    var elbowNull = armComp.layers.addNull();
    elbowNull.name = "NULL_ELBOW";
    var wristNull = armComp.layers.addNull();
    wristNull.name = "NULL_WRIST";

    var ox = acw / 2;
    var oy = ach * 0.16;
    // Joint positions in comp space (artwork centered at ox,oy with anchor top)
    var shLocal = [aw / 2, ah * 0.08];
    var elLocal = [aw / 2, ah * 0.40];
    var wrLocal = [aw / 2, ah * 0.70];

    // Place nulls at joint positions (comp space assuming layer at ox,oy with default center anchor — use explicit)
    // Strategy: layers share same Position [ox, oy] and Anchor Point at shoulder; elbow/wrist nulls parented
    shoulderNull.property("Position").setValue([ox, oy]);
    elbowNull.property("Position").setValue([ox, oy + (elLocal[1] - shLocal[1])]);
    wristNull.property("Position").setValue([ox, oy + (wrLocal[1] - shLocal[1])]);
    elbowNull.parent = shoulderNull;
    wristNull.parent = elbowNull;
    flush("P05 arm nulls parented");

    var Lupper = addLayer(armComp, armUpper, "arm_upper");
    var Lfore = addLayer(armComp, armFore, "arm_forearm");
    var Lhand = addLayer(armComp, armHand, "arm_hand");

    // All art layers: anchor at shoulder of full art, position at shoulder null
    function prepArmLayer(L) {
      L.property("Anchor Point").setValue(shLocal);
      L.property("Position").setValue([ox, oy]);
    }
    prepArmLayer(Lupper);
    prepArmLayer(Lfore);
    prepArmLayer(Lhand);
    Lupper.parent = shoulderNull;
    // Forearm rotates with elbow: re-anchor conceptually by parenting to elbow null
    // Move forearm so its pixels still align: keep same world position via parenting trick —
    // Parent to elbowNull but set position to elbowNull's position and anchor to elbow local point
    Lfore.parent = null;
    Lfore.property("Anchor Point").setValue(elLocal);
    Lfore.property("Position").setValue(elbowNull.property("Position").value);
    Lfore.parent = elbowNull;

    Lhand.parent = null;
    Lhand.property("Anchor Point").setValue(wrLocal);
    Lhand.property("Position").setValue(wristNull.property("Position").value);
    Lhand.parent = wristNull;
    flush("P05 arm layers parented to joints");

    var sRot = shoulderNull.property("Rotation");
    var eRot = elbowNull.property("Rotation");
    var wRot = wristNull.property("Rotation");

    // Independent keys
    function keys3(sr, er, wr, t) {
      sRot.setValueAtTime(t, sr);
      eRot.setValueAtTime(t, er);
      wRot.setValueAtTime(t, wr);
    }
    keys3(0, 0, 0, 0.0);       // neutral
    keys3(-28, 0, 0, 0.8);     // shoulder fwd only
    keys3(22, 0, 0, 1.6);      // shoulder back only
    keys3(0, 30, 0, 2.2);      // elbow ~30
    keys3(0, 60, 0, 2.8);      // elbow ~60
    keys3(0, 90, 0, 3.4);      // elbow ~90
    keys3(-6, 35, 40, 4.0);    // wrist + mild elbow
    keys3(0, 0, 0, 4.8);
    flush("P05 arm keys OK");

    try {
      armComp.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
      armComp.markerProperty.setValueAtTime(0.8, new MarkerValue("SHOULDER_FWD"));
      armComp.markerProperty.setValueAtTime(1.6, new MarkerValue("SHOULDER_BACK"));
      armComp.markerProperty.setValueAtTime(2.2, new MarkerValue("ELBOW_30"));
      armComp.markerProperty.setValueAtTime(2.8, new MarkerValue("ELBOW_60"));
      armComp.markerProperty.setValueAtTime(3.4, new MarkerValue("ELBOW_90"));
      armComp.markerProperty.setValueAtTime(4.0, new MarkerValue("WRIST"));
    } catch (eM) {
      flush("arm markers " + eM.toString());
    }

    // ===== LEG =====
    var lw = legThigh.width;
    var lh = legThigh.height;
    var lcw = lw + pad * 2;
    var lch = lh + pad * 2;
    var legComp = app.project.items.addComp("I24_LEG_ARTICULATION", lcw, lch, 1, dur, fps);
    legComp.bgColor = [48 / 255, 46 / 255, 42 / 255];

    var hipNull = legComp.layers.addNull();
    hipNull.name = "NULL_HIP";
    var kneeNull = legComp.layers.addNull();
    kneeNull.name = "NULL_KNEE";
    var ankleNull = legComp.layers.addNull();
    ankleNull.name = "NULL_ANKLE";

    var lx = lcw / 2;
    var ly = lch * 0.12;
    var hipL = [lw / 2, lh * 0.06];
    var kneeL = [lw / 2, lh * 0.42];
    var ankleL = [lw / 2, lh * 0.78];

    hipNull.property("Position").setValue([lx, ly]);
    kneeNull.property("Position").setValue([lx, ly + (kneeL[1] - hipL[1])]);
    ankleNull.property("Position").setValue([lx, ly + (ankleL[1] - hipL[1])]);
    kneeNull.parent = hipNull;
    ankleNull.parent = kneeNull;

    var T = addLayer(legComp, legThigh, "leg_thigh");
    var S = addLayer(legComp, legShin, "leg_shin");
    var F = addLayer(legComp, legFoot, "leg_foot");

    T.property("Anchor Point").setValue(hipL);
    T.property("Position").setValue([lx, ly]);
    T.parent = hipNull;

    S.property("Anchor Point").setValue(kneeL);
    S.property("Position").setValue(kneeNull.property("Position").value);
    S.parent = kneeNull;

    F.property("Anchor Point").setValue(ankleL);
    F.property("Position").setValue(ankleNull.property("Position").value);
    F.parent = ankleNull;
    flush("P05 leg layers parented");

    var ground = legComp.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "GROUND_GUIDE_STATIONARY", lcw - 120, 3, 1);
    ground.property("Position").setValue([lcw / 2, lch - 90]);
    ground.moveToBeginning();

    var hRot = hipNull.property("Rotation");
    var kRot = kneeNull.property("Rotation");
    var aRot = ankleNull.property("Rotation");
    function keysL(hr, kr, ar, t) {
      hRot.setValueAtTime(t, hr);
      kRot.setValueAtTime(t, kr);
      aRot.setValueAtTime(t, ar);
    }
    keysL(0, 0, 0, 0.0);
    keysL(-18, 0, 0, 0.8);   // hip fwd
    keysL(16, 0, 0, 1.6);    // hip back
    keysL(0, 45, 0, 2.2);    // knee 45
    keysL(-4, 90, 8, 2.9);   // knee 90
    keysL(0, 12, -28, 3.5);  // heel lift
    keysL(0, 8, 22, 4.1);    // toe
    keysL(0, 0, 0, 4.8);
    flush("P05 leg keys OK");

    try {
      legComp.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
      legComp.markerProperty.setValueAtTime(0.8, new MarkerValue("HIP_FWD"));
      legComp.markerProperty.setValueAtTime(1.6, new MarkerValue("HIP_BACK"));
      legComp.markerProperty.setValueAtTime(2.2, new MarkerValue("KNEE_45"));
      legComp.markerProperty.setValueAtTime(2.9, new MarkerValue("KNEE_90"));
      legComp.markerProperty.setValueAtTime(3.5, new MarkerValue("HEEL_LIFT"));
      legComp.markerProperty.setValueAtTime(4.1, new MarkerValue("TOE"));
    } catch (eM2) {
      flush("leg markers " + eM2.toString());
    }

    armComp.openInViewer();
    armComp.time = 3.4;
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P05 PASS");
  } catch (e) {
    flush("P05 FAIL " + e.toString());
  }
})();
