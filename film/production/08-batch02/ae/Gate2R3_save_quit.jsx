// Save only the R3 working project, then quit. Do not write locked AEPs.
(function () {
    var proj = app.project;
    if (proj && proj.file) {
        var name = proj.file.name;
        if (name === "RELENT_Batch02_Gate2_R3_preview.aep") {
            proj.save();
        }
    }
    app.quit();
})();
