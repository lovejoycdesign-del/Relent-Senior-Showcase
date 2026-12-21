// Replace broken After Effects text with locked type cards, remove the Shot 04 sweep, and re-render.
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
  function replaceText(comp, layerName, path, y, t0, t1) {
    var old = comp.layer(layerName);
    old.enabled = false;
    var layer = comp.layers.add(importFootage(path));
    layer.name = layerName + "_CARD";
    layer.property("Position").setValue([960, y]);
    var op = layer.property("Opacity");
    op.setValueAtTime(t0, 0);
    op.setValueAtTime(t1, 100);
    layer.moveBefore(old);
    return layer;
  }
  try {
    flush("B1B START");
    app.beginSuppressDialogs();
    var proj = new File(aeFolder.fsName + "/RELENT_Batch01.aep");
    if (!app.project || !app.project.file || app.project.file.fsName !== proj.fsName) {
      if (app.project) app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
      app.open(proj);
    }
    var opening = findComp("OPENING_KINETIC");
    var shot4 = findComp("SHOT04_REFLECTION");
    var preview = findComp("BATCH01_OPENING_SHOTS_01_05");
    if (!opening || !shot4 || !preview) {
      flush("B1B FAIL comps");
      app.endSuppressDialogs(false);
      return;
    }
    replaceText(opening, "TITLE_RELENT", assetDir + "/opening-relent.png", 540, 0.4, 1.6);
    replaceText(opening, "TITLE_CENTURY", assetDir + "/opening-century.png", 540, 1.8, 2.6);
    replaceText(opening, "SERENITY_PRAYER", assetDir + "/opening-prayer.png", 540, 5.0, 6.4);
    try { shot4.layer("WINDOW_SWEEP").enabled = false; } catch (eSweep) { flush("B1B sweep " + eSweep.toString()); }
    app.project.save(proj);

    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(preview);
    item.timeSpanStart = 0;
    item.timeSpanDuration = 45;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("B1B template " + e1.toString()); }
    var out = new File(exportDir.fsName + "/batch01_preview_.avi");
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    app.project.renderQueue.render();
    flush("B1B rendered exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    app.project.save(proj);
    flush("B1B DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("B1B FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
