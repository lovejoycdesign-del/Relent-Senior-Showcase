// Render a one-second test from the saved Batch 2 project. Logs queue state.
(function () {
  var aeFolder = File($.fileName).parent;
  var logFile = new File(aeFolder.fsName + "/render_test_log.txt");
  var exportDir = new Folder(aeFolder.fsName + "/export");
  if (!exportDir.exists) exportDir.create();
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
    if (logFile.exists) logFile.remove();
    flush("RENDER TEST START " + app.version);
    var proj = new File(aeFolder.fsName + "/RELENT_Batch02.aep");
    flush("project exists " + proj.exists + " bytes " + proj.length);
    app.open(proj);
    flush("opened items " + app.project.numItems + " file " + app.project.file.fsName);
    var comp = findComp("SHOT07_WAREHOUSE");
    flush("shot07 " + (comp ? "yes" : "no"));
    if (!comp) throw new Error("missing SHOT07_WAREHOUSE");
    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = 0;
    item.timeSpanDuration = 1.0;
    flush("rq status " + item.status + " templates " + item.outputModule(1).templates.join("|"));
    try {
      item.outputModule(1).applyTemplate("Lossless");
      flush("applied Lossless");
    } catch (e1) {
      flush("Lossless failed " + e1.toString());
    }
    var out = new File(exportDir.fsName + "/shot07_test.avi");
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    flush("output file " + item.outputModule(1).file.fsName);
    flush("render begin");
    app.project.renderQueue.render();
    flush("render end status " + item.status);
    flush("exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    app.project.save(proj);
    flush("RENDER TEST DONE");
  } catch (e) {
    flush("RENDER TEST FAIL " + e.toString());
  }
})();
