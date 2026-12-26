// Restore every byte of the welded GLB. The decoder is shared by the browser
// preview and the independent file verifier. No downloads or external codecs.
export function decodeOrbit(buffer) {
  const h = new DataView(buffer);
  if(h.getUint32(0,true)===0x46546c67)return buffer;
  if(h.getUint32(0,true)!==0x314f5a48)throw new Error('无法识别模型数据');
  const n = h.getUint32(4,true);
  const spec=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,8,n)));
  const packed=new Uint8Array(buffer,8+n);
  const dest=new Uint8Array(packed.length);
  let cursor=0;
  for(const [start,size,stride,kind] of spec){
    if(start<cursor || start+size>packed.length || size%stride!==0 || stride<1 || stride>16 || kind<1 || kind>3)throw new Error('模型分段不完整');
    dest.set(packed.subarray(cursor,start),cursor);
    const end=start+size;
    let i=start;
    if(kind===2){
      for(let j=0;j<stride;j++){
        let carry=0;
        for(let k=start+j;k<end;k+=stride){
          carry=(carry+packed[i++])&255;
          dest[k]=carry;
        }
      }
    }else{
      for(let j=0;j<stride;j++)for(let k=start+j;k<end;k+=stride)dest[k]=packed[i++];
      if(kind===3){
        const arr=stride===2 ? new Uint16Array(dest.buffer,start,size/2) : new Uint32Array(dest.buffer,start,size/4);
        for(let j=1;j<arr.length;j++)arr[j]+=arr[j-1];
      }
    }
    cursor=end;
  }
  dest.set(packed.subarray(cursor),cursor);
  const doc=new DataView(dest.buffer);
  if(doc.getUint32(0,true)!==0x46546c67 || doc.getUint32(8,true)!==dest.length)throw new Error('模型数据解包失败');
  return dest.buffer;
}
