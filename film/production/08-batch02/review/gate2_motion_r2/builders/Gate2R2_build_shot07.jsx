// Shot 07 Gate 2 R2 distant walk. Opens the R2 project and adds a comp.
// Does not create a new project and does not write locked AEPs.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var art = batchRoot.fsName + "/review/gate2_motion_r2/assets/shot07_articulated";
  var bgPath = batchRoot.fsName + "/assets/layered_approved/shot07-bg.png";
  var logFile = new File(aeFolder.fsName + "/gate2r2_shot07_build_log.txt");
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
  function findComp(name) {
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof CompItem && it.name === name) return it;
    }
    return null;
  }
  function removeComp(name) {
    var existing = findComp(name);
    if (existing) existing.remove();
  }

  try {
    if (logFile.exists) logFile.remove();
    flush("SHOT07 BUILD START " + app.version);
    app.beginSuppressDialogs();
    if (!app.project || !app.project.file || app.project.file.fsName !== outProj.fsName) {
      if (app.project) app.project.close(CloseOptions.SAVE_CHANGES);
      app.open(outProj);
    }
    if (!findComp("SHOT12_GATE2_R2")) throw new Error("Shot 12 comp missing; refusing to rebuild over an empty project");
    removeComp("SHOT07_GATE2_R2");

    var shot = app.project.items.addComp("SHOT07_GATE2_R2", 1920, 1080, 1, 4.5, 24);
    shot.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot, bgPath, "BG");

    var ctrl = shot.layers.addNull();
    ctrl.name = "CTRL_ROOT";
    ctrl.property("Position").setValue([960, 540]);

    var shadow = addArt(shot, art + "/shot07-shadow.png", "SHADOW");
    shadow.parent = ctrl;

    function addBank(prefix, tag, joints) {
      var rThigh = pin(addArt(shot, art + "/shot07-" + prefix + "-right-thigh.png", tag + "_R_THIGH"), joints.rHip[0], joints.rHip[1]);
      var rShin = pin(addArt(shot, art + "/shot07-" + prefix + "-right-shin.png", tag + "_R_SHIN"), joints.rKnee[0], joints.rKnee[1]);
      var rFoot = pin(addArt(shot, art + "/shot07-" + prefix + "-right-foot.png", tag + "_R_FOOT"), joints.rAnkle[0], joints.rAnkle[1]);
      var lThigh = pin(addArt(shot, art + "/shot07-" + prefix + "-left-thigh.png", tag + "_L_THIGH"), joints.lHip[0], joints.lHip[1]);
      var lShin = pin(addArt(shot, art + "/shot07-" + prefix + "-left-shin.png", tag + "_L_SHIN"), joints.lKnee[0], joints.lKnee[1]);
      var lFoot = pin(addArt(shot, art + "/shot07-" + prefix + "-left-foot.png", tag + "_L_FOOT"), joints.lAnkle[0], joints.lAnkle[1]);
      rThigh.parent = ctrl;
      lThigh.parent = ctrl;
      rShin.parent = rThigh;
      rFoot.parent = rShin;
      lShin.parent = lThigh;
      lFoot.parent = lShin;
      return { rThigh: rThigh, rShin: rShin, rFoot: rFoot, lThigh: lThigh, lShin: lShin, lFoot: lFoot };
    }

    var jointsA = {
      rHip: [780, 916], rKnee: [779, 955], rAnkle: [787, 976],
      lHip: [777, 916], lKnee: [780, 947], lAnkle: [767, 976]
    };
    var jointsB = {
      rHip: [779, 916], rKnee: [776, 947], rAnkle: [789, 976],
      lHip: [776, 916], lKnee: [777, 955], lAnkle: [769, 976]
    };
    var bankB = addBank("b", "B", jointsB);
    var bankA = addBank("a", "A", jointsA);

    var torso = addArt(shot, art + "/shot07-torso.png", "TORSO");
    torso.parent = ctrl;

    var duration = 4.5;
    var fps = 24;
    var stepDur = 0.45;
    var stride = 14;
    var startX = -48;
    var f, t;

    var rootPos = [];
    var torsoRot = [];
    for (f = 0; f <= duration * fps; f++) {
      t = f / fps;
      var step = t / stepDur;
      var whole = Math.floor(step + 1e-6);
      var frac = step - whole;
      var x = startX + whole * stride + stride * frac;
      var local = (t % stepDur) / stepDur;
      var y = 0;
      if (local < 0.22) y = 2 * (local / 0.22);
      else if (local < 0.55) y = 2 - 4 * ((local - 0.22) / 0.33);
      else y = -2 + 2 * ((local - 0.55) / 0.45);
      rootPos.push([t, [960 + x, 540 + y]]);
      var side = (whole % 2) === 0 ? 1 : -1;
      torsoRot.push([t, 0.7 * side * Math.sin(local * Math.PI)]);
    }
    keys(ctrl.property("Position"), rootPos, true);
    keys(torso.property("Rotation"), torsoRot, false);

    var shadowPos = [];
    for (f = 0; f <= duration * fps; f++) {
      t = f / fps;
      var sStep = Math.floor(t / stepDur + 1e-6);
      var sLocal = (t - sStep * stepDur) / stepDur;
      var sY = 0;
      if (sLocal < 0.22) sY = 2 * (sLocal / 0.22);
      else if (sLocal < 0.55) sY = 2 - 4 * ((sLocal - 0.22) / 0.33);
      else sY = -2 + 2 * ((sLocal - 0.55) / 0.45);
      shadowPos.push([t, [960 - stride * sLocal, 540 - sY]]);
    }
    keys(shadow.property("Position"), shadowPos, true);

    function plantLock(bank, isB) {
      var rRest = bank.rThigh.property("Position").value;
      var lRest = bank.lThigh.property("Position").value;
      var rPos = [], lPos = [];
      var rHip = [], lHip = [], rKnee = [], lKnee = [], rAnk = [], lAnk = [];
      if (isB) {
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
          lPos.push([t, [lRest[0] - bTravel, lRest[1] + 1 * downB]]);
          rPos.push([t, [rRest[0] + (bOdd ? 3 * bLocal : 0), rRest[1] - (bOdd ? 4 * phase : 0)]]);
          lHip.push([t, bOdd ? -2 * phase : 0]);
          lKnee.push([t, bOdd ? -6 * phase - 1 * downB : 0]);
          lAnk.push([t, bOdd ? 2 * phase : 0]);
          rHip.push([t, bOdd ? 9 * phase : 0]);
          rKnee.push([t, bOdd ? -16 * phase : 0]);
          rAnk.push([t, bOdd ? -7 * phase : 0]);
        }
      } else {
        for (f = 0; f <= duration * fps; f++) {
          t = f / fps;
          var stepIndex = Math.floor(t / stepDur + 1e-6);
          var local = (t - stepIndex * stepDur) / stepDur;
          var even = (stepIndex % 2) === 0;
          var travelInStep = stride * local;
          var swing = Math.sin(local * Math.PI);
          var down = local < 0.25 ? local / 0.25 : (local < 0.5 ? (0.5 - local) / 0.25 : 0);
          if (even) {
            rPos.push([t, [rRest[0] - travelInStep, rRest[1] + 1 * down]]);
            lPos.push([t, [lRest[0] + 3 * local, lRest[1] - 4 * swing]]);
            rHip.push([t, 1.5 * down]);
            lHip.push([t, -9 * swing]);
            rKnee.push([t, 3 * down]);
            lKnee.push([t, 16 * swing + 1 * down]);
            rAnk.push([t, -1.5 * down]);
            lAnk.push([t, 7 * swing]);
          } else {
            lPos.push([t, [lRest[0] - travelInStep, lRest[1] + 1 * down]]);
            rPos.push([t, [rRest[0] + 3 * local, rRest[1] - 4 * swing]]);
            lHip.push([t, -1.5 * down]);
            rHip.push([t, 9 * swing]);
            lKnee.push([t, 3 * down]);
            rKnee.push([t, 16 * swing + 1 * down]);
            lAnk.push([t, 1.5 * down]);
            rAnk.push([t, -7 * swing]);
          }
        }
      }
      keys(bank.rThigh.property("Position"), rPos, false);
      keys(bank.lThigh.property("Position"), lPos, false);
      keys(bank.rThigh.property("Rotation"), rHip, false);
      keys(bank.lThigh.property("Rotation"), lHip, false);
      keys(bank.rShin.property("Rotation"), rKnee, false);
      keys(bank.lShin.property("Rotation"), lKnee, false);
      keys(bank.rFoot.property("Rotation"), rAnk, false);
      keys(bank.lFoot.property("Rotation"), lAnk, false);
    }

    plantLock(bankA, false);
    plantLock(bankB, true);

    var aLayers = [bankA.rThigh, bankA.rShin, bankA.rFoot, bankA.lThigh, bankA.lShin, bankA.lFoot];
    var bLayers = [bankB.rThigh, bankB.rShin, bankB.rFoot, bankB.lThigh, bankB.lShin, bankB.lFoot];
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

    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);
    flush("SHOT07 BUILD DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SHOT07 BUILD FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
