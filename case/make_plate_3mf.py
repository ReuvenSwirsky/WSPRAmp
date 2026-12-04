#!/usr/bin/env python3
"""Build wspramp_case_plate.3mf (Bambu Studio layout, 3MF core + production extension).

Objects: 1 = base, 2 = lid (ONE object with two parts: lid body + callsign inlay), 3 = USB plug.
Meshes live in 3D/Objects/object_*.model; 3D/3dmodel.model holds component objects + the build plate.
Metadata/model_settings.config assigns extruder 1 to base, lid body and plug, extruder 2 to the inlay.
usage: python3 make_plate_3mf.py   (run in case/, after exporting the four STLs)
"""
import zipfile, numpy as np, trimesh
BED = 128.0   # Bambu P2S plate centre (256 x 256)

def mesh_xml(m, oid, name):
    v = '\n'.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>' % tuple(p) for p in m.vertices)
    t = '\n'.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(f) for f in m.faces)
    return ('<object id="%d" p:UUID="0000000%d-61cb-4c03-9d28-80fed5dfa1dc" type="model" name="%s"><mesh><vertices>\n%s\n'
            '</vertices><triangles>\n%s\n</triangles></mesh></object>' % (oid, oid, name, v, t))

def load(f):
    m = trimesh.load(f); m.merge_vertices(); return m

parts = {  # id: (stl, name)
    1: ('wspramp_case_base.stl', 'base'),
    2: ('wspramp_case_lid.stl', 'lid'),
    3: ('wspramp_case_lid_callsign_inlay.stl', 'callsign inlay'),
    4: ('wspramp_case_usb_plug.stl', 'usb plug'),
}
meshes = {k: load(v[0]) for k, v in parts.items()}
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
objfile = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" %s>\n<resources>\n%s\n</resources>\n<build/>\n</model>\n'
           % (NS, '\n'.join(mesh_xml(meshes[k], k, parts[k][1]) for k in parts)))
P = '/3D/Objects/object_1.model'
# plate layout (mm, relative to the bed centre)
ext_y = meshes[1].extents[1]
d = ext_y + 6
place = {10: (0, -d/2), 11: (0, d/2), 12: (meshes[1].extents[0]/2 + 16, 0)}
comp = lambda oid: '<component p:path="%s" objectid="%d" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' % (P, oid)
main = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" %s>\n'
        '<metadata name="Title">WSPRAmp rev 1.2 case</metadata>\n<resources>\n'
        '<object id="10" p:UUID="00000010-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>%s</components></object>\n'
        '<object id="11" p:UUID="00000011-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>%s%s</components></object>\n'
        '<object id="12" p:UUID="00000012-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>%s</components></object>\n'
        '</resources>\n<build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n%s\n</build>\n</model>\n'
        % (NS, comp(1), comp(2), comp(3), comp(4),
           '\n'.join('<item objectid="%d" p:UUID="000000%d-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 %.3f %.3f 0" printable="1"/>'
                     % (o, o, BED + x, BED + y) for o, (x, y) in place.items())))
def obj_cfg(oid, name, plist):
    ps = ''.join('  <part id="%d" subtype="normal_part">\n    <metadata key="name" value="%s"/>\n    <metadata key="extruder" value="%d"/>\n  </part>\n'
                 % (pid, pname, ex) for pid, pname, ex in plist)
    return ('<object id="%d">\n  <metadata key="name" value="%s"/>\n  <metadata key="extruder" value="1"/>\n%s</object>\n' % (oid, name, ps))
cfg = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
       + obj_cfg(10, 'WSPRAmp base', [(1, 'base', 1)])
       + obj_cfg(11, 'WSPRAmp lid (callsign inlay = filament 2)', [(2, 'lid', 1), (3, 'callsign inlay', 2)])
       + obj_cfg(12, 'USB-C plug', [(4, 'usb plug', 1)])
       + '</config>\n')
ctypes = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
          '<Default Extension="config" ContentType="text/xml"/>\n</Types>\n')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
mrels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
         '<Relationship Target="%s" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n' % P)
with zipfile.ZipFile('wspramp_case_plate.3mf', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ctypes)
    z.writestr('_rels/.rels', rels)
    z.writestr('3D/3dmodel.model', main)
    z.writestr('3D/_rels/3dmodel.model.rels', mrels)
    z.writestr('3D/Objects/object_1.model', objfile)
    z.writestr('Metadata/model_settings.config', cfg)
print('wrote wspramp_case_plate.3mf')
