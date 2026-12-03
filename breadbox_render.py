# Run with FreeCAD.exe (GUI) after breadbox.py: applies each part's DesignColor,
# saves the document, re-exports the STEP with colors and writes an isometric PNG.
# Opens its own window and closes it again; another running FreeCAD is not touched.

import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import ImportGui
from PySide import QtCore

OUT_DIR = r"D:\projects\breadbox"
DOC_NAME = "BreadBox"
IMAGE_SIZE = (1600, 1200)
LOG = os.path.join(OUT_DIR, "render.log")


def render():
    doc = App.openDocument(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))
    parts = [o for o in doc.Objects if hasattr(o, "DesignColor")]
    for obj in doc.Objects:
        obj.ViewObject.Visibility = True
    for obj in parts:
        obj.ViewObject.ShapeColor = obj.DesignColor[:3]
    doc.recompute()
    doc.save()
    ImportGui.export(parts, os.path.join(OUT_DIR, DOC_NAME + ".step"))

    view = Gui.activeDocument().activeView()
    view.setCameraType("Orthographic")
    view.viewIsometric()
    view.fitAll()
    for _ in range(20):
        Gui.updateGui()
        QtCore.QThread.msleep(100)
    view.fitAll()
    Gui.updateGui()
    view.saveImage(os.path.join(OUT_DIR, DOC_NAME + ".png"), IMAGE_SIZE[0], IMAGE_SIZE[1], "White")
    return len(parts)


def run():
    try:
        with open(LOG, "w") as log:
            log.write("colored parts: %d\n" % render())
    except Exception:
        with open(LOG, "w") as log:
            log.write(traceback.format_exc())
    os._exit(0)


QtCore.QTimer.singleShot(3000, run)
