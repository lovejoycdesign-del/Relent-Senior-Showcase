// I22–I24 P01 — new separate project + import clean limbs (interactive AE)
// Does NOT open CorktreeRd. Does NOT run Build_I22_I24_Puppet.jsx
(function () {
  var folder = File($.fileName).parent;
  var shot = folder.parent.parent; // 06-shot-06
  var logFile = new File(folder.fsName + "/prod_log.txt");
  function flush(msg) {
    logFile.open("a");
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
  }
  try {
    flush("P01 START");
    var cur = app.project.file ? app.project.file.fsName : "";
    if (/CorktreeRd|STACK_ONLY|RIG_v/i.test(cur)) {
      flush("P01 ABORT production project open: " + cur);
      return;
    }
    app.beginSuppressDialogs();
    try { app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); } catch (e0) {}
    app.newProject();
    flush("P01 newProject OK");

    var arm = new File(shot.fsName + "/layers/character_I22_I24/clean/arm_clean.png");
    var leg = new File(shot.fsName + "/layers/character_I22_I24/clean/leg_clean.png");
    if (!arm.exists || !leg.exists) {
      flush("P01 FAIL missing clean assets");
      app.endSuppressDialogs(false);
      return;
    }
    function imp(f) {
      var io = new ImportOptions(f);
      io.importAs = ImportAsType.FOOTAGE;
      return app.project.importFile(io);
    }
    var armItem = imp(arm);
    var legItem = imp(leg);
    flush("P01 imported arm " + armItem.width + "x" + armItem.height + " leg " + legItem.width + "x" + legItem.height);

    var out = new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep");
    app.project.save(out);
    flush("P01 saved " + out.fsName);
    flush("P01 PASS");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("P01 FAIL " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
})();
