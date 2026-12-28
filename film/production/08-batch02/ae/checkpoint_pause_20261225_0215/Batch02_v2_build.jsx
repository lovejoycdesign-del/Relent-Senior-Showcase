// RELENT Batch 2 v2 — editable After Effects project.
// No scene labels. Shot 11 keeps the approved motion.
// Interactive After Effects 2027 only.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var layered = batchRoot.fsName + "/assets/layered_v2";
  var logFile = new File(aeFolder.fsName + "/prod_log_v2.txt");
  var exportDir = new Folder(aeFolder.fsName + "/export");
  if (!exportDir.exists) exportDir.create();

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
        incoming.push(new KeyframeEase(0, 62));
        outgoing.push(new KeyframeEase(0, 62));
      }
      try { prop.setTemporalEaseAtKey(k, incoming, outgoing); } catch (eEase) {}
    }
  }
  function keys(prop, pairs) {
    for (var i = 0; i < pairs.length; i++) prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    easeProp(prop);
  }
  function renderShort(comp, name, dur) {
    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = 0;
    item.timeSpanDuration = dur;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("template " + e1.toString()); }
    var out = new File(exportDir.fsName + "/" + name);
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    app.project.renderQueue.render();
    flush("render " + name + " exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    return out;
  }

  try {
    if (logFile.exists) logFile.remove();
    flush("B2V2 START " + app.version);
    app.beginSuppressDialogs();
    app.newProject();

    // Shot 07 — establishing hold, nearest truck creeps. Workers stay in the plate.
    var shot07 = app.project.items.addComp("SHOT07_WAREHOUSE", 1920, 1080, 1, 6, 24);
    shot07.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot07, layered + "/shot07-bg.png", "BG");
    var truck07 = addArt(shot07, layered + "/shot07-truck.png", "TRUCK");
    keys(truck07.property("Position"), [
      [0.0, [960, 540]],
      [6.0, [938, 540]]
    ]);
    addArt(shot07, layered + "/shot07-figure.png", "FIGURE");

    // Shot 08 — carton placement. Plate pose is the end of the action.
    var shot08 = app.project.items.addComp("SHOT08_HARD_WORK", 1920, 1080, 1, 5, 24);
    shot08.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot08, layered + "/shot08-bg.png", "BG");
    addArt(shot08, layered + "/shot08-figure.png", "FIGURE");
    var upper08 = pin(addArt(shot08, layered + "/shot08-upperarm.png", "UPPERARM"), 1010, 340);
    var fore08 = pin(addArt(shot08, layered + "/shot08-forearm.png", "FOREARM"), 1102, 214);
    var box08 = pin(addArt(shot08, layered + "/shot08-box.png", "BOX"), 1102, 214);
    fore08.parent = upper08;
    box08.parent = fore08;
    keys(upper08.property("Rotation"), [
      [0.0, 18],
      [2.1, 8],
      [4.2, 0],
      [5.0, 0]
    ]);
    keys(fore08.property("Rotation"), [
      [0.0, -14],
      [2.1, -6],
      [4.2, 0],
      [5.0, 0]
    ]);

    // Shot 10 — scan light, small aim, carton nudge.
    var shot10 = app.project.items.addComp("SHOT10_SCANNING", 1920, 1080, 1, 5, 24);
    shot10.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot10, layered + "/shot10-bg.png", "BG");
    addArt(shot10, layered + "/shot10-figure.png", "FIGURE");
    var box10 = addArt(shot10, layered + "/shot10-box.png", "BOX");
    keys(box10.property("Position"), [
      [0.0, [960, 540]],
      [3.2, [960, 540]],
      [4.4, [982, 540]],
      [5.0, [982, 540]]
    ]);
    var scan10 = pin(addArt(shot10, layered + "/shot10-scanner.png", "SCANNER"), 980, 620);
    keys(scan10.property("Rotation"), [
      [0.0, 0],
      [0.6, -4],
      [1.2, 0],
      [5.0, 0]
    ]);
    var light10 = addArt(shot10, layered + "/shot10-scanlight.png", "SCANLIGHT");
    var lightOp = light10.property("Opacity");
    lightOp.setValueAtTime(0.0, 0);
    lightOp.setValueAtTime(1.0, 0);
    lightOp.setValueAtTime(1.15, 80);
    lightOp.setValueAtTime(1.4, 35);
    lightOp.setValueAtTime(1.7, 90);
    lightOp.setValueAtTime(2.1, 40);
    lightOp.setValueAtTime(2.5, 85);
    lightOp.setValueAtTime(3.0, 45);
    lightOp.setValueAtTime(3.6, 70);
    lightOp.setValueAtTime(3.85, 0);
    lightOp.setValueAtTime(5.0, 0);

    // Shot 11 — approved v1 motion, scene label omitted.
    var shot11 = app.project.items.addComp("SHOT11_EXHAUSTION", 1920, 1080, 1, 6, 24);
    shot11.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot11, layered + "/shot11-bg.png", "BG");
    var fig11 = addArt(shot11, layered + "/shot11-figure.png", "FIGURE");
    keys(fig11.property("Position"), [
      [0.0, [960, 548]],
      [2.0, [960, 552]],
      [4.0, [960, 550]],
      [6.0, [960, 551]]
    ]);
    keys(fig11.property("Scale"), [
      [0.0, [100, 100]],
      [3.0, [101.2, 101.2]],
      [6.0, [102.0, 102.0]]
    ]);
    var head11 = pin(addArt(shot11, layered + "/shot11-headhand.png", "HEAD_HAND"), 998, 420);
    keys(head11.property("Position"), [
      [0.0, [998, 412]],
      [1.5, [1000, 424]],
      [3.2, [999, 432]],
      [4.8, [998, 436]],
      [6.0, [998, 438]]
    ]);
    keys(head11.property("Rotation"), [
      [0.0, -1.5],
      [2.0, 0.8],
      [4.0, 2.2],
      [6.0, 2.6]
    ]);

    var outProj = new File(aeFolder.fsName + "/RELENT_Batch02.aep");
    app.project.save(outProj);
    flush("saved " + outProj.fsName + " bytes " + outProj.length);

    renderShort(shot07, "shot07_test.avi", 1.0);
    renderShort(shot08, "shot08_test.avi", 1.0);
    renderShort(shot10, "shot10_test.avi", 1.5);
    renderShort(shot11, "shot11_test.avi", 1.0);
    app.project.save(outProj);
    flush("B2V2 DONE bytes " + outProj.length);
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("B2V2 FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
