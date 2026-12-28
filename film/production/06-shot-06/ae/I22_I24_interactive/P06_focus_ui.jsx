(function(){
  var folder = File($.fileName).parent;
  var logFile = new File(folder.fsName + "/prod_log.txt");
  function flush(m){ logFile.open("a"); logFile.writeln("["+new Date().toString()+"] "+m); logFile.close(); }
  function findComp(n){ for (var i=1;i<=app.project.numItems;i++){ var it=app.project.item(i); if (it instanceof CompItem && it.name===n) return it; } return null; }
  try {
    var arm = findComp("I23_ARM_ARTICULATION");
    var leg = findComp("I24_LEG_ARTICULATION");
    if (arm) {
      arm.openInViewer();
      arm.time = 3.4;
      // reveal rotation keys on nulls
      for (var i=1;i<=arm.numLayers;i++){
        var L = arm.layer(i);
        if (L.name.indexOf("NULL_")===0) {
          try { L.selected = true; L.property("ADBE Transform Group").property("ADBE Rotate Z").selected = true; } catch(e){}
        }
      }
      flush("FOCUS arm ELBOW_90");
    }
    app.project.save(new File(folder.fsName + "/RELENT_I22_I24_Articulation.aep"));
  } catch(e){ flush("FOCUS FAIL "+e.toString()); }
})();
