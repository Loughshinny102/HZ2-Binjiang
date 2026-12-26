"""Build the lookup from a drawing texel to the first visible model surface.
Indexing is identical to the sampled .id.png file created by ink.py.
Compress component id (9 bits) and positive ray parameter (15 bits) as RGB PNG.
"""
from ink import ROOT,W,shots,cams,load,basis,Building,np,Image,cv2,digest
from pathlib import Path
import sys,json,time
folder=W/'ink'
trial='test'in sys.argv
def recover(codes):
    q=codes.astype('u2')
    return q[:,:,0]|((q[:,:,1]&1)<<8),(q[:,:,1]>>1)|(q[:,:,2]<<7)
def cast(model,k):
    cam=cams[k];w=1920;h=1080;tw=w*4;th=h*4
    dest=folder/(k+'.pack.png');record=folder/(k+'.pack.json')
    ids=folder/(k+'.id.png')
    deps=[ids,Path(__file__),ROOT/'src/ink.py',ROOT/'assets/cameras.json']
    if dest.is_file() and record.is_file() and min(dest.stat().st_mtime,record.stat().st_mtime)>max(p.stat().st_mtime for p in deps):
        info=json.loads(record.read_text('utf8'))
        if info['sha256']==digest(dest):return info
    with Image.open(ids)as im:idx=np.asarray(im,'u2')
    assert idx.shape==(h,w)and idx.max()<512
    dep=np.zeros((h,w),'f4')
    all_ix=np.arange(2,tw,4)
    conflicts=0
    # Construct exactly the source float32 scanlines selected in ink.py,
    # including its half-pixel centres and vertical lens shift.
    for start in range(0,h,13):
        end=min(h,start+13)
        oo,dd=basis(cam,tw,th,start*4+2,end*4-1)
        def at(v):return v.reshape(-1,tw,3)[::4,2::4,:].copy().reshape(-1,3)
        d=model.scene.run(at(oo),at(dd),query='INTERSECT',output=True)
        newids=model.oid[d['primID']].reshape(end-start,w)
        expected=idx[start:end]
        m=(expected!=0)
        conflicts+=int(((newids!=expected)&m).sum())
        dep[start:end]=np.where(m,d['tfar'].reshape(end-start,w),0.)
    valid=idx!=0
    lo=float(dep[valid].min());hi=float(dep.max())
    assert 0<lo<=hi<1800 and conflicts<60,(k,lo,hi,conflicts)
    span=(hi-lo)/32766.
    q=np.where(valid,np.rint((dep-lo)/span)+1,0).astype('u2')
    assert q.max()<32768 and np.array_equal(valid,q!=0)
    packed=np.zeros((h,w,3),'u1')
    packed[:,:,0]=idx&255
    packed[:,:,1]=(idx>>8)|((q&127)<<1)
    packed[:,:,2]=q>>7
    blob=cv2.imencode('.png',packed[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,5])[1]
    fn=dest.with_suffix('.partial')
    fn.write_bytes(blob.tobytes());fn.replace(dest)
    with Image.open(dest)as im:
        a,z=recover(np.asarray(im,'u1'))
        assert np.array_equal(idx,a)and np.array_equal(q,z)
    b=lo+(z[valid].astype('f8')-1)*span
    err=np.abs(b-dep[valid])
    assert float(err.max())<span*.512+.00015
    info={'key':k,'sha256':digest(dest),'bytes':dest.stat().st_size,
          'pixels':int(valid.sum()),'component_disagreements':conflicts,'near':lo,'far':hi,'step':span,
          'max_quantization_m':float(err.max()),'rms_quantization_m':float(np.sqrt((err**2).mean()))}
    record.write_text(json.dumps(info,indent=1),'utf8')
    return info
def main():
    m=Building();all=[]
    for shot in shots:
        k=shot['key']
        if trial and not (folder/(k+'.id.png')).is_file():continue
        t=time.time();d=cast(m,k);all.append(d)
        print(k,'%.2f s'%(time.time()-t),d['bytes'],'pixels',d['pixels'],'Δ',d['component_disagreements'],flush=True)
    result={'count':len(all),'plates':all,'width':1920,'height':1080,'sample_offset':.625,
            'convention':'Codes in RGB PNG, indexed by a drawing texel. R + 256*(G mod 2) is the visible component. Floor(G / 2) + 128*B is a 15-bit linear camera-space depth. Zero means no sample. Evaluate near + (code - 1) * step on the unnormalised direction. Encoding error describes a number, not the accuracy of any modeled dimension.',
            'bytes':sum(d['bytes']for d in all),'points':sum(d['pixels']for d in all),
            'mismatches':sum(d['component_disagreements']for d in all),'max_axial_m':max(d['max_quantization_m']for d in all)}
    if not trial:assert len(all)==36
    q=folder/'pack-test.json'if trial else ROOT/'evidence/plate-depth.json'
    q.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
    print('Surface index',len(all),result['bytes'],result['points'],result['max_axial_m'],flush=True)
if __name__=='__main__':main()
