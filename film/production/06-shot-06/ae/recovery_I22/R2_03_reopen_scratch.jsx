// RELENT Recovery 2.3 — reopen scratch AEP only
(function () {
  var scriptFile = File($.fileName);
  var folder = scriptFile.parent;
  var scratch = new File(folder.fsName + "/scratch/RELENT_recovery_scratch.aep");
  var logFile = new File(folder.fsName + "/recovery.log");
  logFile.open("a");
  function flush(msg) {
    logFile.writeln("[" + new Date().toString() + "] " + msg);
    logFile.close();
    logFile.open("a");
  }
  try {
    flush("R2_03 START — reopen scratch");
    if (!scratch.exists) {
      flush("R2_03 FAIL — scratch missing: " + scratch.fsName);
      logFile.close();
      return;
    }
    app.beginSuppressDialogs();
    try {
      app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
      flush("R2_03 closed current project");
    } catch (eClose) {
      flush("R2_03 close note: " + eClose.toString());
    }
    flush("R2_03 opening: " + scratch.fsName);
    var opened = app.open(scratch);
    flush("R2_03 open returned: " + (opened ? "ok" : "null"));
    flush("R2_03 active file: " + (app.project.file ? app.project.file.fsName : "(none)"));
    flush("R2_03 numItems=" + app.project.numItems);
    flush("R2_03 PASS");
    app.endSuppressDialogs(false);
  } catch (e) {
    flush("R2_03 FAIL: " + e.toString());
    try { app.endSuppressDialogs(false); } catch (e2) {}
  }
  logFile.close();
})();
