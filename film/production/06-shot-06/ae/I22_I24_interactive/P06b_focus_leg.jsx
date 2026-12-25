(function(){
  var folder = File($.fileName).parent;
  var logFile = new File(folder.fsName + "/prod_log.txt");
  function flush(m){ logFile.open("a"); logFile.writeln("["+new Date().toString()+"] "+m); logFile.close(); }
  for (var i=1;i<=app.project.numItems;i++){
    var it=app.project.item(i);
    if (it instanceof CompItem && it.name==="I24_LEG_ARTICULATION"){
      it.openInViewer(); it.time=2.9;
      for (var L=1;L<=it.numLayers;L++){
        var layer=it.layer(L);
        if (layer.name.indexOf("NULL_")==0){ try{ layer.selected=true; }catch(e){} }
      }
      flush("FOCUS leg KNEE_90");
      break;
    }
  }
})();
