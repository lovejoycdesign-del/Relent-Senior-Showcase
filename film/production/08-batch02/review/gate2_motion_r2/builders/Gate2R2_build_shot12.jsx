// Shot 12 Gate 2 R2 walk rebuild. New project only. Does not open locked AEPs for writing.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var art = batchRoot.fsName + "/review/gate2_motion_r2/assets/shot12_articulated";
  var bgPath = batchRoot.fsName + "/assets/layered_approved/shot12-bg.png";
  var logFile = new File(aeFolder.fsName + "/gate2r2_shot12_build_log.txt");
  var outProj = new File(aeFolder.fsName + "/RELENT_Batch02_Gate2_R2_preview.aep");

  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
  }
  function importFootage(path) {
    var file = new File(path);
    if (!file.exists) throw new Error("missing " + path);
    var io = new ImportOptions(file);
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }
  function addArt(comp, path, name) {
    var layer = comp.layers.add(importFootage(path));
    layer.name = name;
    var src = layer.source;
    layer.property("Anchor Point").setValue([src.width / 2, src.height / 2]);
    layer.property("Position").setValue([960, 540]);
    return layer;
  }
  function pin(layer, ax, ay) {
    layer.property("Anchor Point").setValue([ax, ay]);
    layer.property("Position").setValue([ax, ay]);
    return layer;
  }
  function linearKeys(prop) {
    for (var k = 1; k <= prop.numKeys; k++) {
      prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    }
  }
  function easeProp(prop) {
    var dims = 1;
    try { dims = prop.value.length; } catch (eDim) { dims = 1; }
    for (var k = 1; k <= prop.numKeys; k++) {
      prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
      var incoming = [];
      var outgoing = [];
      for (var d = 0; d < dims; d++) {
        incoming.push(new KeyframeEase(0, 45));
        outgoing.push(new KeyframeEase(0, 45));
      }
      try { prop.setTemporalEaseAtKey(k, incoming, outgoing); } catch (eEase) {}
    }
  }
  function keys(prop, pairs, linear) {
    while (prop.numKeys > 0) prop.removeKey(1);
    for (var i = 0; i < pairs.length; i++) prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    if (linear) linearKeys(prop);
    else easeProp(prop);
  }
  function holdOpacity(layer, pairs) {
    var prop = layer.property("Opacity");
    while (prop.numKeys > 0) prop.removeKey(1);
    for (var i = 0; i < pairs.length; i++) prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    for (var k = 1; k <= prop.numKeys; k++) {
      prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
    }
  }

  try {
    if (logFile.exists) logFile.remove();
    flush("SHOT12 BUILD START " + app.version);
    app.beginSuppressDialogs();
    if (app.project) app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
    app.newProject();

    var shot = app.project.items.addComp("SHOT12_GATE2_R2", 1920, 1080, 1, 4.5, 24);
    shot.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot, bgPath, "BG");

    var ctrl = shot.layers.addNull();
    ctrl.name = "CTRL_ROOT";
    ctrl.property("Position").setValue([960, 540]);

    var shadow = addArt(shot, art + "/shot12-shadow.png", "SHADOW");
    shadow.parent = ctrl;

    function addBank(prefix, tag, joints) {
      var under = addArt(shot, art + "/shot12-" + prefix + "-underlap.png", tag + "_UNDER");
      var rThigh = pin(addArt(shot, art + "/shot12-" + prefix + "-right-thigh.png", tag + "_R_THIGH"), joints.rHip[0], joints.rHip[1]);
      var rShin = pin(addArt(shot, art + "/shot12-" + prefix + "-right-shin.png", tag + "_R_SHIN"), joints.rKnee[0], joints.rKnee[1]);
      var rFoot = pin(addArt(shot, art + "/shot12-" + prefix + "-right-foot.png", tag + "_R_FOOT"), joints.rAnkle[0], joints.rAnkle[1]);
      var lThigh = pin(addArt(shot, art + "/shot12-" + prefix + "-left-thigh.png", tag + "_L_THIGH"), joints.lHip[0], joints.lHip[1]);
      var lShin = pin(addArt(shot, art + "/shot12-" + prefix + "-left-shin.png", tag + "_L_SHIN"), joints.lKnee[0], joints.lKnee[1]);
      var lFoot = pin(addArt(shot, art + "/shot12-" + prefix + "-left-foot.png", tag + "_L_FOOT"), joints.lAnkle[0], joints.lAnkle[1]);
      under.parent = ctrl;
      rThigh.parent = ctrl;
      lThigh.parent = ctrl;
      rShin.parent = rThigh;
      rFoot.parent = rShin;
      lShin.parent = lThigh;
      lFoot.parent = lShin;
      return {
        under: under,
        rThigh: rThigh, rShin: rShin, rFoot: rFoot,
        lThigh: lThigh, lShin: lShin, lFoot: lFoot
      };
    }

    var jointsA = {
      rHip: [652, 608], rKnee: [662, 822], rAnkle: [688, 908],
      lHip: [548, 612], lKnee: [538, 818], lAnkle: [492, 908]
    };
    var jointsB = {
      rHip: [652, 612], rKnee: [662, 818], rAnkle: [708, 908],
      lHip: [548, 608], lKnee: [538, 822], lAnkle: [512, 908]
    };
    var bankA = addBank("a", "A", jointsA);
    var bankB = addBank("b", "B", jointsB);

    var torso = addArt(shot, art + "/shot12-torso-body.png", "TORSO");
    var pack = addArt(shot, art + "/shot12-backpack.png", "BACKPACK");
    torso.parent = ctrl;
    pack.parent = torso;

    var duration = 4.5;
    var fps = 24;
    var stepDur = 0.5;
    var stride = 42;
    var f, t;

    var rootPos = [];
    var torsoRot = [];
    var packPos = [];
    for (f = 0; f <= duration * fps; f++) {
      t = f / fps;
      var step = t / stepDur;
      var whole = Math.floor(step + 1e-6);
      var frac = step - whole;
      var x = whole * stride + stride * frac;
      var local = (t % stepDur) / stepDur;
      var y = 0;
      if (local < 0.22) y = 7 * (local / 0.22);
      else if (local < 0.55) y = 7 - 12 * ((local - 0.22) / 0.33);
      else y = -5 + 5 * ((local - 0.55) / 0.45);
      rootPos.push([t, [960 + x, 540 + y]]);
      var side = (whole % 2) === 0 ? 1 : -1;
      torsoRot.push([t, 0.8 * side * Math.sin(local * Math.PI)]);
      packPos.push([t, [960, 540 + (local > 0.35 && local < 0.7 ? 3 : 0)]]);
    }
    keys(ctrl.property("Position"), rootPos, true);
    keys(torso.property("Rotation"), torsoRot, false);
    keys(pack.property("Position"), packPos, false);

    var shadowPos = [];
    for (f = 0; f <= duration * fps; f++) {
      t = f / fps;
      var sStep = Math.floor(t / stepDur + 1e-6);
      var sLocal = (t - sStep * stepDur) / stepDur;
      var sY = 0;
      if (sLocal < 0.22) sY = 7 * (sLocal / 0.22);
      else if (sLocal < 0.55) sY = 7 - 12 * ((sLocal - 0.22) / 0.33);
      else sY = -5 + 5 * ((sLocal - 0.55) / 0.45);
      shadowPos.push([t, [960 - stride * sLocal, 540 - sY]]);
    }
    keys(shadow.property("Position"), shadowPos, true);

    function plantLock(bank, joints, isB) {
      var rRest = bank.rThigh.property("Position").value;
      var lRest = bank.lThigh.property("Position").value;
      var rPos = [], lPos = [];
      var rHip = [], lHip = [], rKnee = [], lKnee = [], rAnk = [], lAnk = [];
      for (f = 0; f <= duration * fps; f++) {
        t = f / fps;
        var stepIndex = Math.floor(t / stepDur + 1e-6);
        var local = (t - stepIndex * stepDur) / stepDur;
        var even = (stepIndex % 2) === 0;
        // Bank A plants the screen-right foot on even steps.
        // Bank B is the opposite stride, so it plants the screen-left foot on odd steps.
        var plantRight = even;
        var travelInStep = stride * local;
        var swing = Math.sin(local * Math.PI);
        var down = local < 0.25 ? local / 0.25 : (local < 0.5 ? (0.5 - local) / 0.25 : 0);

        if (plantRight) {
          // Right foot stays with the plant mark: cancel body travel on the planted thigh.
          rPos.push([t, [rRest[0] - travelInStep, rRest[1] + 2 * down]]);
          lPos.push([t, [lRest[0] + 10 * local, lRest[1] - 12 * swing]]);
          rHip.push([t, 2 * down]);
          lHip.push([t, -14 * swing]);
          rKnee.push([t, 5 * down]);
          lKnee.push([t, 24 * swing + 3 * down]);
          rAnk.push([t, -2 * down]);
          lAnk.push([t, 12 * swing]);
        } else {
          lPos.push([t, [lRest[0] - travelInStep, lRest[1] + 2 * down]]);
          rPos.push([t, [rRest[0] + 10 * local, rRest[1] - 12 * swing]]);
          lHip.push([t, -2 * down]);
          rHip.push([t, 14 * swing]);
          lKnee.push([t, 5 * down]);
          rKnee.push([t, 24 * swing + 3 * down]);
          lAnk.push([t, 2 * down]);
          rAnk.push([t, -12 * swing]);
        }
      }
      if (isB) {
        // Bank B stays inside the mild range that kept the mirrored drawings connected.
        // AE rotation is clockwise, opposite the Python preview signs.
        var bRPos = [], bLPos = [];
        var bRH = [], bLH = [], bRK = [], bLK = [], bRA = [], bLA = [];
        for (f = 0; f <= duration * fps; f++) {
          t = f / fps;
          var bStep = Math.floor(t / stepDur + 1e-6);
          var bLocal = (t - bStep * stepDur) / stepDur;
          var bOdd = (bStep % 2) === 1;
          var bTravel = bOdd ? stride * bLocal : 0;
          var phase;
          if (bLocal < 0.25) phase = bLocal / 0.25;
          else if (bLocal < 0.5) phase = 1;
          else if (bLocal < 0.75) phase = 1 - ((bLocal - 0.5) / 0.25) * 0.35;
          else phase = 0.65 * (1 - ((bLocal - 0.75) / 0.25));
          var downB = bLocal < 0.25 ? bLocal / 0.25 : (bLocal < 0.5 ? (0.5 - bLocal) / 0.25 : 0);
          // Left foot plants on the opposite stride. Right foot swings through.
          bLPos.push([t, [lRest[0] - bTravel, lRest[1] + 2 * downB]]);
          bRPos.push([t, [rRest[0] + (bOdd ? 10 * bLocal : 0), rRest[1] - (bOdd ? 12 * phase : 0)]]);
          bLH.push([t, bOdd ? -4 * phase : 0]);
          bLK.push([t, bOdd ? -8 * phase - 2 * downB : 0]);
          bLA.push([t, bOdd ? 3 * phase : 0]);
          bRH.push([t, bOdd ? 14 * phase : 0]);
          bRK.push([t, bOdd ? -24 * phase : 0]);
          bRA.push([t, bOdd ? -12 * phase : 0]);
        }
        keys(bank.rThigh.property("Position"), bRPos, false);
        keys(bank.lThigh.property("Position"), bLPos, false);
        keys(bank.rThigh.property("Rotation"), bRH, false);
        keys(bank.lThigh.property("Rotation"), bLH, false);
        keys(bank.rShin.property("Rotation"), bRK, false);
        keys(bank.lShin.property("Rotation"), bLK, false);
        keys(bank.rFoot.property("Rotation"), bRA, false);
        keys(bank.lFoot.property("Rotation"), bLA, false);
      } else {
        keys(bank.rThigh.property("Position"), rPos, false);
        keys(bank.lThigh.property("Position"), lPos, false);
        keys(bank.rThigh.property("Rotation"), rHip, false);
        keys(bank.lThigh.property("Rotation"), lHip, false);
        keys(bank.rShin.property("Rotation"), rKnee, false);
        keys(bank.lShin.property("Rotation"), lKnee, false);
        keys(bank.rFoot.property("Rotation"), rAnk, false);
        keys(bank.lFoot.property("Rotation"), lAnk, false);
      }
    }

    plantLock(bankA, jointsA, false);
    plantLock(bankB, jointsB, true);

    var aLayers = [bankA.under, bankA.rThigh, bankA.rShin, bankA.rFoot, bankA.lThigh, bankA.lShin, bankA.lFoot];
    var bLayers = [bankB.under, bankB.rThigh, bankB.rShin, bankB.rFoot, bankB.lThigh, bankB.lShin, bankB.lFoot];
    var aOp = [];
    var bOp = [];
    for (f = 0; f <= duration * fps; f++) {
      t = f / fps;
      var si = Math.floor((t + 0.0001) / stepDur);
      var useA = (si % 2) === 0;
      aOp.push([t, useA ? 100 : 0]);
      bOp.push([t, useA ? 0 : 100]);
    }
    var n;
    for (n = 0; n < aLayers.length; n++) holdOpacity(aLayers[n], aOp);
    for (n = 0; n < bLayers.length; n++) holdOpacity(bLayers[n], bOp);
    while (bankA.under.property("Opacity").numKeys > 0) bankA.under.property("Opacity").removeKey(1);
    while (bankB.under.property("Opacity").numKeys > 0) bankB.under.property("Opacity").removeKey(1);
    bankA.under.property("Opacity").setValue(0);
    bankB.under.property("Opacity").setValue(0);

    if (outProj.exists) outProj.remove();
    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);
    flush("SHOT12 BUILD DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SHOT12 BUILD FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
