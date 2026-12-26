const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'..');
const val=require(path.join(root,'work/webdev/node_modules/gltf-validator'));
const zlib=require('zlib'),crypto=require('crypto');
async function check(raw,uri,reportName){
  const report=await val.validateBytes(new Uint8Array(raw),{uri,maxIssues:160});
  report.sha256=crypto.createHash('sha256').update(raw).digest('hex');
  fs.mkdirSync(path.join(root,'evidence'),{recursive:true});
  fs.writeFileSync(path.join(root,'evidence',reportName+'.json'),JSON.stringify(report,null,2));
  const {numErrors,numWarnings,numInfos,numHints,messages}=report.issues;
  console.log(uri,{numErrors,numWarnings,numInfos,numHints});
  console.log(Array.from(new Set(messages.map(m=>m.code))),report.info.totalTriangleCount,report.info.totalVertexCount);
  if(numErrors||numWarnings)process.exitCode=1;
}
(async()=>{
  await check(fs.readFileSync(path.join(root,'model/HZ2_Binjiang.glb')),'HZ2_Binjiang.glb','gltf-report');
  let gz=path.join(root,'work/model.glb.gz');
  if(fs.existsSync(gz))await check(zlib.gunzipSync(fs.readFileSync(gz)),'HZ2_Binjiang.html#instanced.glb','gltf-viewer');
})().catch(e=>{console.error(e);process.exitCode=1});

