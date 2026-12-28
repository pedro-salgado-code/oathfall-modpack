"""Remove Structurify's repeated overlap check: python3 fix_structurify.py structurify.jar fixed.jar

With "prevent_structure_overlap" on, Structurify checks finished places again whenever they are looked up,
against a list that is empty after each server start. The place that is looked up second loses its record for good:
the building stays, but the compass, the mission visit and the place's own monsters stop working.
The check while new land is created (StructureMixin) stays, so places still avoid each other.
"""
import json, sys, zipfile
src, dst = sys.argv[1:]
NAME = "structurify-common.mixins.json"
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        data = a.read(i)
        if i.filename == NAME:
            conf = json.loads(data)
            conf["mixins"].remove("StructureManagerMixin")
            data = json.dumps(conf, indent=2).encode()
        b.writestr(i, data)
