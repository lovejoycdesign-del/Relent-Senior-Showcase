// I28–I30 — New separate AEP. Retains the FK null hierarchy.
// Interactive only. Does NOT open CorktreeRd. Does NOT run Build_I22_I24_Puppet.jsx.
(function () {
  var folder = File($.fileName).parent;
  var shot = folder.parent.parent;
  var segDir = new Folder(shot.fsName + "/layers/character_I28_I30/segments");
  var armSeq = new File(folder.fsName + "/corrected/arm/arm_0000.png");
  var legSeq = new File(folder.fsName + "/corrected/leg/leg_0000.png");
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
  function impSeq(file) {
    if (!file.exists) {
      flush("MISSING " + file.fsName);
      return null;
    }
    var io = new ImportOptions(file);
    io.importAs = ImportAsType.FOOTAGE;
    io.sequence = true;
    var item = app.project.importFile(io);
    item.mainSource.conformFrameRate = 24;
    return item;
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
  function easeKeys(prop) {
    for (var i = 1; i <= prop.numKeys; i++) {
      prop.setInterpolationTypeAtKey(i, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
      prop.setTemporalEaseAtKey(i, [new KeyframeEase(0, 66)], [new KeyframeEase(0, 66)]);
    }
  }
  try {
    flush("P01 START I28-I30");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (/CorktreeRd|STACK_ONLY|RIG_v|I22_I24|I25_I27/i.test(cur)) {
      flush("P01 ABORT protected project: " + cur);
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
    var armReview = impSeq(armSeq);
    var legReview = impSeq(legSeq);
    if (!armU || !armF || !armH || !legT || !legS || !legFt || !armReview || !legReview) {
      flush("P01 FAIL import");
      app.endSuppressDialogs(false);
      return;
    }
    flush("P01 imported segments and review sequences");

    var fps = 24;
    var pad = 280;
    var charcoal = [48 / 255, 46 / 255, 42 / 255];

    var grid = app.project.items.addComp("I28_ARM_TRANSPARENCY_GRID", armFull.width + 80, armFull.height + 80, 1, 1, fps);
    grid.bgColor = [0.82, 0.82, 0.82];
    var g = grid.layers.add(armFull);
    g.name = "arm_clean_full";
    g.property("Position").setValue([grid.width / 2, grid.height / 2]);

    var legGrid = app.project.items.addComp("I28_LEG_TRANSPARENCY_GRID", legFull.width + 80, legFull.height + 80, 1, 1, fps);
    legGrid.bgColor = [0.82, 0.82, 0.82];
    var lg = legGrid.layers.add(legFull);
    lg.name = "leg_clean_full";
    lg.property("Position").setValue([legGrid.width / 2, legGrid.height / 2]);

    // ARM FK. Joints are absolute pixels on the 214x550 clean arm.
    var aw = armU.width, ah = armU.height;
    var acw = aw + pad * 2, ach = ah + pad * 2;
    var ox = acw / 2, oy = ach / 2;
    var arm = app.project.items.addComp("I29_ARM_FK", acw, ach, 1, 5, fps);
    arm.bgColor = charcoal;
    var sh = [109, 57];
    var el = [97, 235];
    var wr = [127, 415];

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
    function kA(t, s, e, w) {
      sR.setValueAtTime(t, s);
      eR.setValueAtTime(t, e);
      wR.setValueAtTime(t, w);
    }
    // After Effects positive rotation is clockwise. The corrected review
    // frames use the opposite sign, so these keys are negated to match.
    kA(0.00, 0, 0, 0);
    kA(0.55, 22, 0, 0);
    kA(1.15, -18, 0, 0);
    kA(1.70, 0, 0, 0);
    kA(2.20, 0, -45, 0);
    kA(2.70, 0, -75, 0);
    kA(3.20, 0, -90, 0);
    kA(3.70, 0, -90, -28);
    kA(4.25, 0, -40, 22);
    kA(4.85, 0, 0, 0);
    easeKeys(sR); easeKeys(eR); easeKeys(wR);
    flush("P01 arm FK keys OK");

    // LEG FK. Joints are absolute pixels on the 259x568 clean leg.
    var lw = legT.width, lhgt = legT.height;
    var lcw = lw + pad * 2, lch = lhgt + pad * 2;
    var lx = lcw / 2, ly = lch / 2;
    var leg = app.project.items.addComp("I29_LEG_FK", lcw, lch, 1, 6, fps);
    leg.bgColor = charcoal;
    var hip = [107, 69];
    var knee = [103, 229];
    var ankle = [95, 446];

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

    var soleY = ly + (530 - lhgt / 2) + 2;
    var gnd = leg.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "GROUND_GUIDE_STATIONARY", lcw - 80, 4, 1);
    gnd.property("Position").setValue([lcw / 2, soleY]);
    gnd.moveToBeginning();

    var hR = nHip.property("Rotation");
    var kR = nKnee.property("Rotation");
    var aR = nAnk.property("Rotation");
    function kL(t, h, k, a) {
      hR.setValueAtTime(t, h);
      kR.setValueAtTime(t, k);
      aR.setValueAtTime(t, a);
    }
    // Flat keys counter-rotate the ankle so the sole stays level.
    // Signs are negated so After Effects clockwise rotation matches the review frames.
    kL(0.00, 0, 0, 0);
    kL(0.70, 16, 0, -16);
    kL(1.40, -14, 0, 14);
    kL(2.05, 0, 0, 0);
    kL(2.55, 4, -40, 36);
    kL(3.05, 6, -70, 64);
    kL(3.55, 0, -8, -18);
    kL(4.05, 0, 0, 0);
    kL(4.55, 0, -4, 16);
    kL(5.05, 0, -10, 22);
    kL(5.35, 0, -16, 20);
    kL(5.70, 0, 0, 0);
    easeKeys(hR); easeKeys(kR); easeKeys(aR);
    flush("P01 leg FK keys OK");

    var armMotion = app.project.items.addComp("I30_ARM_MOTION", 1280, 720, 1, 5, fps);
    armMotion.bgColor = charcoal;
    var armLayer = armMotion.layers.add(armReview);
    armLayer.name = "arm_corrected_sequence";
    armLayer.property("Position").setValue([640, 360]);

    var legMotion = app.project.items.addComp("I30_LEG_MOTION", 1280, 720, 1, 6, fps);
    legMotion.bgColor = charcoal;
    var legLayer = legMotion.layers.add(legReview);
    legLayer.name = "leg_corrected_sequence";
    legLayer.property("Position").setValue([640, 360]);

    armMotion.openInViewer();
    var out = new File(folder.fsName + "/RELENT_I28_I30_Articulation.aep");
    app.project.save(out);
    flush("P01 saved " + out.fsName);
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("P01 FAIL " + e.toString());
    try {
      app.endSuppressDialogs(false);
    } catch (e2) {}
  }
})();
