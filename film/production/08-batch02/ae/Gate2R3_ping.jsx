(function () {
  var logFile = new File(File($.fileName).parent.fsName + "/gate2r3_ping_log.txt");
  logFile.open("w");
  logFile.writeln("AE " + app.version);
  logFile.writeln("project " + (app.project ? "yes" : "no"));
  logFile.close();
})();
