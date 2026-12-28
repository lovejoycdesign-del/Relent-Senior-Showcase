// RELENT Recovery 3.1 — import arm PNG + basic rotation/position keyframes
// Diagnostic only. NOT a character rig. NOT production I22–I24.
(function () {
  var scriptFile = File($.fileName);
  var folder = scriptFile.parent;
  var shotRoot = folder.parent.parent; // 06-shot-06
  var armPath = shotRoot.fsName + "/layers/character_I22_I24/arm_neutral_source.png";
  var logFile = new File(folder.fsName + "/recovery.log");
  logFile.open("a");
  function flush(msg) {
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
    logFile.open("a");
  }
  try {
    flush("R3_01 START — arm import + rotation/position keyframes");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (cur.indexOf("CorktreeRd") >= 0 || cur.indexOf("STACK_ONLY") >= 0 || cur.indexOf("RIG_v") >= 0) {
      flush("R3_01 ABORT — production project open: " + cur);
      logFile.close();
      return;
    }
    flush("R3_01 project: " + (cur || "(untitled)"));

    var armFile = new File(armPath);
    if (!armFile.exists) {
      flush("R3_01 FAIL — arm asset missing: " + armPath);
      logFile.close();
      return;
    }
    flush("R3_01 importing: " + armFile.fsName);
    var io = new ImportOptions(armFile);
    io.importAs = ImportAsType.FOOTAGE;
    var armItem = app.project.importFile(io);
    flush("R3_01 imported w=" + armItem.width + " h=" + armItem.height);

    var fps = 24;
    var dur = 3;
    var comp = app.project.items.addComp(
      "RECOVERY_ARM_BASIC",
      Math.max(960, armItem.width + 200),
      Math.max(1080, armItem.height + 200),
      1,
      dur,
      fps
    );
    comp.bgColor = [48 / 255, 46 / 255, 42 / 255];
    flush("R3_01 comp created: " + comp.name);

    var layer = comp.layers.add(armItem);
    layer.name = "arm_recovery_test";
    var cx = comp.width / 2;
    var cy = comp.height / 2;
    layer.property("Position").setValue([cx, cy]);
    // Anchor near shoulder for readable rotation
    layer.property("Anchor Point").setValue([armItem.width / 2, 100]);
    layer.property("Position").setValue([cx, cy * 0.35]);
    flush("R3_01 layer placed");

    var rot = layer.property("Rotation");
    var pos = layer.property("Position");
    rot.setValueAtTime(0.0, 0);
    pos.setValueAtTime(0.0, [cx, cy * 0.35]);
    rot.setValueAtTime(1.0, -25);
    pos.setValueAtTime(1.0, [cx + 40, cy * 0.35]);
    rot.setValueAtTime(2.0, 20);
    pos.setValueAtTime(2.0, [cx - 30, cy * 0.35]);
    rot.setValueAtTime(2.9, 0);
    pos.setValueAtTime(2.9, [cx, cy * 0.35]);
    flush("R3_01 rotation+position keyframes set");

    // Open comp in viewer so UI shows it
    comp.openInViewer();
    flush("R3_01 openInViewer OK");

    // Save into scratch only
    var scratch = new File(folder.fsName + "/scratch/RELENT_recovery_scratch.aep");
    app.project.save(scratch);
    flush("R3_01 saved scratch after arm keyframes");
    flush("R3_01 PASS");
  } catch (e) {
    flush("R3_01 FAIL: " + e.toString());
  }
  logFile.close();
})();
