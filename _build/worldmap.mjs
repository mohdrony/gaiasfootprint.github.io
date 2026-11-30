import fs from 'fs';
import {feature} from 'topojson-client';
import {geoEqualEarth, geoPath, geoGraticule10, geoGraticule} from 'd3-geo';
const topo = JSON.parse(fs.readFileSync('node_modules/world-atlas/land-110m.json'));
const land = feature(topo, topo.objects.land);
const W=1200;
const proj = geoEqualEarth().rotate([-11,0]).fitWidth(W, {type:'Sphere'});
// crop to latitudes 78N .. 52S
const yTop = proj([0,78])[1], yBot = proj([0,-52])[1];
const [tx,ty] = proj.translate(); proj.translate([tx, ty - yTop]);
const H = Math.round(yBot - yTop);
const path = geoPath(proj).digits(0);
const grat = geoGraticule().step([30,30]).extentMajor([[-180,-60],[180,85]]);
const pts = JSON.parse(fs.readFileSync('pts.json')).map(p=>{const [x,y]=proj([p.lon,p.lat]);return {...p,x:+x.toFixed(1),y:+y.toFixed(1)}});
const out = {W,H, land: path(land), grat: path(grat()), outline: path({type:'Sphere'}), pts};
fs.writeFileSync('world.json', JSON.stringify(out));
console.log(out.land.length, pts.length);
