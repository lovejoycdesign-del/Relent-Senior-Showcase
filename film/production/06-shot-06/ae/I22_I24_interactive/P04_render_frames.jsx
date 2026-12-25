// Render stills at marker times for contact sheets (interactive AE)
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
  function queueStill(comp, t, outFile) {
    comp.workAreaStart = Math.max(0, t);
    comp.workAreaDuration = 1.0 / comp.frameRate;
    var item = app.project.renderQueue.items.add(comp);
    try {
      item.outputModule(1).applyTemplate("PNG Sequence");
    } catch (e1) {
      try {
        item.outputModule(1).applyTemplate("Photoshop");
      } catch (e2) {
        item.outputModule(1).applyTemplate("Lossless");
      }
    }
    item.outputModule(1).file = outFile;
    return item;
  }
  try {
    flush("P04 START render frames");
    app.beginSuppressDialogs();
    clearRQ();

    var arm = findComp("I23_ARM_ARTICULATION");
    var leg = findComp("I24_LEG_ARTICULATION");
    var grid = findComp("I22_ARM_TRANSPARENCY_GRID");
    if (!arm || !leg) {
      flush("P04 FAIL missing comps");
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
    for (i = 0; i < armTimes.length; i++) {
      queueStill(arm, armTimes[i][0], new File(exportDir.fsName + "/" + armTimes[i][1] + "_.png"));
    }
    for (i = 0; i < legTimes.length; i++) {
      queueStill(leg, legTimes[i][0], new File(exportDir.fsName + "/" + legTimes[i][1] + "_.png"));
    }
    if (grid) {
      queueStill(grid, 0.0, new File(exportDir.fsName + "/arm_alpha_grid_.png"));
    }
    flush("P04 queued " + app.project.renderQueue.numItems + " items");
    app.project.renderQueue.render();
    flush("P04 render complete");
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P04 PASS");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("P04 FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
