// Diagnostic: stack all cutouts at identical transform, NO parenting, NO anchor moves.
(function () {
  var scriptFile = File($.fileName);
  var shotRoot = scriptFile.parent.parent;
  var charFolder = new Folder(shotRoot.fsName + "/layers/character");

  function importFootage(file) {
    if (!file.exists) return null;
    var io = new ImportOptions(file);
    if (!io.canImportAs(ImportAsType.FOOTAGE)) return null;
    io.importAs = ImportAsType.FOOTAGE;
    return app.project.importFile(io);
  }

  app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
  app.newProject();

  var CW = 180, CH = 690;
  var comp = app.project.items.addComp("STACK_ONLY", CW, CH, 1, 1, 24);
  comp.bgColor = [0, 0, 0];

  var order = [
    "thigh-far", "shin-far", "foot-far",
    "thigh-near", "shin-near", "foot-near",
    "torso", "arm-upper", "arm-lower", "hand", "head"
  ];
  var i;
  for (i = 0; i < order.length; i++) {
    var item = importFootage(new File(charFolder.fsName + "/" + order[i] + ".png"));
    if (!item) continue;
    var lyr = comp.layers.add(item);
    lyr.name = order[i];
    // Use AE defaults — do not touch Anchor/Position/Scale
  }

  var proof = app.project.items.addComp("STACK_PROOF", 960, 1080, 1, 1, 24);
  proof.bgColor = [232 / 255, 221 / 255, 197 / 255];
  var L = proof.layers.add(comp);
  L.property("Scale").setValue([140, 140]);
  L.property("Position").setValue([480, 540]);

  var projFile = new File(shotRoot.fsName + "/ae/STACK_ONLY_TEST.aep");
  app.project.save(projFile);
  var logFile = new File(shotRoot.fsName + "/ae/stack_test.log");
  logFile.open("w");
  logFile.write("stack-only saved\n");
  logFile.close();
})();
