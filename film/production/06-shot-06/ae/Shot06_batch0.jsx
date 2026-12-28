// Batch 0: revise Shot 06 without overwriting the approved integrated project or the v22 rig.
(function () {
  var aeFolder = File($.fileName).parent;
  var shotRoot = aeFolder.parent;
  var prodRoot = shotRoot.parent;
  var logFile = new File(aeFolder.fsName + "/FULLBODY_walk_interactive/prod_log.txt");
  var exportDir = new Folder(aeFolder.fsName + "/FULLBODY_walk_interactive/export/batch0");
  if (!exportDir.exists) exportDir.create();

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
  function importFootage(path) {
    var io = new ImportOptions(new File(path));
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }
  function addPlate(comp, path, name) {
    var layer = comp.layers.add(importFootage(path));
    layer.name = name;
    layer.property("Position").setValue([960, 540]);
    return layer;
  }

  try {
    flush("B0 START");
    app.beginSuppressDialogs();
    if (app.project) {
      var openPath = app.project.file ? app.project.file.fsName : "";
      if (openPath.indexOf("RELENT_Shot06_Integrated.aep") !== -1) {
        app.project.save();
      }
      app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
    }
    app.newProject();

    var walkFile = new File(aeFolder.fsName + "/FULLBODY_walk_interactive/RELENT_FULLBODY_Walk_Rig_v22_AE2027.aep");
    var pio = new ImportOptions(walkFile);
    pio.importAs = ImportAsType.PROJECT;
    app.project.importFile(pio);
    var walk = findComp("FULLBODY_RIG_WALK");
    if (!walk) {
      flush("B0 FAIL walk comp");
      app.endSuppressDialogs(false);
      return;
    }
    walk.duration = 6;
    walk.frameRate = 24;

    var shot = app.project.items.addComp("SHOT06_CORKTREE_BATCH0", 1920, 1080, 1, 6, 24);
    shot.bgColor = [232 / 255, 221 / 255, 197 / 255];

    addPlate(shot, shotRoot.fsName + "/approved/shot-06-env-clean-APPROVED.png", "ENV_CORKTREE_B3");
    var glow = addPlate(shot, shotRoot.fsName + "/layers/batch0/env-window-glow.png", "ENV_WINDOW_GLOW");
    glow.property("Opacity").setValue(0);
    var glowOp = glow.property("Opacity");
    glowOp.setValueAtTime(0, 8);
    glowOp.setValueAtTime(1.5, 22);
    glowOp.setValueAtTime(3.0, 10);
    glowOp.setValueAtTime(4.5, 24);
    glowOp.setValueAtTime(6.0, 12);

    addPlate(shot, shotRoot.fsName + "/layers/batch0/env-storefront.png", "ENV_STOREFRONT");
    addPlate(shot, shotRoot.fsName + "/layers/batch0/env-cars.png", "ENV_CARS");
    var peds = addPlate(shot, shotRoot.fsName + "/layers/batch0/env-pedestrians.png", "ENV_PEDESTRIANS");
    peds.property("Position").setValueAtTime(0, [960, 540]);
    peds.property("Position").setValueAtTime(6, [978, 540]);

    addPlate(shot, shotRoot.fsName + "/layers/batch0/env-traffic-housing.png", "ENV_TRAFFIC");
    var red = addPlate(shot, shotRoot.fsName + "/layers/batch0/env-traffic-red.png", "ENV_TRAFFIC_RED");
    var go = addPlate(shot, shotRoot.fsName + "/layers/batch0/env-traffic-go.png", "ENV_TRAFFIC_GO");
    red.property("Opacity").setValueAtTime(0, 100);
    red.property("Opacity").setValueAtTime(3.4, 100);
    red.property("Opacity").setValueAtTime(3.5, 0);
    go.property("Opacity").setValueAtTime(0, 0);
    go.property("Opacity").setValueAtTime(3.4, 0);
    go.property("Opacity").setValueAtTime(3.5, 100);

    var shadow = shot.layers.addSolid([8 / 255, 8 / 255, 8 / 255], "CONTACT_SHADOW", 230, 30, 1);
    shadow.property("Opacity").setValue(30);
    var shMask = shadow.Masks.addProperty("Mask");
    var shShape = new Shape();
    shShape.vertices = [[16, 15], [115, 5], [214, 15], [115, 25]];
    shShape.inTangents = [[0, 0], [34, 0], [0, 0], [-34, 0]];
    shShape.outTangents = [[0, 0], [-34, 0], [0, 0], [34, 0]];
    shShape.closed = true;
    shMask.property("Mask Path").setValue(shShape);
    shMask.property("Mask Feather").setValue([16, 8]);

    var charL = shot.layers.add(walk);
    charL.name = "CHAR_FULLBODY_v22";
    var scale = 74;
    charL.property("Scale").setValue([scale, scale]);
    charL.property("Anchor Point").setValue([432, 576]);

    // Previous lock: scale 87, y 541, feet near 1002. Keep the feet on the same street line.
    var footOffset = (1002 - 541) / 0.87;
    var posY = 992 - footOffset * (scale / 100);
    var startX = 500;
    var cycleAdvance = Math.round(162 * (scale / 87));
    function offsetAt(frame) {
      var cycle = Math.floor(frame / 24);
      var f = frame % 24;
      var base = cycle * cycleAdvance;
      if (f <= 12) return base;
      var t = (f - 12) / 11;
      if (t > 1) t = 1;
      return base + cycleAdvance * t;
    }
    var charPos = charL.property("Position");
    var shPos = shadow.property("Position");
    for (var fr = 0; fr <= 144; fr++) {
      var x = startX + offsetAt(fr);
      charPos.setValueAtTime(fr / 24, [x, posY]);
      shPos.setValueAtTime(fr / 24, [x + 28, 996]);
    }
    for (var k = 1; k <= charPos.numKeys; k++) {
      charPos.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      shPos.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    }
    shadow.moveAfter(charL);
    flush("B0 scale " + scale + " y " + posY + " startX " + startX + " advance " + cycleAdvance);

    var outProj = new File(aeFolder.fsName + "/RELENT_Shot06_Batch0.aep");
    app.project.save(outProj);
    flush("B0 saved " + outProj.fsName);

    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(shot);
    item.timeSpanStart = 0;
    item.timeSpanDuration = 6;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("B0 template " + e1.toString()); }
    var out = new File(exportDir.fsName + "/shot06_batch0_.avi");
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    app.project.renderQueue.render();
    flush("B0 rendered exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    app.project.save(outProj);
    flush("B0 DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("B0 FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
