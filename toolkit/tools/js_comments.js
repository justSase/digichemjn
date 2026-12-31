// Comments of the reader JS: list them or replace them by id (developer tool, track T package 4, 26.12.2026).
// The pieces are parsed in their //@include order (chapter_template.py) as one script, the hull loader on its own.
//   node toolkit/tools/js_comments.js toolkit dump comments.json            -> [{id, file, line, start, end, text}]
//   node toolkit/tools/js_comments.js toolkit apply comments.json new.json   new.json = {"<id>": "<new comment>"}
// apply checks that every old text is still in place, that a block comment stays a block comment and that a line
// comment stays on one line. Used for the English comments of package 4 (378 comments, 22 files).
// Needs espree: NODE_PATH or NODE_TOOLS (default /opt/node-tools/node_modules).
const fs = require('fs'), path = require('path');
const NT = process.env.NODE_TOOLS || '/opt/node-tools/node_modules';
const need = m => { try { return require(m); } catch (e) { return require(path.join(NT, m)); } };
const espree = need('espree');
const [tk,cmd,a1,a2]=process.argv.slice(2);
const tpl=fs.readFileSync(path.join(tk,'chapter_template.py'),'utf8');
const pieces=[...tpl.matchAll(/^\/\/@include (reader\/js\/[\w\/.-]+\.js)$/mg)].map(m=>m[1]);
const groups=[pieces,['reader/js/hull/lader.js']];
const out=[];
for(const g of groups){const texts=g.map(p=>fs.readFileSync(path.join(tk,p),'utf8'));const starts=[];let o=0;for(const t of texts){starts.push(o);o+=t.length;}
 const ast=espree.parse(texts.join(''),{ecmaVersion:2022,range:true,comment:true});
 for(const c of ast.comments){let i=starts.length-1;while(starts[i]>c.range[0])i--;const s=c.range[0]-starts[i],e=c.range[1]-starts[i];
  const t=texts[i].slice(s,e);const line=texts[i].slice(0,s).split('\n').length;
  out.push({id:out.length,file:g[i],line,start:s,end:e,text:t});}}
if(cmd==='dump'){fs.writeFileSync(a1,JSON.stringify(out,null,1));console.log(out.length,'comments');}
else if(cmd==='apply'){const old=JSON.parse(fs.readFileSync(a1,'utf8')),tr=JSON.parse(fs.readFileSync(a2,'utf8'));
 const byFile={};for(const [id,t] of Object.entries(tr)){const c=old[+id];(byFile[c.file]=byFile[c.file]||[]).push([c,t]);}
 let n=0;for(const [f,list] of Object.entries(byFile)){let s=fs.readFileSync(path.join(tk,f),'utf8');
  list.sort((x,y)=>y[0].start-x[0].start);
  for(const [c,t] of list){if(s.slice(c.start,c.end)!==c.text)throw new Error('mismatch '+f+':'+c.line);
   const isBlock=c.text.startsWith('/*');if(isBlock?!(t.startsWith('/*')&&t.endsWith('*/')):!t.startsWith('//'))throw new Error('kind '+c.id);
   if(!isBlock&&t.includes('\n'))throw new Error('newline in line comment '+c.id);
   s=s.slice(0,c.start)+t+s.slice(c.end);n++;}
  fs.writeFileSync(path.join(tk,f),s);}
 console.log('applied',n);}
