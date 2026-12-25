// I23 fix — rebuild arm articulation with safe property access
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
      if (it instanceof CompItem && it.name === name) {
        it.remove();
        flush("removed comp " + name);
      }
    }
  }
  function getBendProp(fx) {
    var names = ["Bend", "ADBE CC Bend It-0001", "Amount"];
    var i, p;
    for (i = 0; i < names.length; i++) {
      try {
        p = fx.property(names[i]);
        if (p) return p;
      } catch (e0) {}
    }
    // fallback: first slider-like
    try {
      for (i = 1; i <= fx.numProperties; i++) {
        p = fx.property(i);
        flush("fx prop " + i + "=" + p.name + "/" + p.matchName);
      }
    } catch (e1) {}
    return fx.property(1);
  }
  try {
    flush("P02b START");
    var armItem = findFootage("arm_clean");
    if (!armItem) {
      flush("P02b FAIL no arm");
      return;
    }
    removeComp("I23_ARM_ARTICULATION");
    removeComp("I22_ARM_TRANSPARENCY_GRID");

    var fps = 24;
    var dur = 5;
    var pad = 480;
    var cw = armItem.width + pad * 2;
    var ch = armItem.height + pad * 2;

    var gridComp = app.project.items.addComp("I22_ARM_TRANSPARENCY_GRID", cw, ch, 1, 1, fps);
    gridComp.bgColor = [0.78, 0.78, 0.78];
    var gl = gridComp.layers.add(armItem);
    gl.property("Position").setValue([cw / 2, ch / 2]);
    flush("P02b grid comp");

    var armComp = app.project.items.addComp("I23_ARM_ARTICULATION", cw, ch, 1, dur, fps);
    armComp.bgColor = [48 / 255, 46 / 255, 42 / 255];
    var layer = armComp.layers.add(armItem);
    layer.name = "arm_continuous";
    var shX = armItem.width / 2;
    var shY = Math.max(40, armItem.height * 0.08);
    layer.property("Anchor Point").setValue([shX, shY]);
    layer.property("Position").setValue([cw / 2, ch * 0.18]);

    var parade = layer.property("ADBE Effect Parade");
    var elbowFX = parade.addProperty("CC Bend It");
    elbowFX.name = "ELBOW_Bend";
    var wristFX = parade.addProperty("CC Bend It");
    wristFX.name = "WRIST_Bend";
    flush("P02b effects added");

    // Probe & set Start/End by index if named props fail
    function setSE(fx, y0, y1, label) {
      var ok = false;
      try {
        fx.property("Start").setValue([armItem.width / 2, y0]);
        fx.property("End").setValue([armItem.width / 2, y1]);
        ok = true;
      } catch (eA) {
        flush(label + " named SE fail: " + eA.toString());
      }
      if (!ok) {
        try {
          // Typical CC Bend It: 1=Bend, 2=Start, 3=End (varies)
          for (var i = 1; i <= fx.numProperties; i++) {
            flush(label + " #" + i + " " + fx.property(i).name + " " + fx.property(i).matchName);
          }
          fx.property(2).setValue([armItem.width / 2, y0]);
          fx.property(3).setValue([armItem.width / 2, y1]);
          ok = true;
        } catch (eB) {
          flush(label + " index SE fail: " + eB.toString());
        }
      }
      return ok;
    }
    var elbowY = armItem.height * 0.42;
    var wristY = armItem.height * 0.72;
    setSE(elbowFX, elbowY - 50, elbowY + 70, "elbow");
    setSE(wristFX, wristY - 35, wristY + 55, "wrist");

    var rot = layer.property("ADBE Transform Group").property("ADBE Rotate Z");
    if (!rot) rot = layer.property("Rotation");
    var eBend = getBendProp(elbowFX);
    var wBend = getBendProp(wristFX);
    flush("P02b rot=" + (rot ? rot.matchName : "null") + " eBend=" + (eBend ? eBend.name : "null") + " wBend=" + (wBend ? wBend.name : "null"));

    function k(prop, t, v, label) {
      try {
        prop.setValueAtTime(t, v);
      } catch (e) {
        flush("key fail " + label + " t=" + t + " " + e.toString());
        throw e;
      }
    }

    k(rot, 0.0, 0, "rot");
    k(eBend, 0.0, 0, "e");
    k(wBend, 0.0, 0, "w");
    k(rot, 0.8, -28, "rot");
    k(eBend, 0.8, 0, "e");
    k(wBend, 0.8, 0, "w");
    k(rot, 1.6, 22, "rot");
    k(eBend, 1.6, 0, "e");
    k(wBend, 1.6, 0, "w");
    k(rot, 2.2, 0, "rot");
    k(eBend, 2.2, -28, "e");
    k(wBend, 2.2, 0, "w");
    k(rot, 2.8, 0, "rot");
    k(eBend, 2.8, -52, "e");
    k(wBend, 2.8, 0, "w");
    k(rot, 3.4, 0, "rot");
    k(eBend, 3.4, -78, "e");
    k(wBend, 3.4, 0, "w");
    k(rot, 4.0, -6, "rot");
    k(eBend, 4.0, -35, "e");
    k(wBend, 4.0, -40, "w");
    k(rot, 4.8, 0, "rot");
    k(eBend, 4.8, 0, "e");
    k(wBend, 4.8, 0, "w");
    flush("P02b keys OK");

    try {
      armComp.markerProperty.setValueAtTime(0.0, new MarkerValue("NEUTRAL"));
      armComp.markerProperty.setValueAtTime(0.8, new MarkerValue("SHOULDER_FWD"));
      armComp.markerProperty.setValueAtTime(1.6, new MarkerValue("SHOULDER_BACK"));
      armComp.markerProperty.setValueAtTime(2.2, new MarkerValue("ELBOW_30"));
      armComp.markerProperty.setValueAtTime(2.8, new MarkerValue("ELBOW_60"));
      armComp.markerProperty.setValueAtTime(3.4, new MarkerValue("ELBOW_90"));
      armComp.markerProperty.setValueAtTime(4.0, new MarkerValue("WRIST"));
      flush("P02b markers OK");
    } catch (eM) {
      flush("P02b markers skip: " + eM.toString());
    }

    armComp.openInViewer();
    armComp.time = 3.4;
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
    flush("P02b PASS");
  } catch (e) {
    flush("P02b FAIL " + e.toString());
  }
})();
