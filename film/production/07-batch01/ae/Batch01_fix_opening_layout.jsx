// Keep RELENT, CENTURY, and the prayer clear of the skyline window, then re-render.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var assetDir = batchRoot.fsName + "/assets";
  var logFile = new File(aeFolder.fsName + "/prod_log.txt");
  var exportDir = new Folder(aeFolder.fsName + "/export");
  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
  }
  function findComp(name) {
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof CompItem && it.name === name) return it;
    }
    return null;
  }
  function importFootage(path) {
    var io = new ImportOptions(new File(path));
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }
  function dropLayer(comp, name) {
    try { comp.layer(name).remove(); } catch (eDrop) {}
  }
  function addCard(comp, path, name, t0, t1) {
    var layer = comp.layers.add(importFootage(path));
    layer.name = name;
    layer.property("Position").setValue([960, 540]);
    var op = layer.property("Opacity");
    op.setValueAtTime(t0, 0);
    op.setValueAtTime(t1, 100);
    return layer;
  }
  try {
    flush("B1C START");
    app.beginSuppressDialogs();
    var proj = new File(aeFolder.fsName + "/RELENT_Batch01.aep");
    if (!app.project || !app.project.file || app.project.file.fsName !== proj.fsName) {
      if (app.project) app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
      app.open(proj);
    }
    var opening = findComp("OPENING_KINETIC");
    var preview = findComp("BATCH01_OPENING_SHOTS_01_05");
    if (!opening || !preview) {
      flush("B1C FAIL comps");
      app.endSuppressDialogs(false);
      return;
    }
    dropLayer(opening, "TITLE_RELENT_CARD");
    dropLayer(opening, "TITLE_CENTURY_CARD");
    addCard(opening, assetDir + "/opening-relent.png", "TITLE_RELENT_CARD", 0.4, 1.6);
    addCard(opening, assetDir + "/opening-century.png", "TITLE_CENTURY_CARD", 1.8, 2.6);
    var sky = opening.layer("SKYLINE_WINDOW");
    sky.property("Position").setValueAtTime(2.8, [960, 670]);
    sky.property("Position").setValueAtTime(4.2, [960, 598]);
    app.project.save(proj);

    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(preview);
    item.timeSpanStart = 0;
    item.timeSpanDuration = 45;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("B1C template " + e1.toString()); }
    var out = new File(exportDir.fsName + "/batch01_preview_.avi");
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    app.project.renderQueue.render();
    flush("B1C rendered exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    app.project.save(proj);
    flush("B1C DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("B1C FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
