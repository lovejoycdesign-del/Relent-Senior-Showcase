// Build the kinetic opening and Shots 01-05. Saves a new project only.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var assetDir = batchRoot.fsName + "/assets";
  var logFile = new File(aeFolder.fsName + "/prod_log.txt");
  var exportDir = new Folder(aeFolder.fsName + "/export");
  if (!aeFolder.exists) aeFolder.create();
  if (!exportDir.exists) exportDir.create();

  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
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
  function addText(comp, content, size, y, name, italic) {
    var layer = comp.layers.addText(content);
    layer.name = name;
    var doc = layer.property("Source Text").value;
    doc.fontSize = size;
    doc.fillColor = [232 / 255, 221 / 255, 197 / 255];
    doc.applyFill = true;
    doc.justification = ParagraphJustification.CENTER_JUSTIFY;
    try { doc.font = italic ? "LibreBodoni-BoldItalic" : "Century"; } catch (eFont) {}
    layer.property("Source Text").setValue(doc);
    layer.property("Position").setValue([960, y]);
    return layer;
  }
  function fadeIn(layer, t0, t1) {
    var op = layer.property("Opacity");
    op.setValueAtTime(t0, 0);
    op.setValueAtTime(t1, 100);
  }
  function pushIn(layer, dur, fromScale, toScale) {
    var sc = layer.property("Scale");
    sc.setValueAtTime(0, [fromScale, fromScale]);
    sc.setValueAtTime(dur, [toScale, toScale]);
  }

  try {
    flush("B1 START");
    app.beginSuppressDialogs();
    if (app.project) app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
    app.newProject();

    var opening = app.project.items.addComp("OPENING_KINETIC", 1920, 1080, 1, 12, 24);
    opening.bgColor = [8 / 255, 8 / 255, 8 / 255];
    var title = addText(opening, "RELENT", 168, 250, "TITLE_RELENT", false);
    fadeIn(title, 0.4, 1.6);
    title.property("Position").setValueAtTime(0.4, [960, 290]);
    title.property("Position").setValueAtTime(1.6, [960, 230]);

    var century = addText(opening, "CENTURY", 36, 310, "TITLE_CENTURY", false);
    fadeIn(century, 1.8, 2.6);

    var sky = addPlate(opening, assetDir + "/opening-window.png", "SKYLINE_WINDOW");
    sky.property("Scale").setValue([72, 72]);
    sky.property("Position").setValue([960, 560]);
    fadeIn(sky, 2.8, 4.2);
    sky.property("Position").setValueAtTime(2.8, [960, 620]);
    sky.property("Position").setValueAtTime(4.2, [960, 545]);

    var prayer = addText(
      opening,
      "\u201CGod, grant me the serenity to accept the things I cannot change,\rcourage to change the things I can, and wisdom to know the difference.\u201D",
      30,
      900,
      "SERENITY_PRAYER",
      true
    );
    fadeIn(prayer, 5.0, 6.4);

    var shot1 = app.project.items.addComp("SHOT01_DREAM", 1920, 1080, 1, 8, 24);
    var p1 = addPlate(shot1, assetDir + "/shot01-plate.png", "PLATE");
    pushIn(p1, 8, 100, 106);
    p1.property("Position").setValueAtTime(0, [960, 540]);
    p1.property("Position").setValueAtTime(8, [940, 528]);
    var glow1 = shot1.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "WINDOW_BREATH", 1920, 1080, 1);
    glow1.property("Opacity").setValueAtTime(0, 0);
    glow1.property("Opacity").setValueAtTime(2, 6);
    glow1.property("Opacity").setValueAtTime(4, 0);
    glow1.property("Opacity").setValueAtTime(6, 7);
    glow1.property("Opacity").setValueAtTime(8, 0);
    glow1.moveBefore(p1);

    var shot2 = app.project.items.addComp("SHOT02_REALIZATION", 1920, 1080, 1, 7, 24);
    var p2 = addPlate(shot2, assetDir + "/shot02-plate.png", "PLATE");
    pushIn(p2, 7, 102, 108);
    p2.property("Rotation").setValueAtTime(0, -0.4);
    p2.property("Rotation").setValueAtTime(7, 0.3);

    var shot3 = app.project.items.addComp("SHOT03_FINANCIAL", 1920, 1080, 1, 5, 24);
    var p3 = addPlate(shot3, assetDir + "/shot03-plate.png", "PLATE");
    p3.property("Position").setValueAtTime(0, [960, 700]);
    p3.property("Position").setValueAtTime(1.4, [960, 540]);
    p3.property("Scale").setValueAtTime(0, [108, 108]);
    p3.property("Scale").setValueAtTime(5, [100, 100]);

    var shot4 = app.project.items.addComp("SHOT04_REFLECTION", 1920, 1080, 1, 7, 24);
    var p4 = addPlate(shot4, assetDir + "/shot04-plate.png", "PLATE");
    pushIn(p4, 7, 100, 105);
    var light = shot4.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "WINDOW_SWEEP", 420, 1080, 1);
    light.property("Opacity").setValue(10);
    light.property("Position").setValueAtTime(0, [180, 540]);
    light.property("Position").setValueAtTime(7, [520, 540]);
    light.moveBefore(p4);

    var shot5 = app.project.items.addComp("SHOT05_HEADING_OUT", 1920, 1080, 1, 6, 24);
    var p5 = addPlate(shot5, assetDir + "/shot05-plate.png", "PLATE");
    pushIn(p5, 6, 100, 112);
    p5.property("Position").setValueAtTime(0, [960, 560]);
    p5.property("Position").setValueAtTime(6, [960, 500]);

    var preview = app.project.items.addComp("BATCH01_OPENING_SHOTS_01_05", 1920, 1080, 1, 45, 24);
    preview.bgColor = [8 / 255, 8 / 255, 8 / 255];
    var sequence = [
      [shot5, 39, 6],
      [shot4, 32, 7],
      [shot3, 27, 5],
      [shot2, 20, 7],
      [shot1, 12, 8],
      [opening, 0, 12]
    ];
    for (var s = 0; s < sequence.length; s++) {
      var layer = preview.layers.add(sequence[s][0]);
      layer.startTime = sequence[s][1];
      layer.inPoint = sequence[s][1];
      layer.outPoint = sequence[s][1] + sequence[s][2];
    }

    var outProj = new File(aeFolder.fsName + "/RELENT_Batch01.aep");
    app.project.save(outProj);
    flush("B1 saved " + outProj.fsName);

    function renderComp(comp, filename, dur) {
      while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
      var item = app.project.renderQueue.items.add(comp);
      item.timeSpanStart = 0;
      item.timeSpanDuration = dur;
      try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("B1 template " + e1.toString()); }
      var out = new File(exportDir.fsName + "/" + filename);
      if (out.exists) out.remove();
      item.outputModule(1).file = out;
      app.project.renderQueue.render();
      flush("B1 rendered " + filename + " exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    }

    renderComp(preview, "batch01_preview_.avi", 45);
    app.project.save(outProj);
    flush("B1 DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("B1 FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
