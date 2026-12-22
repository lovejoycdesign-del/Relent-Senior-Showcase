// Add Shot 09 to the saved Batch 2 project. Feet stay planted.
// Rear leg, front leg, torso, arms, and carton rise together.
(function () {
  var aeFolder = File($.fileName).parent;
  var layered = aeFolder.parent.fsName + "/assets/layered_v2";
  var logFile = new File(aeFolder.fsName + "/shot09_log.txt");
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
  function pin(layer, ax, ay) {
    layer.property("Anchor Point").setValue([ax, ay]);
    layer.property("Position").setValue([ax, ay]);
    return layer;
  }
  function keys(prop, pairs) {
    for (var i = 0; i < pairs.length; i++) prop.setValueAtTime(pairs[i][0], pairs[i][1]);
  }
  function findComp(name) {
    for (var i = 1; i <= app.project.numItems; i++) {
      var it = app.project.item(i);
      if (it instanceof CompItem && it.name === name) return it;
    }
    return null;
  }
  try {
    if (logFile.exists) logFile.remove();
    flush("SHOT09 START " + app.version);
    var proj = new File(aeFolder.fsName + "/RELENT_Batch02.aep");
    if (!app.project || !app.project.file || app.project.file.fsName !== proj.fsName) {
      app.open(proj);
    }
    flush("project " + app.project.file.fsName + " items " + app.project.numItems);
    var existing = findComp("SHOT09_THE_GRIND");
    if (existing) existing.remove();

    var comp = app.project.items.addComp("SHOT09_THE_GRIND", 1920, 1080, 1, 6, 24);
    comp.bgColor = [8 / 255, 8 / 255, 8 / 255];
    addArt(comp, layered + "/shot09-bg.png", "BG");
    addArt(comp, layered + "/shot09-part-feet.png", "FEET");

    var rear = pin(addArt(comp, layered + "/shot09-part-leg-rear.png", "LEG_REAR"), 700, 700);
    var front = pin(addArt(comp, layered + "/shot09-part-leg-front.png", "LEG_FRONT"), 980, 710);
    var torso = pin(addArt(comp, layered + "/shot09-part-torso.png", "TORSO"), 860, 680);
    var arms = pin(addArt(comp, layered + "/shot09-part-arms.png", "ARMS"), 1040, 400);
    var box = pin(addArt(comp, layered + "/shot09-box.png", "BOX"), 1180, 700);
    arms.parent = torso;
    box.parent = arms;

    // Start lower than the plate, rise through the plate pose, then settle the carton up.
    keys(rear.property("Rotation"), [[0.0, 7], [2.4, 2], [4.6, 0], [6.0, 0]]);
    keys(front.property("Rotation"), [[0.0, -6], [2.4, -2], [4.6, 0], [6.0, 0]]);
    keys(torso.property("Position"), [[0.0, [860, 704]], [2.4, [860, 690]], [4.6, [860, 668]], [6.0, [860, 664]]]);
    keys(torso.property("Rotation"), [[0.0, 4], [2.4, 1.5], [4.6, 0], [6.0, -0.6]]);
    keys(arms.property("Rotation"), [[0.0, 5], [2.4, 2], [4.6, 0], [6.0, -1]]);

    app.project.save(proj);
    flush("saved " + proj.length);
    flush("SHOT09 DONE");
  } catch (e) {
    flush("SHOT09 FAIL " + e.toString());
  }
})();
