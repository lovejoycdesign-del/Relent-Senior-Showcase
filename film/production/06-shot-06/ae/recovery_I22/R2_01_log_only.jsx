// RELENT Recovery 2.1 — log write only (no project mutation beyond logging)
// Diagnostic only. Does NOT open CorktreeRd. Does NOT run Build_I22_I24_Puppet.jsx
(function () {
  var scriptFile = File($.fileName);
  var folder = scriptFile.parent;
  var logFile = new File(folder.fsName + "/recovery.log");
  logFile.open("a");
  function flush(msg) {
    var line = "[" + new Date().toString() + "] " + msg;
    logFile.writeln(line);
    logFile.close();
    logFile.open("a");
  }
  try {
    flush("R2_01 START — ExtendScript log-only test");
    flush("R2_01 AE version probe: " + app.version);
    flush("R2_01 project file: " + (app.project.file ? app.project.file.fsName : "(untitled/unsaved)"));
    flush("R2_01 PASS");
  } catch (e) {
    flush("R2_01 FAIL: " + e.toString());
  }
  logFile.close();
})();
