// Run with Node 20 or newer. No packages required.
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
const html=readFileSync(new URL('./index.html',import.meta.url),'utf8')
const script=html.match(/<script>([\s\S]+?)<\/script>/)[1]
const E=runInNewContext(script.slice(0,script.indexOf('function shell()'))+'\ntrainingModel()')
function tests(E){
 let count=0
 function assert(ok,label){if(!ok)throw Error(label);count++}
 const now=Date.UTC(2026,11,12,10,30),d=E.demo(now),rows=d.rows,m=E.model(rows,3,now)
 assert(m.focus===1&&m.by[1].rating===1000,'diagnosis')
 assert(E.suggest(rows)===3,'auto goal')
 assert(E.model([],3,now).focus===0,'cold start')
 for(const i of E.ids){
   const route=E.path(i)
   assert(route.at(-1)===i&&new Set(route).size===route.length,'valid chain')
   for(const topic of route)for(const p of E.parents(topic))assert(route.indexOf(p)>=0&&route.indexOf(p)<route.indexOf(topic),'dependency order')
   for(let r=1;r<=8;r++)for(const hard of [false,true]){
     const q=E.drill(i,m.by[i].rating+(hard?100:0),r,hard)
     assert(q.cases.length===3&&q.cases.every(x=>x.input&&Number.isSafeInteger(x.answer)&&x.answer>=0),'drill outputs')
   }
 }
 assert(E.csv(E.parse(E.csv(rows),[],now))===E.csv(rows),'csv round trip')
 const a=E.validate({time:now,topic:1,problem:'Set "A", #3',minutes:14,rating:1100,assisted:false,retries:0,issue:'none',source:'practice',result:'solved'},now)
 assert(E.parse(E.csv([a,a]),[],now)[0].problem===a.problem&&E.parse(E.csv([a,a]),[],now).length===1,'CSV quotes and dedupe')
 for(const bad of [{time:now+1},{source:'contest'},{source:'contest',contestEnd:now+1000},{source:'contest',contestEnd:now-1000},{rating:2},{problem:'=1+3'},{retries:-1},{topic:24},{result:'live'},{time:'2026-02-30T01:20'},{issue:'prototype'},{minutes:0}]){
   let fail=false;try{E.validate({...a,...bad},now)}catch{fail=true}
   assert(fail,'invalid record '+JSON.stringify(bad))
 }
 const solved=Array.from({length:7},(_,i)=>({...a,problem:'solve'+i,time:now-E.DAY+i*2100000}))
 const next=E.model([...rows,...solved],3,now)
 assert(next.focus===2,'progression')
 assert(E.model([...rows,...solved,{...a,result:'abandoned'}],3,now).focus===1,'recovery')
 assert(!E.model(solved.map(r=>({...r,problem:'one'})),3,now).by[1].mastered,'distinct drill requirement')
 assert(!E.model(solved.map(r=>({...r,assisted:true})),3,now).by[1].mastered,'independence')
 assert(!E.model(solved,3,now+65*E.DAY).by[1].mastered,'recency')
 const score=r=>E.model([r],3,now).by[1].score
 for(const v of [{retries:4},{minutes:90},{result:'failed'},{assisted:true},{rating:800},{result:'abandoned'}])assert(score({...a,...v})<score(a),'penalties')
 const curriculum=runInNewContext(script.slice(0,script.indexOf('function shell()'))+'\ncurriculum()')
 assert(curriculum.length===E.ids.length,'one lesson per topic')
 const titles=new Set()
 for (const i of E.ids){
   const l=curriculum[i]
   assert(l.options.length===3&&l.options[l.answer]&&l.example&&l.pitfall&&l.why,'guide, quiz and feedback')
   for(const hard of [false,true]){
     const ex=E.drill(i,E.level(i),1,hard)
     assert(ex.task&&ex.task.length>30&&l.drills[+hard],'two distinct formats')
     titles.add(l.drills[+hard])
   }
   const solved=[]
   for(const j of E.path(i)){
     assert(E.model(solved,i,now).focus===j,'unmet prerequisite becomes focus')
     for(let k=0;k<5;k++)solved.push({...a,topic:j,rating:E.level(j),problem:'P'+j+'-'+k})
   }
   assert(E.model(solved,i,now).complete,'goal reachable')
   assert(!E.model(solved,i,now+61*E.DAY).complete,'stale goal reopens')
 }
 assert(titles.size===48,'all drill names unique')
 const review=(x,age)=>E.model(x,0,now+age*E.DAY).reviews.includes(1)
 assert(!review([a],1)&&review([a],2),'first unassisted solve returns in two days')
 assert(!review([a,a],3)&&review([a,a],4),'two consecutive unassisted solves')
 assert(review([{...a,assisted:true}],1),'help resets review interval')
 const contest={...a,source:'contest',time:now-2*E.DAY,contestEnd:now}
 assert(E.model([contest],1,now-E.DAY).by[1].n===0,'no pending contest data in prior snapshots')
 assert(E.model([contest],1,now).by[1].n===1,'settled contest is included')
 // Independent cross-checks for the new variants using small exhaustive cases.
 for(let round=1;round<=6;round++){
   for(const i of [1,3,6,7,8,10,15,16,17,19,20,21,22,23]){
     for(const example of E.drill(i,E.level(i),round,true).cases){
       const x=example.input.split(' ').map(Number),n=x.length
       const sum=a=>a.reduce((s,v)=>s+v,0)
       let expected=0
       const blocks=[]
       for(let l=0;l<n;l++)for(let r=l+1;r<=n;r++)blocks.push(x.slice(l,r))
       if(i===1){
         let widths=[n];expected=sum(x)
         while(widths.length){
           const w=widths.pop()
           if(w>1){expected+=w;widths.push(w>>1,w-(w>>1))}
         }
       }
       if(i===3)for(let j=0;j<n;j++)for(let k=j+2;k<n;k++)expected=Math.max(expected,x[j]+x[k])
       if(i===6)for(let j=0;j<n;j++)for(let k=j+1;k<n;k++)expected+=Number(Math.abs(x[j]-x[k])<=3)
       if(i===7)expected=blocks.filter(b=>sum(b)>=20).sort((a,b)=>a.length-b.length)[0]?.length??0
       if(i===8)expected=blocks.filter(b=>sum(b)%5===0).length
       if(i===10){
         function best(j){return j>=n?0:x[j]+Math.max(best(2*j+1),best(2*j+2))}
         expected=best(0)
       }
       if(i===15){
         const costs=[]
         function go(k,cost){
           if(k===n)costs.push(cost)
           if(k>=n)return
           go(k+1,cost+x[k]);go(k+2,cost+8)
         }
         go(0,0);expected=costs.filter(v=>v===Math.min(...costs)).length
       }
       if(i===16)expected=blocks.filter(a=>a.join('')===[...a].reverse().join('')).length
       if(i===17)expected=sum(x.map((v,k)=>x.slice(k+1).find(y=>y>v)??0))
       if(i===19){
         for(let start=0;start<n;start++){
           const reachable=new Set([start])
           for(const j of reachable)x.forEach((v,k)=>{if(j===k)reachable.add(v-1);if(j===v-1)reachable.add(k)})
           expected=Math.max(expected,reachable.size)
         }
       }
       if(i===20){
         let value=0n
         for(let j=0;j<=x[1];j++)value+=BigInt(x[0])**BigInt(j)
         expected=Number(value%17n)
       }
       if([21,22,23].includes(i))for(let mask=1;mask<(1<<n);mask++){
         const vals=x.filter((_,j)=>mask&(1<<j))
         if(i===21&&vals.reduce((s,v)=>s^v)===0)expected++
         if(i===22&&vals.every((v,j)=>!j||v>=vals[j-1]))expected=Math.max(expected,vals.length)
         if(i===23&&sum(vals)===12&&!(mask&(mask<<1)))expected++
       }
       assert(example.answer===expected,'reference output for '+E.name(i))
     }
   }
 }
 const b=E.stats(rows.filter(r=>r.time<d.baseline)),after=E.stats(rows.filter(r=>r.time>=d.baseline))
 assert(b.n&&after.n&&b.n+after.n===rows.length,'split')
 return {passed:count,before:b,after,next:next.by[1].score}
}
console.log('Model and drill checks',tests(E))
async function uiTests(){
 let calls={},nodes={},saved,passed=0
 const element=k=>nodes[k]??={innerHTML:'',textContent:'',open:false,showModal(){this.open=true},close(){this.open=false},querySelector:element,addEventListener:(e,c)=>calls[e]=c}
 const doc={getElementById:element},local={getItem:()=>saved,setItem:(_,v)=>saved=v}
 let form
 class Data{constructor(){return Object.entries(form)}}
 const run=new Function('document','localStorage','FormData',script)
 run(doc,local,Data)
 const check=(s,q='main')=>{if(!element(q).innerHTML.includes(s))throw Error('missing '+s+' in '+q);passed++}
 const click=(cmd,val='')=>calls.click({target:{closest:()=>({dataset:{cmd,val:String(val)}})}})
 const submit=async(id,content)=>{form=content;await calls.submit({preventDefault(){},target:{id,isConnected:true}})}
 check('Recursion');check('1000–1100');check('67%')
 click('view',1);check('Simulate independent solves')
 click('simulate');check('New focus · Memoization');check('Undo simulation');click('simulate');check('Restored')
 click('view',2);check('Dynamic programming');click('map',1);check('Graph traversal')
 click('view',3);check('Before &amp; after')
 click('view',0)
 for(let i=0;i<24;i++){click('detail',i);check('Start practice','dialog');click('start',i);check('Output 3','dialog')}
 click('view',4);check('24 topics · 48 drills')
 click('bookmark',23);check('Unsave Backtracking')
 click('pick',23);check('Spaced selections','dialog')
 click('challenge',23);check('Stretch drill','dialog')
 click('guide',1);check('Worked example','dialog')
 click('readQuiz',1);check('Concept check','dialog')
 click('answer','1-0');check('Retry check','dialog')
 click('quiz',1);click('answer','1-2');check('Correct','dialog')
 click('view',0);check('2 of 3 complete');click('detail',1);check('50% mastery','dialog')
 click('view',3);check('Practice activity');check('Mistake patterns')
 click('view',0);click('start',1)

 const drill=E.drill(1,1000,1)
 await submit('drill',{case0:0,case1:0,case2:0})
 if(!element('.error').textContent.includes('0 of 3'))throw Error('drill feedback')
 await submit('drill',Object.fromEntries(drill.cases.map((a,i)=>['case'+i,a.answer])))
 check('Recursion mastery');click('view',3);check('Pathwise · Recursion')
 click('switch','mine');check('Log a first attempt')
 click('import');check('paste CSV','dialog');element('#file').files=[]
 await submit('importForm',{csv:E.csv(E.demo().rows.slice(-10))})
 check('Imported 10')
 click('log');check('Contest ended','dialog')
 click('method');check('Fair play','dialog')
 click('target',10);check('Path to Tree DP')
 click('view',2);check('Tree DP')
 run(doc,local,Data);check('Tree DP')
 return {passed,attempts:JSON.parse(saved).mine.rows.length}
}
console.log('UI smoke checks',await uiTests())

