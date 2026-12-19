// Rebuild I23/I24 with aligned soft segments + correct FK null parenting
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
  function findFootage(nameExact) {
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof FootageItem && it.name === nameExact) return it;
    }
    // import if missing
    var f = new File(segDir.fsName + "/" + nameExact);
    if (!f.exists) return null;
    var io = new ImportOptions(f);
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }
  function setAnchorKeepWorld(layer, newAnchor) {
    var oldA = layer.property("Anchor Point").value;
    var pos = layer.property("Position").value;
    var sc = layer.property("Scale").value;
    layer.property("Anchor Point").setValue(newAnchor);
    layer.property("Position").setValue([
      pos[0] + (newAnchor[0] - oldA[0]) * (sc[0] / 100),
      pos[1] + (newAnchor[1] - oldA[1]) * (sc[1] / 100)
    ]);
  }
  function worldPos(layer) {
    // After effects layer.toWorld needs anchor; use transform
    return layer.property("Position").value; // valid while unparented / simple
  }
  try {
    flush("P07 START aligned rigs");
    var armU = findFootage("arm_upper.png");
    var armF = findFootage("arm_forearm.png");
    var armH = findFootage("arm_hand.png");
    var legT = findFootage("leg_thigh.png");
    var legS = findFootage("leg_shin.png");
    var legF = findFootage("leg_foot.png");
    if (!armU || !armF || !armH || !legT || !legS || !legF) {
      flush("P07 FAIL footage");
      return;
    }

    removeComp("I23_ARM_ARTICULATION");
    removeComp("I24_LEG_ARTICULATION");
    removeComp("I22_ARM_TRANSPARENCY_GRID");

    var fps = 24, dur = 5, pad = 500;
    var aw = armU.width, ah = armU.height;
    var acw = aw + pad * 2, ach = ah + pad * 2;
    var ox = acw / 2, oy = ach / 2;

    // Grid
    var grid = app.project.items.addComp("I22_ARM_TRANSPARENCY_GRID", acw, ach, 1, 1, fps);
    grid.bgColor = [0.8, 0.8, 0.8];
    var ga = grid.layers.add(armU);
    var gb = grid.layers.add(armF);
    var gc = grid.layers.add(armH);
    ga.property("Position").setValue([ox, oy]);
    gb.property("Position").setValue([ox, oy]);
    gc.property("Position").setValue([ox, oy]);

    // ARM COMP
    var arm = app.project.items.addComp("I23_ARM_ARTICULATION", acw, ach, 1, dur, fps);
    arm.bgColor = [48 / 255, 46 / 255, 42 / 255];

    var sh = [aw / 2, ah * 0.10];
    var el = [aw / 2, ah * 0.40];
    var wr = [aw / 2, ah * 0.70];

    var Lu = arm.layers.add(armU); Lu.name = "arm_upper";
    var Lf = arm.layers.add(armF); Lf.name = "arm_forearm";
    var Lh = arm.layers.add(armH); Lh.name = "arm_hand";
    // Align identical
    Lu.property("Position").setValue([ox, oy]);
    Lf.property("Position").setValue([ox, oy]);
    Lh.property("Position").setValue([ox, oy]);
    flush("P07 arm layers aligned");

    setAnchorKeepWorld(Lu, sh);
    setAnchorKeepWorld(Lf, el);
    setAnchorKeepWorld(Lh, wr);

    var nSh = arm.layers.addNull(); nSh.name = "NULL_SHOULDER";
    var nEl = arm.layers.addNull(); nEl.name = "NULL_ELBOW";
    var nWr = arm.layers.addNull(); nWr.name = "NULL_WRIST";
    // Place nulls at layer world joint positions (unparented layer positions equal joint world after anchor set)
    nSh.property("Position").setValue(Lu.property("Position").value);
    nEl.property("Position").setValue(Lf.property("Position").value);
    nWr.property("Position").setValue(Lh.property("Position").value);

    Lu.parent = nSh;
    Lf.parent = nEl;
    Lh.parent = nWr;
    nEl.parent = nSh;
    nWr.parent = nEl;
    flush("P07 arm FK parented");

    var sR = nSh.property("Rotation");
    var eR = nEl.property("Rotation");
    var wR = nWr.property("Rotation");
    function kA(t, s, e, w) {
      sR.setValueAtTime(t, s);
      eR.setValueAtTime(t, e);
      wR.setValueAtTime(t, w);
    }
    kA(0.0, 0, 0, 0);
    kA(0.8, -28, 0, 0);
    kA(1.6, 22, 0, 0);
    kA(2.2, 0, 30, 0);
    kA(2.8, 0, 60, 0);
    kA(3.4, 0, 90, 0);
    kA(4.0, -6, 35, 40);
    kA(4.8, 0, 0, 0);
    try {
      arm.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
      arm.markerProperty.setValueAtTime(0.8, new MarkerValue("SHOULDER_FWD"));
      arm.markerProperty.setValueAtTime(1.6, new MarkerValue("SHOULDER_BACK"));
      arm.markerProperty.setValueAtTime(2.2, new MarkerValue("ELBOW_30"));
      arm.markerProperty.setValueAtTime(2.8, new MarkerValue("ELBOW_60"));
      arm.markerProperty.setValueAtTime(3.4, new MarkerValue("ELBOW_90"));
      arm.markerProperty.setValueAtTime(4.0, new MarkerValue("WRIST"));
    } catch (eM) {}
    flush("P07 arm keys OK");

    // LEG
    var lw = legT.width, lhgt = legT.height;
    var lcw = lw + pad * 2, lch = lhgt + pad * 2;
    var lx = lcw / 2, ly = lch / 2;
    var leg = app.project.items.addComp("I24_LEG_ARTICULATION", lcw, lch, 1, dur, fps);
    leg.bgColor = [48 / 255, 46 / 255, 42 / 255];

    var hip = [lw / 2, lhgt * 0.08];
    var knee = [lw / 2, lhgt * 0.42];
    var ankle = [lw / 2, lhgt * 0.78];

    var Lt = leg.layers.add(legT); Lt.name = "leg_thigh";
    var Ls = leg.layers.add(legS); Ls.name = "leg_shin";
    var Lf2 = leg.layers.add(legF); Lf2.name = "leg_foot";
    Lt.property("Position").setValue([lx, ly]);
    Ls.property("Position").setValue([lx, ly]);
    Lf2.property("Position").setValue([lx, ly]);
    setAnchorKeepWorld(Lt, hip);
    setAnchorKeepWorld(Ls, knee);
    setAnchorKeepWorld(Lf2, ankle);

    var nHip = leg.layers.addNull(); nHip.name = "NULL_HIP";
    var nKnee = leg.layers.addNull(); nKnee.name = "NULL_KNEE";
    var nAnk = leg.layers.addNull(); nAnk.name = "NULL_ANKLE";
    nHip.property("Position").setValue(Lt.property("Position").value);
    nKnee.property("Position").setValue(Ls.property("Position").value);
    nAnk.property("Position").setValue(Lf2.property("Position").value);
    Lt.parent = nHip;
    Ls.parent = nKnee;
    Lf2.parent = nAnk;
    nKnee.parent = nHip;
    nAnk.parent = nKnee;

    var gnd = leg.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "GROUND_GUIDE_STATIONARY", lcw - 140, 3, 1);
    gnd.property("Position").setValue([lcw / 2, lch - 100]);
    gnd.moveToBeginning();

    var hR = nHip.property("Rotation");
    var kR = nKnee.property("Rotation");
    var aR = nAnk.property("Rotation");
    function kL(t, h, k, a) {
      hR.setValueAtTime(t, h);
      kR.setValueAtTime(t, k);
      aR.setValueAtTime(t, a);
    }
    kL(0.0, 0, 0, 0);
    kL(0.8, -18, 0, 0);
    kL(1.6, 16, 0, 0);
    kL(2.2, 0, 45, 0);
    kL(2.9, -4, 90, 8);
    kL(3.5, 0, 12, -28);
    kL(4.1, 0, 8, 22);
    kL(4.8, 0, 0, 0);
    try {
      leg.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
      leg.markerProperty.setValueAtTime(0.8, new MarkerValue("HIP_FWD"));
      leg.markerProperty.setValueAtTime(1.6, new MarkerValue("HIP_BACK"));
      leg.markerProperty.setValueAtTime(2.2, new MarkerValue("KNEE_45"));
      leg.markerProperty.setValueAtTime(2.9, new MarkerValue("KNEE_90"));
      leg.markerProperty.setValueAtTime(3.5, new MarkerValue("HEEL_LIFT"));
      leg.markerProperty.setValueAtTime(4.1, new MarkerValue("TOE"));
    } catch (eM2) {}
    flush("P07 leg keys OK");

    arm.openInViewer();
    arm.time = 3.4;
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P07 PASS");
  } catch (e) {
    flush("P07 FAIL " + e.toString());
  }
})();
