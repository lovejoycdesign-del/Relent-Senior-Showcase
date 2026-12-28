// RELENT Shot 06 — import animation layers into After Effects
// File > Scripts > Run Script File…
// Creates a 1920x1080 / 24fps / 6s comp. ES3 only.

(function () {
  app.beginUndoGroup("RELENT Shot 06 Import");

  var folder = new Folder(File($.fileName).parent.parent.fsName + "/layers");
  var envFolder = new Folder(folder.fsName + "/environment");
  var charFolder = new Folder(folder.fsName + "/character");
  var proj = app.project;

  function importFile(file) {
    if (!file.exists) return null;
    var io = new ImportOptions(file);
    if (!io.canImportAs(ImportAsType.FOOTAGE)) return null;
    io.importAs = ImportAsType.FOOTAGE;
    return proj.importFile(io);
  }

  var comp = proj.items.addComp("RELENT_Shot06_CorktreeRd", 1920, 1080, 1, 6, 24);
  var envNames = [
    "00-env-clean.png",
    "01-sky-far.png",
    "02-mid-architecture.png",
    "04-ground.png",
    "05-ink-texture.png",
    "03-foreground.png"
  ];
  var i;
  for (i = 0; i < envNames.length; i++) {
    var item = importFile(new File(envFolder.fsName + "/" + envNames[i]));
    if (item) comp.layers.add(item);
  }

  var charNames = [
    "thigh-far.png", "shin-far.png", "foot-far.png",
    "thigh-near.png", "shin-near.png", "foot-near.png",
    "torso.png", "arm-upper.png", "arm-lower.png", "hand.png", "head.png"
  ];
  for (i = 0; i < charNames.length; i++) {
    var citem = importFile(new File(charFolder.fsName + "/" + charNames[i]));
    if (citem) comp.layers.add(citem);
  }

  app.endUndoGroup();
  alert("Shot 06 layers imported into RELENT_Shot06_CorktreeRd (6s / 24fps / 1920x1080). Parent limbs using joints.json.");
})();
