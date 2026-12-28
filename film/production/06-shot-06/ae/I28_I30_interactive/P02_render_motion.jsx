// Render I30 review comps from the editable project. One sequence at a time.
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
  function renderSeq(comp, stem) {
    clearRQ();
    comp.workAreaStart = 0;
    comp.workAreaDuration = comp.duration;
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = 0;
    item.timeSpanDuration = comp.duration;
    try {
      item.outputModule(1).applyTemplate("Lossless");
    } catch (e1) {
      flush("template fallback " + e1.toString());
    }
    item.outputModule(1).file = new File(exportDir.fsName + "/" + stem + ".avi");
    flush("seq " + stem + " dur=" + comp.duration + " frames=" + Math.round(comp.duration * comp.frameRate));
    app.project.renderQueue.render();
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
      item.outputModule(1).applyTemplate("Lossless");
    } catch (e1) {
      flush("template fallback " + e1.toString());
    }
    item.outputModule(1).file = new File(exportDir.fsName + "/" + stem + "_.avi");
    flush("still " + stem + " t=" + ft);
    app.project.renderQueue.render();
  }
  try {
    flush("P02 START");
    app.beginSuppressDialogs();
    var projectFile = new File(folder.fsName + "/RELENT_I28_I30_Articulation.aep");
    var cur = app.project.file ? app.project.file.fsName : "";
    flush("P02 project " + cur);
    if (/CorktreeRd|STACK_ONLY|RIG_v|I22_I24|I25_I27/i.test(cur)) {
      flush("P02 ABORT protected project");
      app.endSuppressDialogs(false);
      return;
    }
    if (!cur || cur.toLowerCase() !== projectFile.fsName.toLowerCase()) {
      flush("P02 opening " + projectFile.fsName);
      app.open(projectFile);
    } else {
      app.project.save(projectFile);
      flush("P02 saved open project");
    }
    var arm = findComp("I30_ARM_MOTION");
    var leg = findComp("I30_LEG_MOTION");
    var armFk = findComp("I29_ARM_FK");
    var legFk = findComp("I29_LEG_FK");
    if (!arm || !leg || !armFk || !legFk) {
      flush("P02 FAIL comps");
      app.endSuppressDialogs(false);
      return;
    }
    renderSeq(arm, "arm");
    renderSeq(leg, "leg");
    renderStill(armFk, 2.20, "fk_elbow_45");
    renderStill(armFk, 3.20, "fk_elbow_90");
    renderStill(legFk, 3.05, "fk_knee_70");
    renderStill(legFk, 3.55, "fk_heel");
    app.project.save(projectFile);
    flush("P02 DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("P02 FAIL " + e.toString());
    try {
      app.endSuppressDialogs(false);
    } catch (e2) {}
  }
})();
