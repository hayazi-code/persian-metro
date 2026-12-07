// Optional Cloudflare Worker. Read-only, restricted to the official eight subway feeds.
// Deploy separately and set liveProxy in index.html to its verified HTTPS origin.
const allowed=new Set(['gtfs','gtfs-ace','gtfs-bdfm','gtfs-g','gtfs-jz','gtfs-l','gtfs-nqrw','gtfs-si']);
const frontend='https://hayazi-code.github.io';
const headers={'Access-Control-Allow-Origin':frontend,'Access-Control-Allow-Methods':'GET, OPTIONS','Access-Control-Allow-Headers':'Content-Type','Vary':'Origin','X-Content-Type-Options':'nosniff'};
export default {async fetch(request){
 const url=new URL(request.url),key=url.pathname.slice(1);
 if(request.method==='OPTIONS')return new Response(null,{status:204,headers});
 if(request.method!=='GET'||!allowed.has(key))return new Response('Not found',{status:404,headers});
 try{
  let upstream=await fetch('https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2F'+key,{cf:{cacheEverything:true,cacheTtl:15}});
  if(!upstream.ok)upstream=await fetch('https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct/'+key,{cf:{cacheEverything:true,cacheTtl:15}});
  if(!upstream.ok)return new Response('Upstream unavailable',{status:502,headers});
  return new Response(upstream.body,{status:200,headers:{...headers,'Content-Type':'application/x-protobuf','Cache-Control':'public, max-age=10'}});
 }catch{return new Response('Upstream unavailable',{status:502,headers})}
}};
