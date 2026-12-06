import http from 'node:http';
import pg from 'pg';
const origin='https://titan-data-express.onrender.com';
const pool=process.env.DATABASE_URL?new pg.Pool({connectionString:process.env.DATABASE_URL,max:3,connectionTimeoutMillis:5000}):null;
const services=new Set(['Tratamento de CSV','Tratamento de Excel','Consolidação de arquivos','Processamento recorrente']);
const volumes=new Set(['Até 1.000 linhas','Até 10.000 linhas','Mais de 10.000 linhas']);
let initialized=false;
async function init(){if(!pool)throw Error('unconfigured');if(!initialized){await pool.query("CREATE TABLE IF NOT EXISTS leads (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), email text NOT NULL, service text NOT NULL, volume text NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), status text NOT NULL DEFAULT 'new')");initialized=true}}
async function selfTest(){let client;try{await init();client=await pool.connect();await client.query('BEGIN');const row=await client.query("INSERT INTO leads(email,service,volume) VALUES($1,$2,$3) RETURNING id",['titan-test@example.invalid','Tratamento de CSV','Até 1.000 linhas']);const check=await client.query('SELECT status FROM leads WHERE id=$1',[row.rows[0].id]);if(check.rows[0]?.status!=='new')throw Error('assertion');await client.query('ROLLBACK');const after=await client.query('SELECT count(*)::int AS n FROM leads WHERE id=$1',[row.rows[0].id]);if(after.rows[0].n!==0)throw Error('rollback');console.info('TITAN_SELFTEST PASS database insert read rollback');}catch(e){if(client)await client.query('ROLLBACK').catch(()=>{});console.error('TITAN_SELFTEST FAIL',String(e.code||'internal').replace(/[^a-zA-Z0-9_]/g,''));}finally{client?.release()}}
async function reportCounts(){try{await init();const q=await pool.query("SELECT status,count(*)::int AS total FROM leads GROUP BY status ORDER BY status");console.info('TITAN_CRM_COUNTS '+JSON.stringify(q.rows.map(x=>({status:x.status,total:x.total}))));}catch(e){console.error('TITAN_CRM_COUNTS unavailable')}}
const hits=new Map();
http.createServer(async(req,res)=>{
const send=(code,data)=>{res.writeHead(code,{'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...(req.headers.origin===origin?{'Access-Control-Allow-Origin':origin,'Vary':'Origin'}:{})});res.end(JSON.stringify(data))};
if(req.url==='/health'&&req.method==='GET'){try{await init();await pool.query('SELECT 1');return send(200,{ready:true})}catch{return send(503,{ready:false})}}
if(req.url!=='/leads')return send(404,{error:'not_found'});
if(req.headers.origin!==origin)return send(403,{error:'origin'});
if(req.method==='OPTIONS'){res.writeHead(204,{'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type','Vary':'Origin'});return res.end()}
if(req.method!=='POST')return send(405,{error:'method'});
if(!String(req.headers['content-type']).startsWith('application/json'))return send(415,{error:'format'});
const now=Date.now();for(const [k,v] of hits)if(v.until<now)hits.delete(k);
const ip=req.socket.remoteAddress;let h=hits.get(ip)||{count:0,until:now+60000};if(h.count>=30)return send(429,{error:'rate_limit'});h.count++;hits.set(ip,h);
try{let body='';for await(const chunk of req){body+=chunk;if(body.length>4096)return send(413,{error:'size'})}let d=JSON.parse(body);if(!d||typeof d.email!=='string'||d.email.length>254||! /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email)||!services.has(d.service)||!volumes.has(d.volume)||d.consent!==true)return send(400,{error:'invalid'});await init();const result=await pool.query('INSERT INTO leads(email,service,volume) VALUES($1,$2,$3) RETURNING id',[d.email.trim().toLowerCase(),d.service,d.volume]);void reportCounts();return send(201,{id:result.rows[0].id})}catch{return send(503,{error:'unavailable'})}
}).listen(Number(process.env.PORT||10000),'0.0.0.0',()=>{void selfTest().then(reportCounts)});
