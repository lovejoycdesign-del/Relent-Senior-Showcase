// RELENT Batch 2 — Shots 07–12 warehouse physical action.
// Interactive After Effects only. Saves RELENT_Batch02.aep and renders preview AVI.
(function () {
  var aeFolder = File($.fileName).parent;
  var batchRoot = aeFolder.parent;
  var layered = batchRoot.fsName + "/assets/layered";
  var titles = layered + "/titles";
  var logFile = new File(aeFolder.fsName + "/prod_log.txt");
  var exportDir = new Folder(aeFolder.fsName + "/export");
  if (!exportDir.exists) exportDir.create();

  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
  }
  function importFootage(path) {
    var file = new File(path);
    if (!file.exists) throw new Error("missing " + path);
    var io = new ImportOptions(file);
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }
  function addArt(comp, path, name) {
    var layer = comp.layers.add(importFootage(path));
    layer.name = name;
    var src = layer.source;
    layer.property("Anchor Point").setValue([src.width / 2, src.height / 2]);
    layer.property("Position").setValue([960, 540]);
    return layer;
  }
  function easeProp(prop) {
    var dims = 1;
    try { dims = prop.value.length; } catch (eDim) { dims = 1; }
    for (var k = 1; k <= prop.numKeys; k++) {
      prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
      var incoming = [];
      var outgoing = [];
      for (var d = 0; d < dims; d++) {
        incoming.push(new KeyframeEase(0, 62));
        outgoing.push(new KeyframeEase(0, 62));
      }
      try { prop.setTemporalEaseAtKey(k, incoming, outgoing); } catch (eEase) {}
    }
  }
  function holdProp(prop) {
    for (var k = 1; k <= prop.numKeys; k++) {
      prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
    }
  }
  function keys(prop, pairs) {
    for (var i = 0; i < pairs.length; i++) prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    easeProp(prop);
  }
  function titleCard(comp, path, dur) {
    var t = addArt(comp, path, "TITLE");
    var op = t.property("Opacity");
    op.setValueAtTime(0.0, 0);
    op.setValueAtTime(0.25, 100);
    op.setValueAtTime(Math.max(0.9, dur - 0.55), 100);
    op.setValueAtTime(Math.max(1.15, dur - 0.2), 0);
    holdProp(op);
    return t;
  }

  try {
    if (logFile.exists) logFile.remove();
    flush("B2 START");
    app.beginSuppressDialogs();
    if (app.project) {
      try {
        app.project.save(new File(aeFolder.fsName + "/RELENT_open_recovery_before_batch02.aep"));
      } catch (eSave) {}
    }
    app.newProject();

    // ---------- Shot 07 The Warehouse (6s) — dock arrival walk ----------
    var shot07 = app.project.items.addComp("SHOT07_WAREHOUSE", 1920, 1080, 1, 6, 24);
    shot07.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot07, layered + "/shot07-bg.png", "BG");
    var fig07 = addArt(shot07, layered + "/shot07-figure.png", "FIGURE");
    fig07.property("Anchor Point").setValue([777, 1002]);
    fig07.property("Position").setValue([777, 1002]);
    keys(fig07.property("Position"), [
      [0.0, [720, 1002]],
      [1.0, [742, 996]],
      [2.0, [764, 1002]],
      [3.0, [786, 995]],
      [4.2, [808, 1001]],
      [5.2, [822, 997]],
      [6.0, [830, 1000]]
    ]);
    keys(fig07.property("Rotation"), [
      [0.0, -1.2],
      [1.0, 1.0],
      [2.0, -0.8],
      [3.0, 1.1],
      [4.2, -0.6],
      [5.2, 0.5],
      [6.0, 0.2]
    ]);
    titleCard(shot07, titles + "/title-07.png", 6);

    // ---------- Shot 08 Hard Work (5s) — forearm + package placement ----------
    var shot08 = app.project.items.addComp("SHOT08_HARD_WORK", 1920, 1080, 1, 5, 24);
    shot08.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot08, layered + "/shot08-bg.png", "BG");
    var fig08 = addArt(shot08, layered + "/shot08-figure.png", "FIGURE");
    keys(fig08.property("Position"), [
      [0.0, [960, 548]],
      [1.2, [958, 552]],
      [2.6, [962, 546]],
      [4.0, [960, 550]],
      [5.0, [960, 548]]
    ]);
    keys(fig08.property("Rotation"), [
      [0.0, 0],
      [1.4, 1.4],
      [2.8, -0.6],
      [5.0, 0.3]
    ]);
    var arm08 = addArt(shot08, layered + "/shot08-forearm.png", "FOREARM");
    arm08.property("Anchor Point").setValue([1054, 296]);
    arm08.property("Position").setValue([1054, 296]);
    keys(arm08.property("Rotation"), [
      [0.0, 8],
      [0.9, 2],
      [1.8, -6],
      [2.8, -10],
      [3.6, -4],
      [5.0, -2]
    ]);
    var box08 = addArt(shot08, layered + "/shot08-box.png", "BOX");
    keys(box08.property("Position"), [
      [0.0, [960, 548]],
      [0.9, [968, 540]],
      [1.8, [986, 528]],
      [2.8, [1004, 518]],
      [3.8, [1012, 514]],
      [5.0, [1014, 512]]
    ]);
    keys(box08.property("Rotation"), [
      [0.0, -2],
      [1.8, 1.5],
      [2.8, 3.5],
      [5.0, 2]
    ]);
    titleCard(shot08, titles + "/title-08.png", 5);

    // ---------- Shot 09 The Grind (6s) — connected lift ----------
    var shot09 = app.project.items.addComp("SHOT09_GRIND", 1920, 1080, 1, 6, 24);
    shot09.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot09, layered + "/shot09-bg.png", "BG");
    var fig09 = addArt(shot09, layered + "/shot09-figure.png", "FIGURE");
    fig09.property("Anchor Point").setValue([906, 1053]);
    fig09.property("Position").setValue([906, 1053]);
    keys(fig09.property("Position"), [
      [0.0, [906, 1068]],
      [1.2, [906, 1062]],
      [2.4, [908, 1040]],
      [3.6, [910, 1024]],
      [4.8, [912, 1028]],
      [6.0, [912, 1030]]
    ]);
    keys(fig09.property("Scale"), [
      [0.0, [100, 96]],
      [1.2, [100, 97]],
      [2.4, [100, 101]],
      [3.6, [100, 103]],
      [4.8, [100, 101]],
      [6.0, [100, 100]]
    ]);
    keys(fig09.property("Rotation"), [
      [0.0, 4],
      [1.2, 3],
      [2.4, 0.5],
      [3.6, -1.2],
      [6.0, -0.4]
    ]);
    var box09 = addArt(shot09, layered + "/shot09-box.png", "BOX");
    box09.property("Anchor Point").setValue([1267, 900]);
    box09.property("Position").setValue([1267, 900]);
    keys(box09.property("Position"), [
      [0.0, [1267, 930]],
      [1.2, [1268, 918]],
      [2.4, [1272, 860]],
      [3.6, [1276, 812]],
      [4.8, [1278, 820]],
      [6.0, [1278, 824]]
    ]);
    keys(box09.property("Rotation"), [
      [0.0, 6],
      [1.2, 4],
      [2.4, 1],
      [3.6, -2],
      [6.0, -1]
    ]);
    titleCard(shot09, titles + "/title-09.png", 6);

    // ---------- Shot 10 Scanning (5s) — scanner raise + carton settle ----------
    var shot10 = app.project.items.addComp("SHOT10_SCANNING", 1920, 1080, 1, 5, 24);
    shot10.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot10, layered + "/shot10-bg.png", "BG");
    var fig10 = addArt(shot10, layered + "/shot10-figure.png", "FIGURE");
    keys(fig10.property("Position"), [
      [0.0, [960, 544]],
      [1.4, [958, 548]],
      [2.8, [962, 542]],
      [5.0, [960, 544]]
    ]);
    var box10 = addArt(shot10, layered + "/shot10-box.png", "BOX");
    keys(box10.property("Position"), [
      [0.0, [960, 536]],
      [1.6, [962, 528]],
      [2.4, [964, 522]],
      [3.4, [964, 526]],
      [5.0, [964, 524]]
    ]);
    var scan10 = addArt(shot10, layered + "/shot10-scanner.png", "SCANNER");
    scan10.property("Anchor Point").setValue([995, 720]);
    scan10.property("Position").setValue([995, 720]);
    keys(scan10.property("Rotation"), [
      [0.0, 12],
      [0.8, 4],
      [1.4, -2],
      [1.7, -2],
      [2.2, 10],
      [3.0, 0],
      [3.4, -3],
      [5.0, 2]
    ]);
    keys(scan10.property("Position"), [
      [0.0, [995, 730]],
      [1.4, [1000, 700]],
      [1.7, [1002, 696]],
      [2.2, [996, 724]],
      [3.2, [1000, 702]],
      [5.0, [998, 708]]
    ]);
    titleCard(shot10, titles + "/title-10.png", 5);

    // ---------- Shot 11 Exhaustion (6s) — head/hand settle ----------
    var shot11 = app.project.items.addComp("SHOT11_EXHAUSTION", 1920, 1080, 1, 6, 24);
    shot11.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot11, layered + "/shot11-bg.png", "BG");
    var fig11 = addArt(shot11, layered + "/shot11-figure.png", "FIGURE");
    keys(fig11.property("Position"), [
      [0.0, [960, 548]],
      [2.0, [960, 552]],
      [4.0, [960, 550]],
      [6.0, [960, 551]]
    ]);
    keys(fig11.property("Scale"), [
      [0.0, [100, 100]],
      [3.0, [101.2, 101.2]],
      [6.0, [102.0, 102.0]]
    ]);
    var head11 = addArt(shot11, layered + "/shot11-headhand.png", "HEAD_HAND");
    head11.property("Anchor Point").setValue([998, 420]);
    head11.property("Position").setValue([998, 420]);
    keys(head11.property("Position"), [
      [0.0, [998, 412]],
      [1.5, [1000, 424]],
      [3.2, [999, 432]],
      [4.8, [998, 436]],
      [6.0, [998, 438]]
    ]);
    keys(head11.property("Rotation"), [
      [0.0, -1.5],
      [2.0, 0.8],
      [4.0, 2.2],
      [6.0, 2.6]
    ]);
    titleCard(shot11, titles + "/title-11.png", 6);

    // ---------- Shot 12 End of Shift (5s) — bay exit walk ----------
    var shot12 = app.project.items.addComp("SHOT12_END_OF_SHIFT", 1920, 1080, 1, 5, 24);
    shot12.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(shot12, layered + "/shot12-bg.png", "BG");
    var fig12 = addArt(shot12, layered + "/shot12-figure.png", "FIGURE");
    fig12.property("Anchor Point").setValue([560, 1040]);
    fig12.property("Position").setValue([560, 1040]);
    keys(fig12.property("Position"), [
      [0.0, [520, 1040]],
      [1.0, [548, 1032]],
      [2.0, [580, 1040]],
      [3.0, [614, 1031]],
      [4.0, [648, 1038]],
      [5.0, [676, 1034]]
    ]);
    keys(fig12.property("Rotation"), [
      [0.0, -0.8],
      [1.0, 0.9],
      [2.0, -0.7],
      [3.0, 1.0],
      [4.0, -0.5],
      [5.0, 0.3]
    ]);
    titleCard(shot12, titles + "/title-12.png", 5);

    // ---------- Master sequence ----------
    var total = 6 + 5 + 6 + 5 + 6 + 5; // 33s
    var preview = app.project.items.addComp("BATCH02_SHOTS_07_12", 1920, 1080, 1, total, 24);
    preview.bgColor = [8 / 255, 8 / 255, 8 / 255];
    var sequence = [
      [shot07, 0, 6],
      [shot08, 6, 5],
      [shot09, 11, 6],
      [shot10, 17, 5],
      [shot11, 22, 6],
      [shot12, 28, 5]
    ];
    for (var s = 0; s < sequence.length; s++) {
      var seqLayer = preview.layers.add(sequence[s][0]);
      seqLayer.startTime = sequence[s][1];
      seqLayer.inPoint = sequence[s][1];
      seqLayer.outPoint = sequence[s][1] + sequence[s][2];
    }

    var outProj = new File(aeFolder.fsName + "/RELENT_Batch02.aep");
    app.project.save(outProj);
    flush("B2 saved " + outProj.fsName);

    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(preview);
    item.timeSpanStart = 0;
    item.timeSpanDuration = total;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("B2 template " + e1.toString()); }
    var out = new File(exportDir.fsName + "/batch02_preview.avi");
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    app.project.renderQueue.render();
    flush("B2 rendered exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    app.project.save(outProj);
    flush("B2 DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("B2 FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
