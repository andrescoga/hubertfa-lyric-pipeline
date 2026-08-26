(function () {

    app.beginUndoGroup("Import Timed Lyrics");

    try {

        // ------------------------------------------------------------
        // 1. GET ACTIVE COMPOSITION
        // ------------------------------------------------------------

        var comp = app.project.activeItem;

        if (!(comp instanceof CompItem)) {
            throw new Error(
                "Please open and select the composition where the lyrics should be created."
            );
        }


        // ------------------------------------------------------------
        // 2. FIND STYLE TEMPLATE
        // ------------------------------------------------------------

        var TEMPLATE_NAME = "LYRIC_STYLE_TEMPLATE";
        var templateLayer = null;

        for (var i = 1; i <= comp.numLayers; i++) {
            if (comp.layer(i).name === TEMPLATE_NAME) {
                templateLayer = comp.layer(i);
                break;
            }
        }

        if (!templateLayer) {
            throw new Error(
                'Could not find a text layer named "' +
                TEMPLATE_NAME +
                '".'
            );
        }

        if (!(templateLayer instanceof TextLayer)) {
            throw new Error(
                '"' + TEMPLATE_NAME + '" exists, but it is not a text layer.'
            );
        }


        // ------------------------------------------------------------
        // 3. SELECT ae_lines.json
        // ------------------------------------------------------------

        var jsonFile = File.openDialog(
            "Select the ae_lines.json file",
            "*.json"
        );

        if (!jsonFile) {
            throw new Error("No JSON file selected.");
        }


        // ------------------------------------------------------------
        // 4. READ JSON
        // ------------------------------------------------------------

        jsonFile.encoding = "UTF-8";

        if (!jsonFile.open("r")) {
            throw new Error(
                "Could not open:\n" + jsonFile.fsName
            );
        }

        var raw = jsonFile.read();
        jsonFile.close();

        var data;

        if (
            typeof JSON !== "undefined" &&
            JSON.parse
        ) {
            data = JSON.parse(raw);
        } else {
            data = eval("(" + raw + ")");
        }

        if (!(data instanceof Array)) {
            throw new Error(
                "The selected JSON does not contain a lyric array."
            );
        }


        // ------------------------------------------------------------
        // 5. PREPARE TEMPLATE
        // ------------------------------------------------------------

        var templateWasLocked = templateLayer.locked;

        templateLayer.locked = false;


        // ------------------------------------------------------------
        // 6. CREATE LYRIC LAYERS
        // ------------------------------------------------------------

        var created = 0;

        for (var j = 0; j < data.length; j++) {

            var lyric = data[j];

            if (
                lyric.display_text === undefined ||
                lyric.start === undefined ||
                lyric.end === undefined
            ) {
                throw new Error(
                    "Invalid lyric entry at index " + j
                );
            }

            var startTime = Number(lyric.start);
            var endTime = Number(lyric.end);

            if (
                isNaN(startTime) ||
                isNaN(endTime) ||
                endTime <= startTime
            ) {
                throw new Error(
                    "Invalid timing on lyric " + (j + 1)
                );
            }


            // Duplicate template so all styling is inherited.
            var layer = templateLayer.duplicate();

            layer.enabled = true;
            layer.locked = false;


            // --------------------------------------------
            // SOURCE TEXT
            // --------------------------------------------

            var sourceText =
                layer.property("ADBE Text Properties")
                     .property("ADBE Text Document");

            var textDocument = sourceText.value;

            textDocument.text = lyric.display_text;

            sourceText.setValue(textDocument);


            // --------------------------------------------
            // TIMING
            // --------------------------------------------

            layer.inPoint = startTime;
            layer.outPoint = endTime;


            // --------------------------------------------
            // NAME
            // --------------------------------------------

            var number = ("000" + (j + 1)).slice(-3);

            layer.name =
                "LYRIC_" +
                number +
                " | " +
                String(lyric.text).replace(/\r|\n/g, " ");

            created++;
        }


        // ------------------------------------------------------------
        // 7. HIDE TEMPLATE
        // ------------------------------------------------------------

        templateLayer.enabled = false;
        templateLayer.locked = templateWasLocked;


        // ------------------------------------------------------------
        // 8. DONE
        // ------------------------------------------------------------

        alert(
            "Lyrics imported successfully.\n\n" +
            "Created " +
            created +
            " timed text layers."
        );


    } catch (err) {

        alert(
            "Lyric Import Error:\n\n" +
            err.toString()
        );

    } finally {

        app.endUndoGroup();

    }

})();

