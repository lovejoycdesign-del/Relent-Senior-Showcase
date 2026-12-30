(function () {
  var aeFolder = new Folder("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/film/production/08-batch02/ae");
  var proj = new File(aeFolder.fsName + "/RELENT_Batch02_Gate2_R3_preview.aep");
  var outRoot = new Folder(aeFolder.parent.fsName + "/review/gate2_motion_r3/_ae_png/shot08");
  var logFile = new File(aeFolder.fsName + "/gate2r3_shot08_render_log.txt");
  if (!outRoot.exists) outRoot.create();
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
    flush("SHOT08 RENDER START " + app.version);
    app.beginSuppressDialogs();
    app.open(proj);
    var comp = findComp("SHOT08_GATE2_R3");
    if (!comp) throw new Error("missing SHOT08_GATE2_R3");
    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = 0;
    item.timeSpanDuration = comp.duration;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) {}
    item.outputModule(1).file = new File(outRoot.fsName + "/shot08.avi");
    app.project.renderQueue.render();
    flush("status " + app.project.renderQueue.item(1).status);
    flush("SHOT08 RENDER DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SHOT08 RENDER FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e3) {}
  }
})();
