// RELENT Recovery 2.2 — create/save scratch AEP only (never CorktreeRd)
(function () {
  var scriptFile = File($.fileName);
  var folder = scriptFile.parent;
  var scratchDir = new Folder(folder.fsName + "/scratch");
  if (!scratchDir.exists) scratchDir.create();
  var logFile = new File(folder.fsName + "/recovery.log");
  logFile.open("a");
  function flush(msg) {
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
    logFile.open("a");
  }
  try {
    flush("R2_02 START — scratch project save");
    // Ensure we are on a disposable project — do not touch production AEPs
    var cur = app.project.file ? app.project.file.fsName : "";
    if (cur.indexOf("CorktreeRd") >= 0 || cur.indexOf("STACK_ONLY") >= 0 || cur.indexOf("RIG_v") >= 0) {
      flush("R2_02 ABORT — current project looks like production: " + cur);
      logFile.close();
      return;
    }
    flush("R2_02 current project OK (not production): " + (cur || "(untitled)"));

    app.beginSuppressDialogs();
    flush("R2_02 beginSuppressDialogs OK");

    // Prefer new empty project for scratch
    try {
      app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
      flush("R2_02 closed prior untitled project");
    } catch (eClose) {
      flush("R2_02 close note: " + eClose.toString());
    }
    app.newProject();
    flush("R2_02 newProject OK");

    var out = new File(scratchDir.fsName + "/RELENT_recovery_scratch.aep");
    app.project.save(out);
    flush("R2_02 saved scratch: " + out.fsName + " exists=" + out.exists);
    flush("R2_02 PASS");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("R2_02 FAIL: " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
  logFile.close();
})();
