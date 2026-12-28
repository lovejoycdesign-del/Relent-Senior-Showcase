// RELENT Recovery 3.2 — CC Bend It on a duplicate layer (separate from rotation test)
// Diagnostic only. NOT a completed character rig.
(function () {
  var scriptFile = File($.fileName);
  var folder = scriptFile.parent;
  var logFile = new File(folder.fsName + "/recovery.log");
  logFile.open("a");
  function flush(msg) {
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
    logFile.open("a");
  }
  try {
    flush("R3_02 START — CC Bend It separate test");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (cur.indexOf("CorktreeRd") >= 0 || cur.indexOf("STACK_ONLY") >= 0 || cur.indexOf("RIG_v") >= 0) {
      flush("R3_02 ABORT — production project open: " + cur);
      logFile.close();
      return;
    }

    var armItem = null;
    var i;
    for (i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof FootageItem && it.name.indexOf("arm_neutral_source") >= 0) {
        armItem = it;
        break;
      }
    }
    if (!armItem) {
      flush("R3_02 FAIL — arm footage not in project (run R3_01 first)");
      logFile.close();
      return;
    }

    var fps = 24;
    var dur = 3;
    var comp = app.project.items.addComp(
      "RECOVERY_ARM_BEND",
      Math.max(960, armItem.width + 200),
      Math.max(1080, armItem.height + 200),
      1,
      dur,
      fps
    );
    comp.bgColor = [48 / 255, 46 / 255, 42 / 255];
    var layer = comp.layers.add(armItem);
    layer.name = "arm_bend_test";
    layer.property("Position").setValue([comp.width / 2, comp.height / 2]);
    flush("R3_02 bend comp + layer ready");

    var fx = null;
    try {
      fx = layer.property("ADBE Effect Parade").addProperty("CC Bend It");
      flush("R3_02 CC Bend It added: " + fx.matchName + " / " + fx.name);
    } catch (eAdd) {
      flush("R3_02 FAIL — CC Bend It unavailable: " + eAdd.toString());
      logFile.close();
      return;
    }

    try {
      fx.property("Start").setValue([armItem.width / 2, armItem.height * 0.35]);
      fx.property("End").setValue([armItem.width / 2, armItem.height * 0.65]);
      flush("R3_02 Start/End set");
    } catch (eSE) {
      flush("R3_02 Start/End note: " + eSE.toString());
    }

    var bend = fx.property("Bend");
    bend.setValueAtTime(0.0, 0);
    bend.setValueAtTime(1.0, -40);
    bend.setValueAtTime(2.0, 40);
    bend.setValueAtTime(2.9, 0);
    flush("R3_02 Bend keyframes set");

    comp.openInViewer();
    flush("R3_02 openInViewer OK");

    var scratch = new File(folder.fsName + "/scratch/RELENT_recovery_scratch.aep");
    app.project.save(scratch);
    flush("R3_02 saved scratch after Bend It");
    flush("R3_02 PASS");
  } catch (e) {
    flush("R3_02 FAIL: " + e.toString());
  }
  logFile.close();
})();
