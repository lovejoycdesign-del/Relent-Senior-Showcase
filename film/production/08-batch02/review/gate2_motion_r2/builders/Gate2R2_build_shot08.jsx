// Shot 08 Gate 2 R2 carton placement. Opens the R2 project and adds a comp.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var art = batchRoot.fsName + "/review/gate2_motion_r2/assets/shot08_articulated";
  var bgPath = batchRoot.fsName + "/assets/layered_approved/shot08-bg.png";
  var logFile = new File(aeFolder.fsName + "/gate2r2_shot08_build_log.txt");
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
  function keys(prop, pairs) {
    while (prop.numKeys > 0) prop.removeKey(1);
    for (var i = 0; i < pairs.length; i++) prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    easeProp(prop);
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
    flush("SHOT08 BUILD START " + app.version);
    app.beginSuppressDialogs();
    if (!app.project || !app.project.file || app.project.file.fsName !== outProj.fsName) {
      if (app.project) app.project.close(CloseOptions.SAVE_CHANGES);
      app.open(outProj);
    }
    if (!findComp("SHOT12_GATE2_R2") || !findComp("SHOT07_GATE2_R2")) {
      throw new Error("earlier Gate 2 R2 comps missing");
    }
    var old = findComp("SHOT08_GATE2_R2");
    if (old) old.remove();

    var shot = app.project.items.addComp("SHOT08_GATE2_R2", 1920, 1080, 1, 4.0, 24);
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

    // Feet and shadow stay planted. Torso carries the weight shift.
    keys(torso.property("Position"), [
      [0.0, [954, 548]],
      [0.35, [954, 551]],
      [1.10, [962, 542]],
      [1.80, [968, 538]],
      [2.30, [968, 541]],
      [2.70, [967, 541]],
      [3.30, [964, 542]],
      [4.00, [964, 542]]
    ]);
    keys(upper.property("Rotation"), [
      [0.0, 12], [0.35, 15], [1.10, 6], [1.80, 0], [2.30, 1], [2.70, 1], [3.30, 5], [4.00, 4]
    ]);
    keys(fore.property("Rotation"), [
      [0.0, 10], [0.35, 12], [1.10, 5], [1.80, 0], [2.30, 2], [2.70, 2], [3.30, 8], [4.00, 6]
    ]);
    // Carton follows the hand through the raise, settles onto the shelf, then stays while the hand releases.
    keys(carton.property("Position"), [
      [0.0, [1299.38, 235.94]],
      [0.35, [1304.05, 263.33]],
      [1.10, [1291.40, 178.64]],
      [1.80, [1273.50, 126.50]],
      [2.30, [1280.32, 151.70]],
      [4.00, [1280.32, 151.70]]
    ]);
    keys(carton.property("Rotation"), [
      [0.0, 22],
      [0.35, 27],
      [1.10, 11],
      [1.80, 0],
      [2.30, 3],
      [4.00, 3]
    ]);

    // Keep the gripping hand above the carton until the release.
    carton.moveBefore(fore);

    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);
    flush("SHOT08 BUILD DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SHOT08 BUILD FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
