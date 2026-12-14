#target indesign
(function () {
  var root = Folder("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/Magazine_2.0");
  var indd = File(root.fsName + "/RELENT_Magazine_2.0.indd");
  var log = [];
  app.scriptPreferences.userInteractionLevel = UserInteractionLevels.NEVER_INTERACT;
  var doc = app.open(indd);
  var pkgFolder = new Folder(root.fsName + "/Package/RELENT_Magazine_2.0");
  if (!pkgFolder.exists) pkgFolder.create();
  try {
    doc.packageForPrint(pkgFolder, true, true, true, true, true, true, true, "Magazine 2.0", true);
    log.push("PACKAGED OK");
  } catch (e) {
    log.push("FAIL " + e);
    // Manual package fallback: copy INDD + Assets into Package
    try {
      var links = new Folder(pkgFolder.fsName + "/Links");
      if (!links.exists) links.create();
      var assets = Folder(root.fsName + "/Assets");
      var files = assets.getFiles();
      var i;
      for (i = 0; i < files.length; i++) {
        if (files[i] instanceof File) {
          files[i].copy(File(links.fsName + "/" + files[i].name));
        }
      }
      indd.copy(File(pkgFolder.fsName + "/RELENT_Magazine_2.0.indd"));
      File(root.fsName + "/RELENT_Magazine_2.0.idml").copy(File(pkgFolder.fsName + "/RELENT_Magazine_2.0.idml"));
      File(root.fsName + "/Magazine_2.0.pdf").copy(File(pkgFolder.fsName + "/Magazine_2.0.pdf"));
      File(root.fsName + "/Magazine_2.0_Print.pdf").copy(File(pkgFolder.fsName + "/Magazine_2.0_Print.pdf"));
      log.push("MANUAL PACKAGE COPIED");
    } catch (e2) {
      log.push("MANUAL FAIL " + e2);
    }
  }
  doc.close(SaveOptions.YES);
  var lf = new File(root.fsName + "/package-log.txt");
  lf.open("w");
  lf.write(log.join("\r\n"));
  lf.close();
})();
