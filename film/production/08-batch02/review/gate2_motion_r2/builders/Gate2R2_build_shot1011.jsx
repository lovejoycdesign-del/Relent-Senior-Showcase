// Shot 10 timing pass and Shot 11 preserved Gate 2 keys. Opens the R2 project.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var art = batchRoot.fsName + "/review/gate2_motion_r2/assets";
  var bg = batchRoot.fsName + "/assets/layered_approved";
  var logFile = new File(aeFolder.fsName + "/gate2r2_shot1011_build_log.txt");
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
        incoming.push(new KeyframeEase(0, 55));
        outgoing.push(new KeyframeEase(0, 55));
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
  function travelKeys(layer, pairs, linear) {
    var rest = layer.property("Position").value;
    var built = [];
    for (var i = 0; i < pairs.length; i++) {
      built.push([pairs[i][0], [rest[0] + pairs[i][1], rest[1] + pairs[i][2]]]);
    }
    keys(layer.property("Position"), built, linear);
  }
  function findComp(name) {
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof CompItem && it.name === name) return it;
    }
    return null;
  }

  try {
    if (logFile.exists) logFile.remove();
    flush("SHOT1011 BUILD START " + app.version);
    app.beginSuppressDialogs();
    if (!app.project || !app.project.file || app.project.file.fsName !== outProj.fsName) {
      if (app.project) app.project.close(CloseOptions.SAVE_CHANGES);
      app.open(outProj);
    }
    if (!findComp("SHOT12_GATE2_R2") || !findComp("SHOT07_GATE2_R2") || !findComp("SHOT08_GATE2_R2") || !findComp("SHOT09_GATE2_R2")) {
      throw new Error("earlier Gate 2 R2 comps missing");
    }

    var old10 = findComp("SHOT10_GATE2_R2");
    if (old10) old10.remove();
    var old11 = findComp("SHOT11_GATE2_R2");
    if (old11) old11.remove();

    // Shot 10 — same R3 stack and verified AE 0 to -4.5 range. Timing, aim, and pause only.
    // Linear keys so the ease cannot overshoot the verified range.
    var shot10 = app.project.items.addComp("SHOT10_GATE2_R2", 1920, 1080, 1, 4.0, 24);
    shot10.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot10, bg + "/shot10-bg.png", "BG");
    addArt(shot10, art + "/shot10_preserved/shot10-carton.png", "CARTON");
    addArt(shot10, art + "/shot10_preserved/shot10-body.png", "BODY");
    var arm10 = pin(addArt(shot10, art + "/shot10_preserved/shot10-scan-arm.png", "SCAN_ARM"), 568, 448);
    keys(arm10.property("Rotation"), [
      [0.00, 0],
      [0.45, 0],
      [1.25, -4.5],
      [2.45, -4.5],
      [3.25, 0],
      [4.00, 0]
    ], true);

    // Shot 11 — preserved first Gate 2 keys. No reconstruction.
    var shot11 = app.project.items.addComp("SHOT11_GATE2_R2", 1920, 1080, 1, 4.5, 24);
    shot11.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot11, bg + "/shot11-bg.png", "BG");
    var body11 = addArt(shot11, art + "/shot11_preserved/shot11-body.png", "BODY");
    var head11 = pin(addArt(shot11, art + "/shot11_preserved/shot11-head-support.png", "HEAD_SUPPORT"), 848, 642);
    var breath11 = [
      [0.0, 0, 0],
      [1.1, 0, 2],
      [2.2, 0, 0],
      [3.3, 0, 2],
      [4.5, 0, 1]
    ];
    travelKeys(body11, breath11, false);
    travelKeys(head11, breath11, false);
    keys(head11.property("Rotation"), [
      [0.0, 0],
      [1.4, -1.2],
      [2.8, 0.8],
      [4.5, 0.4]
    ], false);

    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);
    flush("SHOT1011 BUILD DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SHOT1011 BUILD FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
