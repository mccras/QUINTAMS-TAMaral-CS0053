'use strict';
// Markup unit tests: execute the real view functions, without browser or network.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'static/app.js'), 'utf8');
new vm.Script(source, {filename: 'static/app.js'});
const boundary = source.indexOf("document.addEventListener('click'");
assert.ok(boundary > 0, 'View definitions must precede browser bootstrapping.');
const context = vm.createContext({document:{querySelector:()=>({addEventListener(){}})}, location:{hash:''}, console});
vm.runInContext(source.slice(0,boundary) + '\nglobalThis.views={state,dashboardView,studentResults,taskResults,trailResults};',context);
const views=context.views;
const student=i=>({id:i,student_id:'QTM-'+i,name:'Test Learner '+i,course:'BSCS',section:'Q5',email:'',assigned_count:80,submitted_count:1,completion_percentage:1.2});
const task=i=>({id:i,title:'Rounding Quest '+i,description:'Rounding regression fixture.',subject:'CS0053',priority:'medium',due_at:'2100-01-01T12:00:00+08:00',student_ids:[1],assigned_count:1,submitted_count:i===1?1:0,completion_percentage:i===1?100:0});
const assignment=(s,t,done)=>({student_id:s,task_id:t,student_name:'Test Learner '+s,student_code:'QTM-'+s,task_title:'Rounding Quest '+t,subject:'CS0053',priority:'medium',due_at:'2100-01-01T12:00:00+08:00',submitted_at:done?'2000-01-01T12:00:00+08:00':null,note:'',status:done?'submitted':'pending'});
const base=()=>({students:[student(1)],tasks:Array.from({length:80},(_,i)=>task(i+1)),submissions:Array.from({length:80},(_,i)=>assignment(1,i+1,i===0)),dashboard:{students_total:1,tasks_total:80,assignments_total:80,submitted_total:1,pending_total:79,overdue_total:0,late_total:0,completion_percentage:1.2,due_soon:[]},query:'',filter:'all',priority:'all',taskFilter:null,studentFilter:null});
const cases=[];
function check(name,run){try{run();cases.push({name,status:'passed'});console.log('PASS '+name);}catch(e){cases.push({name,status:'failed',error:e.message});console.error('FAIL '+name+': '+e.message);}}
function expectCanonical(html){
  const text=html.replace(/<[^>]*>/g,'');
  assert.ok(text.includes('1.2%'),'Expected the server\'s canonical 1.2% value.');
  assert.ok(!text.includes('1.3%'),'Must not recompute 1/80 as the client\'s 1.3%.');
}
for(const [name,view] of [['Dashboard','dashboardView'],['Student directory','studentResults'],['Student trail','trailResults']]){
  check(name+' uses canonical server completion',()=>{Object.assign(views.state,base());expectCanonical(views[view]());});
}
check('Quest card uses canonical server completion',()=>{
  const data=base();data.students=Array.from({length:80},(_,i)=>({...student(i+1),assigned_count:1,submitted_count:i===0?1:0,completion_percentage:i===0?100:0}));
  data.tasks=[{...task(1),student_ids:data.students.map(s=>s.id),assigned_count:80,submitted_count:1,completion_percentage:1.2}];
  data.submissions=data.students.map((s,i)=>assignment(s.id,1,i===0));Object.assign(views.state,data);expectCanonical(views.taskResults());
});
const report={timestamp_utc:new Date().toISOString(),node:process.version,command:'node scripts/test_frontend.cjs',tests:cases.length,failures:cases.filter(c=>c.status==='failed').length,cases};
fs.mkdirSync(path.join(root,'evidence'),{recursive:true});
fs.writeFileSync(path.join(root,'evidence/frontend-tests.json'),JSON.stringify(report,null,2)+'\n');
fs.writeFileSync(path.join(root,'evidence/frontend-tests.txt'),cases.map(c=>`${c.status.toUpperCase()} ${c.name}${c.error?' '+c.error:''}`).join('\n')+'\n');
process.exitCode=report.failures?1:0;
