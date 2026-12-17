// I25–I27 — New separate AEP with restored opaque-overlap FK segments (keep null hierarchy)
// Interactive only. Does NOT open CorktreeRd. Does NOT run Build_I22_I24_Puppet.jsx
(function () {
  var folder = File($.fileName).parent;
  var shot = folder.parent.parent;
  var segDir = new Folder(shot.fsName + "/layers/character_I25_I27/segments");
  var logFile = new File(folder.fsName + "/prod_log.txt");
  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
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
  try {
    flush("P01 START I25–I27");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (/CorktreeRd|STACK_ONLY|RIG_v/i.test(cur)) {
      flush("P01 ABORT production: " + cur);
      return;
    }
    app.beginSuppressDialogs();
    try {
      app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
    } catch (e0) {}
    app.newProject();

    var armU = imp("arm_upper.png");
    var armF = imp("arm_forearm.png");
    var armH = imp("arm_hand.png");
    var armFull = imp("arm_full.png");
    var legT = imp("leg_thigh.png");
    var legS = imp("leg_shin.png");
    var legFt = imp("leg_foot.png");
    var legFull = imp("leg_full.png");
    if (!armU || !armF || !armH || !legT || !legS || !legFt) {
      flush("P01 FAIL segments");
      app.endSuppressDialogs(false);
      return;
    }
    flush("P01 imported segments");

    var fps = 24;
    var dur = 4; // continuous motion tests
    var pad = 520;
    var aw = armU.width, ah = armU.height;
    var acw = aw + pad * 2, ach = ah + pad * 2;
    var ox = acw / 2, oy = ach / 2;

    // Transparency grid proof — full restored arm
    var grid = app.project.items.addComp("I25_ARM_TRANSPARENCY_GRID", acw, ach, 1, 1, fps);
    grid.bgColor = [0.82, 0.82, 0.82];
    if (armFull) {
      var g = grid.layers.add(armFull);
      g.name = "arm_restored_full";
      g.property("Position").setValue([ox, oy]);
    }

    // ===== ARM =====
    var arm = app.project.items.addComp("I27_ARM_MOTION", acw, ach, 1, dur, fps);
    arm.bgColor = [48 / 255, 46 / 255, 42 / 255];
    var sh = [aw / 2, ah * 0.10];
    var el = [aw / 2, ah * 0.40];
    var wr = [aw / 2, ah * 0.70];

    var Lu = arm.layers.add(armU); Lu.name = "arm_upper";
    var Lf = arm.layers.add(armF); Lf.name = "arm_forearm";
    var Lh = arm.layers.add(armH); Lh.name = "arm_hand";
    Lu.property("Position").setValue([ox, oy]);
    Lf.property("Position").setValue([ox, oy]);
    Lh.property("Position").setValue([ox, oy]);
    setAnchorKeepWorld(Lu, sh);
    setAnchorKeepWorld(Lf, el);
    setAnchorKeepWorld(Lh, wr);

    var nSh = arm.layers.addNull(); nSh.name = "NULL_SHOULDER";
    var nEl = arm.layers.addNull(); nEl.name = "NULL_ELBOW";
    var nWr = arm.layers.addNull(); nWr.name = "NULL_WRIST";
    nSh.property("Position").setValue(Lu.property("Position").value);
    nEl.property("Position").setValue(Lf.property("Position").value);
    nWr.property("Position").setValue(Lh.property("Position").value);
    Lu.parent = nSh;
    Lf.parent = nEl;
    Lh.parent = nWr;
    nEl.parent = nSh;
    nWr.parent = nEl;

    var sR = nSh.property("Rotation");
    var eR = nEl.property("Rotation");
    var wR = nWr.property("Rotation");
    // Continuous motion: ease through poses (not just extremes)
    function kA(t, s, e, w) {
      sR.setValueAtTime(t, s);
      eR.setValueAtTime(t, e);
      wR.setValueAtTime(t, w);
    }
    kA(0.0, 0, 0, 0);
    kA(0.5, -14, 0, 0);      // mid → shoulder fwd
    kA(0.9, -28, 0, 0);
    kA(1.3, -8, 0, 0);
    kA(1.7, 22, 0, 0);       // shoulder back
    kA(2.1, 0, 15, 0);        // mid elbow
    kA(2.45, 0, 45, 0);
    kA(2.8, 0, 75, 0);
    kA(3.15, 0, 90, 10);      // elbow 90 + slight wrist
    kA(3.5, -6, 40, 35);      // wrist
    kA(3.9, 0, 0, 0);
    try {
      arm.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
      arm.markerProperty.setValueAtTime(0.9, new MarkerValue("SHOULDER_FWD"));
      arm.markerProperty.setValueAtTime(1.7, new MarkerValue("SHOULDER_BACK"));
      arm.markerProperty.setValueAtTime(2.45, new MarkerValue("ELBOW_MID"));
      arm.markerProperty.setValueAtTime(3.15, new MarkerValue("ELBOW_90"));
      arm.markerProperty.setValueAtTime(3.5, new MarkerValue("WRIST"));
    } catch (eM) {}
    flush("P01 arm motion keys OK");

    // ===== LEG =====
    var lw = legT.width, lhgt = legT.height;
    var lcw = lw + pad * 2, lch = lhgt + pad * 2;
    var lx = lcw / 2, ly = lch / 2;
    var leg = app.project.items.addComp("I27_LEG_MOTION", lcw, lch, 1, dur, fps);
    leg.bgColor = [48 / 255, 46 / 255, 42 / 255];
    var hip = [lw / 2, lhgt * 0.08];
    var knee = [lw / 2, lhgt * 0.42];
    var ankle = [lw / 2, lhgt * 0.78];

    var Lt = leg.layers.add(legT); Lt.name = "leg_thigh";
    var Ls = leg.layers.add(legS); Ls.name = "leg_shin";
    var Lf2 = leg.layers.add(legFt); Lf2.name = "leg_foot";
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

    var gnd = leg.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "GROUND_GUIDE_STATIONARY", lcw - 160, 4, 1);
    // Place ground near foot sole in neutral — approx lower third
    gnd.property("Position").setValue([lcw / 2, ly + (lhgt * 0.42)]);
    gnd.moveToBeginning();

    var hR = nHip.property("Rotation");
    var kR = nKnee.property("Rotation");
    var aR = nAnk.property("Rotation");
    function kL(t, h, k, a) {
      hR.setValueAtTime(t, h);
      kR.setValueAtTime(t, k);
      aR.setValueAtTime(t, a);
    }
    // Continuous: hip swing → knee bend → heel → flat → toe-off
    kL(0.0, 0, 0, 0);         // flat neutral
    kL(0.5, -10, 0, 0);
    kL(0.9, -18, 0, 0);       // hip fwd
    kL(1.3, 0, 0, 0);
    kL(1.7, 14, 0, 0);        // hip back
    kL(2.1, 0, 25, 0);        // knee mid
    kL(2.5, -2, 55, 5);
    kL(2.85, -4, 90, 8);      // knee 90
    kL(3.2, 0, 15, -30);      // heel lift
    kL(3.45, 0, 8, 0);        // flat contact
    kL(3.7, 0, 10, 25);       // toe-off
    kL(3.95, 0, 0, 0);
    try {
      leg.markerProperty.setValueAtTime(0.0, new MarkerValue("FLAT"));
      leg.markerProperty.setValueAtTime(0.9, new MarkerValue("HIP_FWD"));
      leg.markerProperty.setValueAtTime(1.7, new MarkerValue("HIP_BACK"));
      leg.markerProperty.setValueAtTime(2.5, new MarkerValue("KNEE_MID"));
      leg.markerProperty.setValueAtTime(2.85, new MarkerValue("KNEE_90"));
      leg.markerProperty.setValueAtTime(3.2, new MarkerValue("HEEL"));
      leg.markerProperty.setValueAtTime(3.45, new MarkerValue("FLAT2"));
      leg.markerProperty.setValueAtTime(3.7, new MarkerValue("TOE_OFF"));
    } catch (eM2) {}
    flush("P01 leg motion keys OK");

    arm.openInViewer();
    arm.time = 2.8;
    var out = new File(folder.fsName + "/RELENT_I25_I27_Articulation.aep");
    app.project.save(out);
    flush("P01 saved " + out.fsName);
    flush("P01 PASS");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("P01 FAIL " + e.toString());
    try {
      app.endSuppressDialogs(false);
    } catch (e2) {}
  }
})();
