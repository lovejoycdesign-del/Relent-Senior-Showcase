// Render I27 stills (intermediates) + full PNG sequences for short motion previews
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
  function om(item) {
    try {
      item.outputModule(1).applyTemplate("Photoshop");
    } catch (e1) {
      try {
        item.outputModule(1).applyTemplate("PNG Sequence");
      } catch (e2) {
        item.outputModule(1).applyTemplate("Lossless");
      }
    }
  }
  function renderStill(comp, t, stem) {
    clearRQ();
    var fps = comp.frameRate;
    var ft = Math.round(t * fps) / fps;
    comp.time = ft;
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = ft;
    item.timeSpanDuration = 1.0 / fps;
    om(item);
    item.outputModule(1).file = new File(exportDir.fsName + "/" + stem + "_.png");
    flush("still " + stem + " t=" + ft);
    app.project.renderQueue.render();
  }
  function renderSeq(comp, stem) {
    clearRQ();
    comp.workAreaStart = 0;
    comp.workAreaDuration = comp.duration;
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = 0;
    item.timeSpanDuration = comp.duration;
    try {
      item.outputModule(1).applyTemplate("PNG Sequence");
    } catch (e1) {
      om(item);
    }
    item.outputModule(1).file = new File(exportDir.fsName + "/" + stem + "_[#####].png");
    flush("seq " + stem);
    app.project.renderQueue.render();
  }
  try {
    flush("P02 START");
    app.beginSuppressDialogs();
    var arm = findComp("I27_ARM_MOTION");
    var leg = findComp("I27_LEG_MOTION");
    var grid = findComp("I25_ARM_TRANSPARENCY_GRID");
    if (!arm || !leg) {
      flush("P02 FAIL comps");
      app.endSuppressDialogs(false);
      return;
    }

    var armTimes = [
      [0.0, "arm_00_neutral"],
      [0.5, "arm_01_mid_fwd"],
      [0.9, "arm_02_shoulder_fwd"],
      [1.7, "arm_03_shoulder_back"],
      [2.1, "arm_04_elbow_15"],
      [2.45, "arm_05_elbow_45"],
      [2.8, "arm_06_elbow_75"],
      [3.15, "arm_07_elbow_90"],
      [3.5, "arm_08_wrist"],
      [3.9, "arm_09_return"]
    ];
    var legTimes = [
      [0.0, "leg_00_flat"],
      [0.9, "leg_01_hip_fwd"],
      [1.7, "leg_02_hip_back"],
      [2.1, "leg_03_knee_25"],
      [2.5, "leg_04_knee_55"],
      [2.85, "leg_05_knee_90"],
      [3.2, "leg_06_heel"],
      [3.45, "leg_07_flat2"],
      [3.7, "leg_08_toe_off"],
      [3.95, "leg_09_return"]
    ];
    var i;
    for (i = 0; i < armTimes.length; i++) renderStill(arm, armTimes[i][0], armTimes[i][1]);
    for (i = 0; i < legTimes.length; i++) renderStill(leg, legTimes[i][0], legTimes[i][1]);
    if (grid) renderStill(grid, 0.0, "arm_alpha_grid");

    // Full motion sequences for MP4
    renderSeq(arm, "arm_motion");
    renderSeq(leg, "leg_motion");

    app.project.save(new File(folder.fsName + "/RELENT_I25_I27_Articulation.aep"));
    flush("P02 PASS");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("P02 FAIL " + e.toString());
    try {
      app.endSuppressDialogs(false);
    } catch (e2) {}
  }
})();
