(function(){
  var logFile = new File("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/film/production/06-shot-06/ae/recovery_I22/recovery.log");
  logFile.open("a");
  function flush(m){ logFile.writeln("["+new Date().toString()+"] "+m); logFile.close(); logFile.open("a"); }
  try {
    var c = null;
    for (var i=1;i<=app.project.numItems;i++){
      var it=app.project.item(i);
      if (it instanceof CompItem && it.name==="RECOVERY_ARM_BASIC"){ c=it; break; }
    }
    if (!c) { flush("R3_FOCUS FAIL no RECOVERY_ARM_BASIC"); logFile.close(); return; }
    c.openInViewer();
    // Scrub to a keyed frame so timeline/state is visible
    c.time = 1.0;
    flush("R3_FOCUS PASS time=1.0 on RECOVERY_ARM_BASIC");
    app.project.save(new File("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/film/production/06-shot-06/ae/recovery_I22/scratch/RELENT_recovery_scratch.aep"));
    flush("R3_FOCUS saved");
  } catch(e){ flush("R3_FOCUS FAIL "+e.toString()); }
  logFile.close();
})();
