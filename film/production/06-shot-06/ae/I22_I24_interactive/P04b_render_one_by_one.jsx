// Render each still separately so timeSpan is not overwritten across RQ items
(function () {
  var folder = File($.fileName).parent;
  var shot = folder.parent.parent;
  var exportDir = new Folder(shot.fsName + "/ae/I22_I24_interactive/export");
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
  function renderStill(comp, t, outStem) {
    clearRQ();
    var fps = comp.frameRate;
    var frameDur = 1.0 / fps;
    // Snap to frame
    var ft = Math.round(t * fps) / fps;
    comp.time = ft;
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = ft;
    item.timeSpanDuration = frameDur;
    try {
      item.outputModule(1).applyTemplate("Photoshop");
    } catch (e1) {
      try {
        item.outputModule(1).applyTemplate("PNG Sequence");
      } catch (e2) {
        item.outputModule(1).applyTemplate("Lossless");
      }
    }
    var outFile = new File(exportDir.fsName + "/" + outStem + "_.png");
    item.outputModule(1).file = outFile;
    flush("renderStill " + comp.name + " t=" + ft + " -> " + outStem);
    app.project.renderQueue.render();
  }
  try {
    flush("P04b START");
    app.beginSuppressDialogs();
    var arm = findComp("I23_ARM_ARTICULATION");
    var leg = findComp("I24_LEG_ARTICULATION");
    var grid = findComp("I22_ARM_TRANSPARENCY_GRID");
    if (!arm || !leg) {
      flush("P04b FAIL missing comps");
      app.endSuppressDialogs(false);
      return;
    }

    var armTimes = [
      [0.0, "arm_neutral"],
      [0.8, "arm_shoulder_fwd"],
      [1.6, "arm_shoulder_back"],
      [2.2, "arm_elbow_30"],
      [2.8, "arm_elbow_60"],
      [3.4, "arm_elbow_90"],
      [4.0, "arm_wrist"]
    ];
    var legTimes = [
      [0.0, "leg_neutral"],
      [0.8, "leg_hip_fwd"],
      [1.6, "leg_hip_back"],
      [2.2, "leg_knee_45"],
      [2.9, "leg_knee_90"],
      [3.5, "leg_heel"],
      [4.1, "leg_toe"]
    ];
    var i;
    for (i = 0; i < armTimes.length; i++) renderStill(arm, armTimes[i][0], armTimes[i][1]);
    for (i = 0; i < legTimes.length; i++) renderStill(leg, legTimes[i][0], legTimes[i][1]);
    if (grid) renderStill(grid, 0.0, "arm_alpha_grid");

    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P04b PASS");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("P04b FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
