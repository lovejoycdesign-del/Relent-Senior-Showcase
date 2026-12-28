// I24 — Functional leg articulation (interactive)
// Method: hip Rotation + CC Bend It at knee + CC Bend It at ankle (heel/toe)
// Stationary ground GUIDE as separate shape layer. Continuous pants→shoe connection.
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
    flush("P03 START leg articulation");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (/CorktreeRd|STACK_ONLY|RIG_v/i.test(cur)) {
      flush("P03 ABORT production project: " + cur);
      return;
    }
    var legItem = findFootage("leg_clean");
    if (!legItem) {
      flush("P03 FAIL no leg_clean footage");
      return;
    }

    var fps = 24;
    var dur = 5;
    var pad = 420;
    var cw = legItem.width + pad * 2;
    var ch = legItem.height + pad * 2;

    var legComp = app.project.items.addComp("I24_LEG_ARTICULATION", cw, ch, 1, dur, fps);
    legComp.bgColor = [48 / 255, 46 / 255, 42 / 255];

    var layer = legComp.layers.add(legItem);
    layer.name = "leg_continuous";
    var hipX = legItem.width / 2;
    var hipY = Math.max(30, legItem.height * 0.06);
    layer.property("Anchor Point").setValue([hipX, hipY]);
    layer.property("Position").setValue([cw / 2, ch * 0.14]);
    flush("P03 hip anchor set");

    var kneeY = legItem.height * 0.45;
    var ankleY = legItem.height * 0.82;

    var kneeFX = layer.property("ADBE Effect Parade").addProperty("CC Bend It");
    kneeFX.name = "KNEE_Bend";
    try {
      kneeFX.property("Start").setValue([legItem.width / 2, kneeY - 55]);
      kneeFX.property("End").setValue([legItem.width / 2, kneeY + 75]);
    } catch (e1) {
      flush("P03 knee SE note " + e1.toString());
    }

    var ankleFX = layer.property("ADBE Effect Parade").addProperty("CC Bend It");
    ankleFX.name = "ANKLE_Bend";
    try {
      ankleFX.property("Start").setValue([legItem.width / 2 - 10, ankleY - 40]);
      ankleFX.property("End").setValue([legItem.width / 2 + 25, ankleY + 50]);
    } catch (e2) {
      flush("P03 ankle SE note " + e2.toString());
    }
    flush("P03 KNEE_Bend + ANKLE_Bend added");

    // Stationary ground guide (not painted into PNG)
    var ground = legComp.layers.addShape();
    ground.name = "GROUND_GUIDE_STATIONARY";
    var gContents = ground.property("Contents");
    var gGroup = gContents.addProperty("ADBE Shape Group");
    var gPath = gGroup.property("Contents").addProperty("ADBE Shape Path Group");
    var shape = new Shape();
    var gy = ch - 90;
    shape.vertices = [[60, gy], [cw - 60, gy]];
    shape.closed = false;
    gPath.property("ADBE Shape Path").property("Path").setValue(shape);
    var gStroke = gGroup.property("Contents").addProperty("ADBE Shape Stroke");
    gStroke.property("Color").setValue([232 / 255, 221 / 255, 197 / 255]);
    gStroke.property("Stroke Width").setValue(3);
    ground.moveToBeginning();
    flush("P03 ground guide OK");

    var rot = layer.property("Rotation");
    var kBend = kneeFX.property("Bend");
    var aBend = ankleFX.property("Bend");

    // Neutral
    rot.setValueAtTime(0.0, 0);
    kBend.setValueAtTime(0.0, 0);
    aBend.setValueAtTime(0.0, 0);
    // Hip forward (independent)
    rot.setValueAtTime(0.8, -18);
    kBend.setValueAtTime(0.8, 0);
    aBend.setValueAtTime(0.8, 0);
    // Hip back
    rot.setValueAtTime(1.6, 16);
    kBend.setValueAtTime(1.6, 0);
    aBend.setValueAtTime(1.6, 0);
    // Knee bend ~45 (hip neutral)
    rot.setValueAtTime(2.2, 0);
    kBend.setValueAtTime(2.2, 40);
    aBend.setValueAtTime(2.2, 0);
    // Knee ~90
    rot.setValueAtTime(2.9, -4);
    kBend.setValueAtTime(2.9, 75);
    aBend.setValueAtTime(2.9, 10);
    // Heel lift (ankle)
    rot.setValueAtTime(3.5, 0);
    kBend.setValueAtTime(3.5, 15);
    aBend.setValueAtTime(3.5, -35);
    // Toe down / plantar
    rot.setValueAtTime(4.1, 0);
    kBend.setValueAtTime(4.1, 10);
    aBend.setValueAtTime(4.1, 30);
    // return
    rot.setValueAtTime(4.8, 0);
    kBend.setValueAtTime(4.8, 0);
    aBend.setValueAtTime(4.8, 0);
    flush("P03 keyframes set");

    legComp.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
    legComp.markerProperty.setValueAtTime(0.8, new MarkerValue("HIP_FWD"));
    legComp.markerProperty.setValueAtTime(1.6, new MarkerValue("HIP_BACK"));
    legComp.markerProperty.setValueAtTime(2.2, new MarkerValue("KNEE_45"));
    legComp.markerProperty.setValueAtTime(2.9, new MarkerValue("KNEE_90"));
    legComp.markerProperty.setValueAtTime(3.5, new MarkerValue("HEEL_LIFT"));
    legComp.markerProperty.setValueAtTime(4.1, new MarkerValue("TOE"));

    legComp.openInViewer();
    legComp.time = 2.9;
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P03 saved; viewer on KNEE_90");
    flush("P03 PASS");
  } catch (e) {
    flush("P03 FAIL " + e.toString());
  }
})();
