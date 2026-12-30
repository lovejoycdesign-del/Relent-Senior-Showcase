// Shot 09 Gate 2 R2 heavy lift. Opens the R2 project and adds a comp.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var art = batchRoot.fsName + "/review/gate2_motion_r2/assets/shot09_articulated";
  var bgPath = batchRoot.fsName + "/assets/layered_approved/shot09-bg.png";
  var keyPath = art + "/shot09_lift_keys.json";
  var logFile = new File(aeFolder.fsName + "/gate2r2_shot09_build_log.txt");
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
  function findComp(name) {
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof CompItem && it.name === name) return it;
    }
    return null;
  }
  function readKeys() {
    var file = new File(keyPath);
    if (!file.exists) throw new Error("missing keys");
    file.open("r");
    var text = file.read();
    file.close();
    return eval("(" + text + ")");
  }
  function applyBone(layer, frames, field) {
    var pos = layer.property("Position");
    var rot = layer.property("Rotation");
    while (pos.numKeys > 0) pos.removeKey(1);
    while (rot.numKeys > 0) rot.removeKey(1);
    for (var i = 0; i < frames.length; i++) {
      var sample = frames[i][field];
      pos.setValueAtTime(frames[i].t, sample.pos);
      rot.setValueAtTime(frames[i].t, sample.rot);
    }
    for (var k = 1; k <= pos.numKeys; k++) {
      pos.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      rot.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    }
  }

  try {
    if (logFile.exists) logFile.remove();
    flush("SHOT09 BUILD START " + app.version);
    app.beginSuppressDialogs();
    if (!app.project || !app.project.file || app.project.file.fsName !== outProj.fsName) {
      if (app.project) app.project.close(CloseOptions.SAVE_CHANGES);
      app.open(outProj);
    }
    if (!findComp("SHOT12_GATE2_R2") || !findComp("SHOT07_GATE2_R2") || !findComp("SHOT08_GATE2_R2")) {
      throw new Error("earlier Gate 2 R2 comps missing");
    }
    var old = findComp("SHOT09_GATE2_R2");
    if (old) old.remove();

    var data = readKeys();
    var shot = app.project.items.addComp("SHOT09_GATE2_R2", 1920, 1080, 1, 4.5, 24);
    shot.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot, bgPath, "BG");
    addArt(shot, art + "/shot09-contact-shadow.png", "SHADOW");
    var lShin = pin(addArt(shot, art + "/shot09-left-shin.png", "LEFT_SHIN"), 455, 962);
    var rShin = pin(addArt(shot, art + "/shot09-right-shin.png", "RIGHT_SHIN"), 1098, 964);
    var lThigh = pin(addArt(shot, art + "/shot09-left-thigh.png", "LEFT_THIGH"), 698, 668);
    var rThigh = pin(addArt(shot, art + "/shot09-right-thigh.png", "RIGHT_THIGH"), 862, 656);
    addArt(shot, art + "/shot09-left-foot.png", "LEFT_FOOT");
    addArt(shot, art + "/shot09-right-foot.png", "RIGHT_FOOT");
    var torso = pin(addArt(shot, art + "/shot09-torso.png", "TORSO"), 780, 662);
    var carton = pin(addArt(shot, art + "/shot09-carton.png", "CARTON"), 1210, 756);
    var arm = pin(addArt(shot, art + "/shot09-gripping-arm.png", "GRIP"), 992, 348);

    applyBone(lThigh, data.frames, "leftThigh");
    applyBone(lShin, data.frames, "leftShin");
    applyBone(rThigh, data.frames, "rightThigh");
    applyBone(rShin, data.frames, "rightShin");
    applyBone(torso, data.frames, "torso");
    applyBone(arm, data.frames, "arm");
    applyBone(carton, data.frames, "carton");

    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);
    flush("SHOT09 BUILD DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SHOT09 BUILD FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
