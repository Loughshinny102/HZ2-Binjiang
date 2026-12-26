import {decodeOrbit} from './orbit_decode.mjs'
import {createRequire} from 'node:module'
import {fileURLToPath} from 'node:url'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
const req=createRequire(import.meta.url)
const root=new URL('../',import.meta.url)
const load=name=>fs.readFileSync(new URL(name,root))
const val=req(fileURLToPath(new URL('work/webdev/node_modules/gltf-validator',root)))
const stored=JSON.parse(load('evidence/browser-pack.json'))
const src=gunzipSync(load('work/browser.payload.gz'))
const raw=new Uint8Array(decodeOrbit(src.buffer.slice(src.byteOffset,src.byteOffset+src.byteLength)))
const hash=createHash('sha256').update(raw).digest('hex')
if(hash!==stored.welded_sha256)throw new Error('Offline decoder returned a different model')
const r=await val.validateBytes(raw,{uri:'browser.glb',maxIssues:164})
r.sha256=hash
if(r.issues.numWarnings||r.issues.numErrors||r.info.totalTriangleCount!==stored.triangles||r.info.totalVertexCount!==stored.corners_after)throw new Error(JSON.stringify(r.issues).slice(0,400))
fs.writeFileSync(new URL('evidence/gltf-browser.json',root),JSON.stringify(r,null,2))
console.log('Browser model restored byte-for-byte',hash,r.info.totalTriangleCount,r.info.totalVertexCount)
