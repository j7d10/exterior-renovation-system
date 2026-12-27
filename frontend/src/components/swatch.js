export function swatch(m){const c=document.createElement('canvas');c.width=c.height=48;const x=c.getContext('2d'),i=m.id,f=(...a)=>x.fillRect(...a);x.fillStyle=m.color;f(0,0,48,48);x.fillStyle=i=='glass'||i=='metal'?'#fff8':'#0006';
if(i=='stone')for(let y=0;y<48;y+=12){f(0,y,48,2);for(let X=y%24/2;X<48;X+=24)f(X,y,2,12)}
else if(i=='tile')for(let n=0;n<48;n+=16){f(n,0,2,48);f(0,n,48,2)}
else if(i=='texture'||i=='paint')for(let n=0;n<(i=='paint'?30:250);n++)f(n*29%48,n*17%47,2,2);
else for(let n=2;n<48;n+=i=='glass'?22:10)f(n,0,3,48);
return c.toDataURL()}
