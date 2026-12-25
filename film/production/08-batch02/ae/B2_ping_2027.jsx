// Interactive After Effects 2027 ping. Writes a log and saves a tiny editable project.
(function () {
  var folder = File($.fileName).parent;
  var logFile = new File(folder.fsName + "/ae2027_ping_log.txt");
  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
  }
  try {
    if (logFile.exists) logFile.remove();
    flush("PING START");
    flush("version " + app.version);
    flush("project items before " + (app.project ? app.project.numItems : -1));
    app.beginSuppressDialogs();
    app.newProject();
    var comp = app.project.items.addComp("B2_AE_PING", 1920, 1080, 1, 1, 24);
    comp.bgColor = [8 / 255, 8 / 255, 8 / 255];
    var solid = comp.layers.addSolid([232 / 255, 221 / 255, 197 / 255], "CREAM_MARK", 240, 80, 1);
    solid.property("Position").setValue([960, 540]);
    solid.property("Opacity").setValueAtTime(0, 0);
    solid.property("Opacity").setValueAtTime(0.5, 100);
    var outProj = new File(folder.fsName + "/RELENT_Batch02_ae_ping.aep");
    app.project.save(outProj);
    flush("saved " + outProj.fsName + " exists " + outProj.exists + " bytes " + outProj.length);
    var exportDir = new Folder(folder.fsName + "/export");
    if (!exportDir.exists) exportDir.create();
    while (app.project.renderQueue.numItems > 0) app.project.renderQueue.item(1).remove();
    var item = app.project.renderQueue.items.add(comp);
    item.timeSpanStart = 0;
    item.timeSpanDuration = 0.5;
    try { item.outputModule(1).applyTemplate("Lossless"); } catch (e1) { flush("template " + e1.toString()); }
    var out = new File(exportDir.fsName + "/b2_ae_ping.avi");
    if (out.exists) out.remove();
    item.outputModule(1).file = out;
    flush("render start");
    app.project.renderQueue.render();
    flush("render exists " + out.exists + " bytes " + (out.exists ? out.length : 0));
    app.project.save(outProj);
    flush("PING DONE");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("PING FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
