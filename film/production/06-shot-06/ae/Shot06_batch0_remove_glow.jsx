// Remove the misaligned window glow from the Batch 0 Shot 06 comp and re-render. Does not touch approved projects.
(function () {
  var aeFolder = File($.fileName).parent;
  var logFile = new File(aeFolder.fsName + "/FULLBODY_walk_interactive/prod_log.txt");
  var exportDir = new Folder(aeFolder.fsName + "/FULLBODY_walk_interactive/export/batch0");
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
  try {
    flush("B0B START");
    app.beginSuppressDialogs();
    var proj = new File(aeFolder.fsName + "/RELENT_Shot06_Batch0.aep");
    if (!app.project || !app.project.file || app.project.file.fsName !== proj.fsName) {
      if (app.project) app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
      app.open(proj);
    }
    var shot = findComp("SHOT06_CORKTREE_BATCH0");
    if (!shot) {
      flush("B0B FAIL comp");
      app.endSuppressDialogs(false);
      return;
    }
    try {
      shot.layer("ENV_WINDOW_GLOW").enabled = false;
      flush("B0B glow disabled");
    } catch (eGlow) {
      flush("B0B glow missing " + eGlow.toString());
    }
    app.project.save(proj);
    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(shot);
    item.timeSpanStart = 0;
    item.timeSpanDuration = 6;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("B0B template " + e1.toString()); }
    var out = new File(exportDir.fsName + "/shot06_batch0_.avi");
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    app.project.renderQueue.render();
    flush("B0B rendered exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    app.project.save(proj);
    flush("B0B DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("B0B FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
