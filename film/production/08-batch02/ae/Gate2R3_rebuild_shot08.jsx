// Rebuild Shot 08 in the R3 project only. Does not open locked AEPs.
(function () {
  var aeFolder = new Folder("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/film/production/08-batch02/ae");
  var batchRoot = aeFolder.parent;
  var art = batchRoot.fsName + "/review/gate2_motion_r3/assets/shot08_articulated";
  var bgPath = batchRoot.fsName + "/assets/layered_approved/shot08-bg.png";
  var logFile = new File(aeFolder.fsName + "/gate2r3_shot08_rebuild_log.txt");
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
    flush("SHOT08 REBUILD START " + app.version);
    app.beginSuppressDialogs();
    if (!app.project || !app.project.file || app.project.file.fsName !== outProj.fsName) {
      if (app.project) app.project.close(CloseOptions.SAVE_CHANGES);
      app.open(outProj);
    }
    var old = findComp("SHOT08_GATE2_R3");
    if (old) old.remove();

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
    // Carton follows the raise, contacts the shelf, settles, then stays while the hand releases.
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
    // Keep the gripping hand visible over the carton through contact and settle.
    fore.moveBefore(carton);

    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);
    flush("SHOT08 REBUILD DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SHOT08 REBUILD FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
