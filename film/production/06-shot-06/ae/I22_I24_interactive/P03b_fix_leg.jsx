// I24 fix — rebuild leg articulation; ground as solid line via text/shape-safe method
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
  function removeComp(name) {
    for (var i = app.project.numItems; i >= 1; i--) {
      var it = app.project.item(i);
      if (it instanceof CompItem && it.name === name) it.remove();
    }
  }
  function getBendProp(fx) {
    try {
      var p = fx.property("Bend");
      if (p) return p;
    } catch (e0) {}
    return fx.property(1);
  }
  try {
    flush("P03b START");
    var legItem = findFootage("leg_clean");
    if (!legItem) {
      flush("P03b FAIL no leg");
      return;
    }
    removeComp("I24_LEG_ARTICULATION");

    var fps = 24;
    var dur = 5;
    var pad = 480;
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

    var parade = layer.property("ADBE Effect Parade");
    var kneeFX = parade.addProperty("CC Bend It");
    kneeFX.name = "KNEE_Bend";
    var ankleFX = parade.addProperty("CC Bend It");
    ankleFX.name = "ANKLE_Bend";

    var kneeY = legItem.height * 0.45;
    var ankleY = legItem.height * 0.82;
    try {
      kneeFX.property("Start").setValue([legItem.width / 2, kneeY - 55]);
      kneeFX.property("End").setValue([legItem.width / 2, kneeY + 75]);
    } catch (e1) {
      try {
        kneeFX.property(2).setValue([legItem.width / 2, kneeY - 55]);
        kneeFX.property(3).setValue([legItem.width / 2, kneeY + 75]);
      } catch (e1b) {
        flush("knee SE " + e1b.toString());
      }
    }
    try {
      ankleFX.property("Start").setValue([legItem.width / 2 - 10, ankleY - 40]);
      ankleFX.property("End").setValue([legItem.width / 2 + 25, ankleY + 50]);
    } catch (e2) {
      try {
        ankleFX.property(2).setValue([legItem.width / 2 - 10, ankleY - 40]);
        ankleFX.property(3).setValue([legItem.width / 2 + 25, ankleY + 50]);
      } catch (e2b) {
        flush("ankle SE " + e2b.toString());
      }
    }
    flush("P03b effects OK");

    // Ground guide: thin solid (no shape group API)
    var gy = ch - 90;
    var ground = legComp.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "GROUND_GUIDE_STATIONARY", cw - 120, 3, 1);
    ground.property("Position").setValue([cw / 2, gy]);
    ground.moveToBeginning();
    flush("P03b ground solid OK");

    var rot = layer.property("Rotation");
    var kBend = getBendProp(kneeFX);
    var aBend = getBendProp(ankleFX);

    function k(prop, t, v) {
      prop.setValueAtTime(t, v);
    }
    k(rot, 0.0, 0); k(kBend, 0.0, 0); k(aBend, 0.0, 0);
    k(rot, 0.8, -18); k(kBend, 0.8, 0); k(aBend, 0.8, 0);
    k(rot, 1.6, 16); k(kBend, 1.6, 0); k(aBend, 1.6, 0);
    k(rot, 2.2, 0); k(kBend, 2.2, 40); k(aBend, 2.2, 0);
    k(rot, 2.9, -4); k(kBend, 2.9, 75); k(aBend, 2.9, 10);
    k(rot, 3.5, 0); k(kBend, 3.5, 15); k(aBend, 3.5, -35);
    k(rot, 4.1, 0); k(kBend, 4.1, 10); k(aBend, 4.1, 30);
    k(rot, 4.8, 0); k(kBend, 4.8, 0); k(aBend, 4.8, 0);
    flush("P03b keys OK");

    try {
      legComp.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
      legComp.markerProperty.setValueAtTime(0.8, new MarkerValue("HIP_FWD"));
      legComp.markerProperty.setValueAtTime(1.6, new MarkerValue("HIP_BACK"));
      legComp.markerProperty.setValueAtTime(2.2, new MarkerValue("KNEE_45"));
      legComp.markerProperty.setValueAtTime(2.9, new MarkerValue("KNEE_90"));
      legComp.markerProperty.setValueAtTime(3.5, new MarkerValue("HEEL_LIFT"));
      legComp.markerProperty.setValueAtTime(4.1, new MarkerValue("TOE"));
    } catch (eM) {
      flush("markers skip " + eM.toString());
    }

    legComp.openInViewer();
    legComp.time = 2.9;
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P03b PASS");
  } catch (e) {
    flush("P03b FAIL " + e.toString());
  }
})();
