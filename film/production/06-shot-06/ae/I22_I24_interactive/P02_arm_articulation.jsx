// I23 — Functional arm articulation (interactive)
// Method: shoulder Rotation (anchor at shoulder) + CC Bend It at elbow + CC Bend It at wrist
// Oversized canvas so Bend It does not clip hand/sleeve. NOT whole-image-only rotation.
(function () {
  var folder = File($.fileName).parent;
  var logFile = new File(folder.fsName + "/prod_log.txt");
  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
  }
  function findFootage(namePart) {
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof FootageItem && it.name.indexOf(namePart) >= 0) return it;
    }
    return null;
  }
  try {
    flush("P02 START arm articulation");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (/CorktreeRd|STACK_ONLY|RIG_v/i.test(cur)) {
      flush("P02 ABORT production project: " + cur);
      return;
    }
    var armItem = findFootage("arm_clean");
    if (!armItem) {
      flush("P02 FAIL no arm_clean footage");
      return;
    }

    var fps = 24;
    var dur = 5; // seconds
    var pad = 420;
    var cw = armItem.width + pad * 2;
    var ch = armItem.height + pad * 2;

    // Transparency-grid proof solid (light checker via shape is heavy; use mid-gray + note)
    var gridComp = app.project.items.addComp("I22_ARM_TRANSPARENCY_GRID", cw, ch, 1, 1, fps);
    gridComp.bgColor = [0.75, 0.75, 0.75];
    var gLayer = gridComp.layers.add(armItem);
    gLayer.name = "arm_clean_alpha_check";
    gLayer.property("Position").setValue([cw / 2, ch / 2]);
    flush("P02 transparency check comp OK");

    var armComp = app.project.items.addComp("I23_ARM_ARTICULATION", cw, ch, 1, dur, fps);
    armComp.bgColor = [48 / 255, 46 / 255, 42 / 255];
    var layer = armComp.layers.add(armItem);
    layer.name = "arm_continuous";
    // Shoulder-ish anchor (upper third of artwork)
    var shX = armItem.width / 2;
    var shY = Math.max(40, armItem.height * 0.08);
    layer.property("Anchor Point").setValue([shX, shY]);
    layer.property("Position").setValue([cw / 2, ch * 0.18]);
    flush("P02 shoulder anchor set");

    // Elbow Bend It — Start/End span elbow band; oversized comp prevents clipping
    var elbowY = armItem.height * 0.42;
    var wristY = armItem.height * 0.72;
    var elbowFX = layer.property("ADBE Effect Parade").addProperty("CC Bend It");
    elbowFX.name = "ELBOW_Bend";
    try {
      elbowFX.property("Start").setValue([armItem.width / 2, elbowY - 50]);
      elbowFX.property("End").setValue([armItem.width / 2, elbowY + 70]);
    } catch (eSE) {
      flush("P02 elbow Start/End note " + eSE.toString());
    }
    flush("P02 ELBOW_Bend added");

    var wristFX = layer.property("ADBE Effect Parade").addProperty("CC Bend It");
    wristFX.name = "WRIST_Bend";
    try {
      wristFX.property("Start").setValue([armItem.width / 2, wristY - 35]);
      wristFX.property("End").setValue([armItem.width / 2, wristY + 55]);
    } catch (eW) {
      flush("P02 wrist Start/End note " + eW.toString());
    }
    flush("P02 WRIST_Bend added");

    var rot = layer.property("Rotation");
    var eBend = elbowFX.property("Bend");
    var wBend = wristFX.property("Bend");

    // Timeline markers + independent joint keys
    // t=0 Neutral
    rot.setValueAtTime(0.0, 0);
    eBend.setValueAtTime(0.0, 0);
    wBend.setValueAtTime(0.0, 0);
    // t=0.8 Shoulder forward (rotation only; elbow/wrist 0) — proves independence
    rot.setValueAtTime(0.8, -28);
    eBend.setValueAtTime(0.8, 0);
    wBend.setValueAtTime(0.8, 0);
    // t=1.6 Shoulder back
    rot.setValueAtTime(1.6, 22);
    eBend.setValueAtTime(1.6, 0);
    wBend.setValueAtTime(1.6, 0);
    // return shoulder; elbow 30°
    rot.setValueAtTime(2.2, 0);
    eBend.setValueAtTime(2.2, -28); // ~30 deg visual bend
    wBend.setValueAtTime(2.2, 0);
    // elbow ~60
    rot.setValueAtTime(2.8, 0);
    eBend.setValueAtTime(2.8, -52);
    wBend.setValueAtTime(2.8, 0);
    // elbow ~90
    rot.setValueAtTime(3.4, 0);
    eBend.setValueAtTime(3.4, -78);
    wBend.setValueAtTime(3.4, 0);
    // wrist curl with mild elbow hold
    rot.setValueAtTime(4.0, -6);
    eBend.setValueAtTime(4.0, -35);
    wBend.setValueAtTime(4.0, -40);
    // return
    rot.setValueAtTime(4.8, 0);
    eBend.setValueAtTime(4.8, 0);
    wBend.setValueAtTime(4.8, 0);
    flush("P02 keyframes set (shoulder/elbow/wrist independent)");

    armComp.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
    armComp.markerProperty.setValueAtTime(0.8, new MarkerValue("SHOULDER_FWD"));
    armComp.markerProperty.setValueAtTime(1.6, new MarkerValue("SHOULDER_BACK"));
    armComp.markerProperty.setValueAtTime(2.2, new MarkerValue("ELBOW_30"));
    armComp.markerProperty.setValueAtTime(2.8, new MarkerValue("ELBOW_60"));
    armComp.markerProperty.setValueAtTime(3.4, new MarkerValue("ELBOW_90"));
    armComp.markerProperty.setValueAtTime(4.0, new MarkerValue("WRIST"));

    armComp.openInViewer();
    armComp.time = 3.4;
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P02 saved; viewer on ELBOW_90");
    flush("P02 PASS");
  } catch (e) {
    flush("P02 FAIL " + e.toString());
  }
})();
