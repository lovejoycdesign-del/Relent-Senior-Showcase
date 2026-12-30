// Gate 2 R3 preview project. New AEP only. Does not open locked projects for writing.
(function () {
  var aeFolder = new Folder("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/film/production/08-batch02/ae");
  var batchRoot = aeFolder.parent;
  var artRoot = batchRoot.fsName + "/review/gate2_motion_r3/assets";
  var logFile = new File(aeFolder.fsName + "/gate2r3_build_log.txt");
  var outProj = new File(aeFolder.fsName + "/RELENT_Batch02_Gate2_R3_preview.aep");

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
  function linearKeys(prop) {
    for (var k = 1; k <= prop.numKeys; k++) {
      prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    }
  }
  function keys(prop, pairs, linear) {
    while (prop.numKeys > 0) prop.removeKey(1);
    for (var i = 0; i < pairs.length; i++) prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    if (linear) linearKeys(prop);
    else easeProp(prop);
  }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function smooth(t) {
    if (t < 0) t = 0;
    if (t > 1) t = 1;
    return t * t * (3 - 2 * t);
  }
  function swingCurve(local, scale) {
    var lift, reach, hip, knee, ank;
    if (local < 0.18) {
      var u1 = smooth(local / 0.18);
      lift = lerp(0.0, 2.0, u1); reach = lerp(-0.48, -0.28, u1);
      hip = lerp(4.0, 2.0, u1); knee = lerp(4.0, 10.0, u1); ank = lerp(-1.0, 4.0, u1);
    } else if (local < 0.50) {
      var u2 = smooth((local - 0.18) / 0.32);
      lift = lerp(2.0, 15.0, u2); reach = lerp(-0.28, 0.06, u2);
      hip = lerp(2.0, -7.0, u2); knee = lerp(10.0, 24.0, u2); ank = lerp(4.0, 10.0, u2);
    } else if (local < 0.80) {
      var u3 = smooth((local - 0.50) / 0.30);
      lift = lerp(15.0, 8.0, u3); reach = lerp(0.06, 0.36, u3);
      hip = lerp(-7.0, -12.0, u3); knee = lerp(24.0, 10.0, u3); ank = lerp(10.0, 3.0, u3);
    } else {
      var u4 = smooth((local - 0.80) / 0.20);
      lift = lerp(8.0, 0.0, u4); reach = lerp(0.36, 0.50, u4);
      hip = lerp(-12.0, -4.0, u4); knee = lerp(10.0, 3.0, u4); ank = lerp(3.0, 0.0, u4);
    }
    return { lift: lift * scale, reach: reach, hip: hip * scale, knee: knee * scale, ank: ank * scale };
  }
  function plantCurve(local, scale) {
    var down;
    if (local < 0.22) down = smooth(local / 0.22);
    else if (local < 0.50) down = 1 - smooth((local - 0.22) / 0.28);
    else down = 0;
    return { down: down, hip: 2.4 * down * scale, knee: 7.0 * down * scale, ank: -2.0 * down * scale };
  }
  function bobAt(local, amp) {
    if (local < 0.22) return amp * (local / 0.22);
    if (local < 0.55) return amp - (amp + amp * 0.67) * ((local - 0.22) / 0.33);
    return -amp * 0.67 + (amp * 0.67) * ((local - 0.55) / 0.45);
  }

  function addWalkLeg(comp, art, prefix, side, joints, tag) {
    var thigh = pin(addArt(comp, art + "/" + prefix + "-a-" + side + "-thigh.png", tag + "_" + side.toUpperCase() + "_THIGH"), joints.hip[0], joints.hip[1]);
    var shin = pin(addArt(comp, art + "/" + prefix + "-a-" + side + "-shin.png", tag + "_" + side.toUpperCase() + "_SHIN"), joints.knee[0], joints.knee[1]);
    var cap = pin(addArt(comp, art + "/" + prefix + "-a-" + side + "-ankle-cap.png", tag + "_" + side.toUpperCase() + "_CAP"), joints.ankle[0], joints.ankle[1]);
    var foot = pin(addArt(comp, art + "/" + prefix + "-a-" + side + "-foot.png", tag + "_" + side.toUpperCase() + "_FOOT"), joints.ankle[0], joints.ankle[1]);
    return { thigh: thigh, shin: shin, cap: cap, foot: foot };
  }

  function keyWalk(ctrl, shadow, torso, pack, right, left, duration, fps, stepDur, stride, startX, scale, bobAmp, downAmp) {
    var rRest = right.thigh.property("Position").value;
    var lRest = left.thigh.property("Position").value;
    var rootPos = [];
    var torsoRot = [];
    var packPos = [];
    var shadowPos = [];
    var rPos = [], lPos = [];
    var rHip = [], lHip = [], rKnee = [], lKnee = [], rAnk = [], lAnk = [];
    var f, t;
    for (f = 0; f <= duration * fps; f++) {
      t = f / fps;
      var step = t / stepDur;
      var whole = Math.floor(step + 1e-6);
      var local = step - whole;
      var plantRight = (whole % 2) === 0;
      var travel = startX + stride * (whole + local);
      var bob = bobAt(local, bobAmp);
      rootPos.push([t, [960 + travel, 540 + bob]]);
      var side = plantRight ? 1 : -1;
      torsoRot.push([t, 0.55 * side * Math.sin(local * Math.PI)]);
      if (pack) packPos.push([t, [960, 540 + ((local > 0.35 && local < 0.7) ? 2 : 0)]]);
      shadowPos.push([t, [960 - stride * local, 540 - bob]]);

      var plant = plantCurve(local, scale);
      var swing = swingCurve(local, scale);
      var plantDx = -stride * local;
      var plantDy = downAmp * plant.down;

      function sideKeys(planted, sign, rest, posArr, hipArr, kneeArr, ankArr) {
        var dx, dy, hip, knee, ank;
        if (planted) {
          dx = plantDx; dy = plantDy;
          hip = sign * plant.hip; knee = sign * plant.knee; ank = sign * plant.ank;
        } else {
          dx = plantDx + stride * swing.reach;
          dy = -swing.lift;
          hip = sign * swing.hip; knee = sign * swing.knee; ank = sign * swing.ank;
        }
        posArr.push([t, [rest[0] + dx, rest[1] + dy]]);
        hipArr.push([t, hip]);
        kneeArr.push([t, knee]);
        ankArr.push([t, ank]);
      }
      sideKeys(plantRight, 1, rRest, rPos, rHip, rKnee, rAnk);
      sideKeys(!plantRight, -1, lRest, lPos, lHip, lKnee, lAnk);
    }
    keys(ctrl.property("Position"), rootPos, true);
    keys(torso.property("Rotation"), torsoRot, false);
    if (pack) keys(pack.property("Position"), packPos, false);
    keys(shadow.property("Position"), shadowPos, true);
    keys(right.thigh.property("Position"), rPos, false);
    keys(left.thigh.property("Position"), lPos, false);
    keys(right.thigh.property("Rotation"), rHip, false);
    keys(left.thigh.property("Rotation"), lHip, false);
    keys(right.shin.property("Rotation"), rKnee, false);
    keys(left.shin.property("Rotation"), lKnee, false);
    keys(right.foot.property("Rotation"), rAnk, false);
    keys(left.foot.property("Rotation"), lAnk, false);
  }

  function buildShot12() {
    var art = artRoot + "/shot12_articulated";
    var bgPath = batchRoot.fsName + "/assets/layered_approved/shot12-bg.png";
    var shot = app.project.items.addComp("SHOT12_GATE2_R3", 1920, 1080, 1, 4.5, 24);
    shot.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot, bgPath, "BG");
    var ctrl = shot.layers.addNull();
    ctrl.name = "CTRL_ROOT";
    ctrl.property("Position").setValue([960, 540]);
    var shadow = addArt(shot, art + "/shot12-shadow.png", "SHADOW");
    var jointsR = { hip: [652, 608], knee: [662, 822], ankle: [688, 908] };
    var jointsL = { hip: [548, 612], knee: [538, 818], ankle: [492, 908] };
    var right = addWalkLeg(shot, art, "shot12", "right", jointsR, "S12");
    var left = addWalkLeg(shot, art, "shot12", "left", jointsL, "S12");
    var torso = addArt(shot, art + "/shot12-torso-body.png", "TORSO");
    var pack = addArt(shot, art + "/shot12-backpack.png", "BACKPACK");
    shadow.parent = ctrl;
    right.thigh.parent = ctrl; left.thigh.parent = ctrl;
    right.shin.parent = right.thigh; right.cap.parent = right.shin; right.foot.parent = right.shin;
    left.shin.parent = left.thigh; left.cap.parent = left.shin; left.foot.parent = left.shin;
    torso.parent = ctrl;
    pack.parent = torso;
    keyWalk(ctrl, shadow, torso, pack, right, left, 4.5, 24, 0.50, 38, 0, 1.0, 6.0, 2.0);
    flush("built SHOT12_GATE2_R3");
  }

  function buildShot07() {
    var art = artRoot + "/shot07_articulated";
    var bgPath = batchRoot.fsName + "/assets/layered_approved/shot07-bg.png";
    var shot = app.project.items.addComp("SHOT07_GATE2_R3", 1920, 1080, 1, 4.5, 24);
    shot.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot, bgPath, "BG");
    var ctrl = shot.layers.addNull();
    ctrl.name = "CTRL_ROOT";
    ctrl.property("Position").setValue([960, 540]);
    var shadow = addArt(shot, art + "/shot07-shadow.png", "SHADOW");
    var jointsR = { hip: [780, 916], knee: [779, 955], ankle: [787, 976] };
    var jointsL = { hip: [777, 916], knee: [780, 947], ankle: [767, 976] };
    var right = addWalkLeg(shot, art, "shot07", "right", jointsR, "S07");
    var left = addWalkLeg(shot, art, "shot07", "left", jointsL, "S07");
    var torso = addArt(shot, art + "/shot07-torso.png", "TORSO");
    shadow.parent = ctrl;
    right.thigh.parent = ctrl; left.thigh.parent = ctrl;
    right.shin.parent = right.thigh; right.cap.parent = right.shin; right.foot.parent = right.shin;
    left.shin.parent = left.thigh; left.cap.parent = left.shin; left.foot.parent = left.shin;
    torso.parent = ctrl;
    keyWalk(ctrl, shadow, torso, null, right, left, 4.5, 24, 0.45, 14, -48, 0.55, 2.0, 1.0);
    flush("built SHOT07_GATE2_R3");
  }

  function buildShot08() {
    var art = artRoot + "/shot08_articulated";
    var bgPath = batchRoot.fsName + "/assets/layered_approved/shot08-bg.png";
    var shot = app.project.items.addComp("SHOT08_GATE2_R3", 1920, 1080, 1, 4.0, 24);
    shot.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot, bgPath, "BG");
    addArt(shot, art + "/shot08-contact-shadow.png", "SHADOW");
    addArt(shot, art + "/shot08-legs.png", "LEGS");
    var torso = addArt(shot, art + "/shot08-torso.png", "TORSO");
    var upper = pin(addArt(shot, art + "/shot08-upper-arm.png", "UPPER_ARM"), 1002, 292);
    var fore = pin(addArt(shot, art + "/shot08-forearm-hand.png", "FOREARM"), 1052, 250);
    var carton = pin(addArt(shot, art + "/shot08-carton.png", "CARTON"), 1265.5, 128.5);
    upper.parent = torso;
    fore.parent = upper;

    keys(torso.property("Position"), [
      [0.0, [954, 548]],
      [0.35, [954, 551]],
      [1.10, [962, 542]],
      [1.70, [968, 540]],
      [2.20, [968, 541]],
      [2.55, [967, 541]],
      [2.95, [965, 542]],
      [3.40, [964, 542]],
      [4.00, [964, 542]]
    ]);
    keys(upper.property("Rotation"), [
      [0.0, 12], [0.35, 15], [1.10, 6], [1.70, 22], [2.20, 24], [2.55, 24], [2.95, 28], [3.40, 32], [4.00, 30]
    ]);
    keys(fore.property("Rotation"), [
      [0.0, 10], [0.35, 12], [1.10, 5], [1.70, 18], [2.20, 20], [2.55, 20], [2.95, 24], [3.40, 28], [4.00, 26]
    ]);
    keys(carton.property("Position"), [
      [0.0, [1299.38, 235.94]],
      [0.35, [1304.05, 263.33]],
      [1.10, [1291.40, 178.64]],
      [1.70, [1273.50, 176.50]],
      [2.20, [1273.50, 180.50]],
      [4.00, [1273.50, 180.50]]
    ]);
    keys(carton.property("Rotation"), [
      [0.0, 22], [0.35, 27], [1.10, 11], [1.70, 4], [2.20, 3], [4.00, 3]
    ]);
    fore.moveBefore(carton);
    flush("built SHOT08_GATE2_R3");
  }

  try {
    if (logFile.exists) logFile.remove();
    flush("R3 BUILD START " + app.version);
    app.beginSuppressDialogs();
    if (app.project) app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
    app.newProject();
    buildShot12();
    buildShot07();
    buildShot08();
    if (outProj.exists) outProj.remove();
    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);
    flush("R3 BUILD DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("R3 BUILD FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
