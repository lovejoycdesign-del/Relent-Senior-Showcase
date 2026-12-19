// Render FK stills so rotation sign can be checked before the motion export.
(function () {
  var folder = File($.fileName).parent;
  var exportDir = new Folder(folder.fsName + "/export");
  if (!exportDir.exists) exportDir.create();
  var logFile = new File(folder.fsName + "/prod_log.txt");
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
  function clearRQ() {
    var rq = app.project.renderQueue;
    while (rq.numItems > 0) rq.item(1).remove();
  }
  function renderStill(comp, t, stem) {
    clearRQ();
    var fps = comp.frameRate;
    var ft = Math.round(t * fps) / fps;
    comp.time = ft;
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = ft;
    item.timeSpanDuration = 1.0 / fps;
    try {
      item.outputModule(1).applyTemplate("PNG Sequence");
    } catch (e1) {
      item.outputModule(1).applyTemplate("Lossless");
    }
    item.outputModule(1).file = new File(exportDir.fsName + "/" + stem + "_.png");
    flush("still " + stem + " t=" + ft + " size=" + comp.width + "x" + comp.height);
    app.project.renderQueue.render();
  }
  try {
    flush("SIGN START");
    app.beginSuppressDialogs();
    var projectFile = new File(folder.fsName + "/RELENT_I28_I30_Articulation.aep");
    if (!app.project.file || app.project.file.fsName !== projectFile.fsName) {
      app.open(projectFile);
    }
    var armFk = findComp("I29_ARM_FK");
    var legFk = findComp("I29_LEG_FK");
    var armReview = null;
    var legReview = null;
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof FootageItem && /arm_0000/.test(it.name)) armReview = it;
      if (it instanceof FootageItem && /leg_0000/.test(it.name)) legReview = it;
    }
    if (armReview) flush("arm sequence duration " + armReview.duration + " frames " + Math.round(armReview.duration * armReview.frameRate));
    if (legReview) flush("leg sequence duration " + legReview.duration + " frames " + Math.round(legReview.duration * legReview.frameRate));
    if (!armFk || !legFk) {
      flush("SIGN FAIL comps");
      app.endSuppressDialogs(false);
      return;
    }
    renderStill(armFk, 0, "fk_arm_rest");
    renderStill(armFk, 3.20, "fk_elbow_90");
    renderStill(legFk, 0, "fk_leg_rest");
    renderStill(legFk, 3.55, "fk_heel");
    flush("SIGN DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("SIGN FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
