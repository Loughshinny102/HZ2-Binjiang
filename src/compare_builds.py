"""Compare two independent builds with different filesystem roots."""
from pathlib import Path
import json,hashlib,sys
root=Path(__file__).resolve().parents[1]
other=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'work/rebuild-test'
def digest(p):
    with p.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def load(d,f):return json.loads((d/f).read_text('utf8'))
same={}
for path in ('work/campus.npz','work/campus.json','work/plants.npz','work/saplings.npz','work/glyphs.npz','work/model.glb.gz',
             'model/HZ2_Binjiang.glb','evidence/footprints.csv','assets/cameras.json','evidence/geometry.json',
             'evidence/campus.geojson','evidence/track-fit.json','evidence/entry-fit.json','evidence/pool-fit.json','evidence/stone-profile.json','evidence/reverse-fit.json','evidence/pool-stones.json','evidence/sprays.json','evidence/bell-fit.json','evidence/sensitivity.json','evidence/landmarks.csv','assets/luminaires.json','work/fixtures.json','work/irradiance.png','evidence/plant-pairs.json','evidence/irradiance.json',
             'evidence/camera-clearance.json','evidence/arcade-fit.json','evidence/garden-fit.json','evidence/garden-landmarks.csv','evidence/north-fit.json','evidence/straight-check.json','evidence/early-baskets.json','evidence/north-landmarks.csv','evidence/snow-field.json','assets/snow_height.png','work/browser.glb','work/browser.payload.gz','evidence/browser-pack.json','work/walk.bin.gz','evidence/walk-grid.json','evidence/court-fit.json','evidence/court-landmarks.csv','evidence/backdrop.json','work/city.bin.gz','work/hemi0.jpg','work/hemi1.jpg','work/hemi2.jpg','work/hemi3.jpg','evidence/terrace-fit.json','evidence/flag-court.json',
             'evidence/stone-radial.json','evidence/north-holdout.json','evidence/all-landmarks.csv','evidence/study-index.json','assets/season-seeds.npz',
             'evidence/campus-flight.json','evidence/west-flight.json','evidence/西区屋面投影.csv','evidence/foliage.json','work/canopy.gz','work/instanced.glb','work/plants.json',
             'work/saplings.json','work/glyphs.json','work/tree-probes.json','work/tree_validation.json',
             'work/window-field.gz','work/interiors.webp','evidence/window-field.json','work/part-index.json','evidence/part-index.json',
             'evidence/sports-check.json','evidence/pool-curve.json','evidence/timing-fit.json','evidence/august-sightline.json','evidence/site-cameras.json','evidence/north-silhouette.json','evidence/roof-grid.json','evidence/sky-lights.json','evidence/reading.json','evidence/屋面高度对照.csv','evidence/instancing.json'):
    x,y=digest(root/path),digest(other/path)
    same[path]={'sha256':x,'equal':x==y}
    print(path,x==y)
before=load(root,'evidence/blender-report.json');after=load(other,'evidence/blender-report.json')
report={'method':'Fresh assets and scripts, no build cache. Native Blender files use internal file IDs and paths. Their inspection reports are compared, not the binary containers.',
        'matched':same,'same_native_report':before==after,'native_keys':list(before),'same_interchange_report':load(root,'evidence/portable-import.json')==load(other,'evidence/portable-import.json')}
assert report['same_native_report'] and report['same_interchange_report']
assert all(q['equal']for q in same.values())
(root/'evidence/rebuild.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('Reports match')
