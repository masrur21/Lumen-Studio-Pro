# Lumen Studio Pro — Python VS Code & `.exe` Project

<img src="ui/Lumen%20Studio%20Icon.png" alt="Lumen Studio Pro icon" width="128" height="128">

This folder is a ready-to-open **Visual Studio Code** Python project for **Lumen Studio Pro**. Photo selection and resizing follow the active document. The painting tools include a smooth/textured Brush with size, opacity, flow, hardness, and smoothing controls; a crisp pixel Pencil; Smudge, Blur, Sharpen, Dodge, Burn, and Sponge retouch tools; and History and Art History brushes. Textured, charcoal, and splatter presets apply a grain mask to each brush dab; the pixel preset uses hard-edged, grid-aligned strokes. Brush presets also include soft, hard, ink, scatter, and color-dynamics effects. Tool option bars use a consistent compact, bordered close button and can be dragged around the workspace; Brush Settings is a movable, scrollable panel with spaced-out preset and parameter controls.

Click the foreground color chip in the left toolbar to open the Color panel. Choose a color from the interactive hue and saturation/brightness spectrum, enter RGB values directly, use the native color dialog, or select one of the 10 labelled basic colors. The eyedropper uses a pipette cursor and a magnified pixel preview; clicking samples the composite image and updates the foreground color.

Local AI background removal includes model selection, edge refinement, a size-adjustable cleanup brush, freeform cleanup, preview pan, and magnifier controls. Brush tools show a cursor preview over an image. On first launch, when the canvas is empty, the normal mouse pointer stays visible so it does not disappear before a brush preview can be drawn.

Background removal defaults to the general-subject model, with a people/portrait model and optional edge refinement in the remover controls. The model selector uses a larger, vertically centered font so its full label remains visible. The selected model is downloaded the first time it is used. Images are processed locally and are not uploaded to a service. If the local model cannot be reached, the editor falls back to its color-based remover and reports the reason.

## Run in VS Code
1. Extract this zip and open the folder in **VS Code** (`File -> Open Folder...`).
2. Install dependencies in the VS Code terminal:
   ```bat
   python -m pip install -r requirements.txt
   ```
3. Press **`F5`** (or run `python main.py`) to launch Lumen Studio Pro as a native desktop window.
4. The first AI background removal requires an internet connection to download the model; later removals use the cached local model.

## Project folders
- `main.py` starts the local desktop host.
- `ui\index.html` contains the application UI and must remain in the project for source runs; `build_exe.bat` bundles the full `ui\` folder into the executable.
- `ui\Lumen Studio Icon.png` is the app and browser favicon source image.
- `ui\LumenStudioPro.ico` is the Windows executable icon.
- `requirements.txt` lists the Python packages used by the app and builder.
- `.vscode\launch.json` and `.vscode\tasks.json` configure VS Code's **F5** run and **Ctrl+Shift+B** build actions. Keep `.vscode\` beside `main.py` in the source project; it is development configuration, not a pip dependency or executable runtime data.
- `build_exe.bat` builds the Windows executable and bundles the complete `ui\` folder, including the painting tools.

In the background remover, select **Move** and drag the preview to reposition the image. Select **Magnify** and click the subject to zoom in, or scroll over it to zoom in or out around that point. The **+**, **−**, and **Fit** controls also change only the preview; they do not change the image's output dimensions.

Select the pencil/edit icon below the Brush in the left toolbar to choose the Pencil, tonal modifiers, or either history brush. Press **F5** or right-click the canvas while Brush is active to open brush presets and controls. Drag the Brush Settings title bar to reposition the panel; use its **×** button to close it. The **Pixel** preset selects a 1 px Pencil; adjust Pencil Size or Flow in Brush Settings for larger or lighter pixel strokes. The **Textured**, **Charcoal**, and **Splatter** presets apply different grain coverage. The **Soft** preset uses lower flow and opacity for gentler color buildup. The History Source slider selects which saved edit state the History Brushes sample.

## Build a Standalone `.exe`
Press **`Ctrl+Shift+B`** in VS Code (using `.vscode\tasks.json`) or run `build_exe.bat` from the project root to package the app into `dist\LumenStudioPro.exe` via PyInstaller. The build includes the complete `ui\` folder as runtime data; `.vscode\` stays in the source project for VS Code and is not needed inside the executable. The AI model is cached separately in the user's profile and downloaded on first use.

The supplied Lumen Studio icon is included in the UI as the favicon and converted to `ui\LumenStudioPro.ico` for the standalone Windows executable and shortcut icon.
