// lyric_importer.jsx

(function () {
    app.beginUndoGroup("Import Timed Lyrics");

    var comp = app.project.activeItem;

    if (!(comp instanceof CompItem)) {
        alert("Please select or open a composition first.");
        app.endUndoGroup();
        return;
    }

    var jsonFile = File.openDialog("Select sample_lines.json");

    if (!jsonFile) {
        app.endUndoGroup();
        return;
    }

    jsonFile.open("r");
    var jsonText = jsonFile.read();
    jsonFile.close();

    var lyrics = JSON.parse(jsonText);

    for (var i = 0; i < lyrics.length; i++) {
        var item = lyrics[i];

        var layer = comp.layers.addText(item.text);

        layer.name = "LYRIC_" + ("000" + (i + 1)).slice(-3);

        layer.inPoint = item.start;
        layer.outPoint = item.end;

        var textProp = layer.property("Source Text");
        var textDoc = textProp.value;

        textDoc.fontSize = 70;
        textDoc.justification = ParagraphJustification.CENTER_JUSTIFY;

        textProp.setValue(textDoc);

        layer.property("Position").setValue([
            comp.width / 2,
            comp.height / 2
        ]);
    }

    app.endUndoGroup();
})();
