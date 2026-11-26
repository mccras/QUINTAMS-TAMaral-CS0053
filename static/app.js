'use strict';

// UI adapters keep presentation and browser interaction separate from API rules.
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const icon = name => `<svg aria-hidden="true"><use href="#i-${name}"/></svg>`;
const labels = {dashboard:'Mission Control',students:'Student Grove',tasks:'Quest Board',submissions:'Submission Checkpoint',trails:'Tamaraw Trail'};
const state = {view:labels[location.hash.slice(1)] ? location.hash.slice(1) : 'dashboard',students:[],tasks:[],submissions:[],dashboard:{},query:'',filter:'all',priority:'all',taskFilter:null,studentFilter:null,loaded:false};
const dialog = $('#app-dialog');
let lastFocus = null;
let toastTimer = null;
let busy = false;

function pct(value) { return Math.max(0, Math.min(100, Number(value) || 0)); }
function prettyPct(value) { return Number(pct(value).toFixed(1)).toString(); }
function number(value) { return (Number(value) || 0).toLocaleString('en-US'); }
function initials(name) { return String(name || '?').trim().split(/\s+/).slice(0,2).map(s=>s[0] || '').join('').toUpperCase(); }
function avatar(student, small = false) { return `<span class="avatar tone-${Number(student.id || student.student_id || 0)%4}"${small?' aria-hidden="true"':''}>${esc(initials(student.name || student.student_name))}</span>`; }
function fmtDate(iso, options = {}) {
  if (!iso || Number.isNaN(new Date(iso).getTime())) return 'No date';
  return new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Manila',month:'short',day:'numeric',...options}).format(new Date(iso));
}
function fmtDateTime(iso) { return fmtDate(iso,{year:'numeric',hour:'numeric',minute:'2-digit'}); }
function dateInput(iso = new Date().toISOString()) {
  const parts = new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Manila',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date(iso));
  const values = Object.fromEntries(parts.map(p=>[p.type,p.value]));
  return `${values.year}-${values.month}-${values.day}T${values.hour}:${values.minute}`;
}
function isoInput(value) { return value ? `${value.length === 16 ? value+':00' : value}+08:00` : null; }
function relativeDue(iso) {
  const diff = new Date(iso).getTime() - Date.now();
  if (diff < 0) return 'Past deadline';
  if (diff < 3600000) return `In ${Math.max(1,Math.ceil(diff/60000))} min`;
  if (diff < 86400000) return `In ${Math.ceil(diff/3600000)} hours`;
  if (diff < 172800000) return 'Tomorrow';
  return `In ${Math.ceil(diff/86400000)} days`;
}
function statusLabel(status) { return ({pending:'Pending',overdue:'Overdue',submitted:'On time',late:'Late',high:'High priority',medium:'Medium',low:'Low priority'})[status] || status; }
function badge(status, custom) { return `<span class="badge ${esc(status)}">${esc(custom || statusLabel(status))}</span>`; }
function studentById(id) { return state.students.find(s=>Number(s.id)===Number(id)); }
function taskById(id) { return state.tasks.find(t=>Number(t.id)===Number(id)); }
function assigned(task) { return state.submissions.filter(s=>Number(s.task_id)===Number(task.id)); }
function studentAssignments(student) { return state.submissions.filter(s=>Number(s.student_id)===Number(student.id)); }
function completed(rows) { return rows.filter(r=>r.submitted_at).length; }

async function api(path, options = {}) {
  const response = await fetch(path,{cache:'no-store',...options,headers:{'Accept':'application/json',...(options.body?{'Content-Type':'application/json'}:{}),...(options.headers||{})}});
  let body;
  try { body = await response.json(); } catch { throw new Error('The server returned an unreadable response. Please try again.'); }
  if (!response.ok) throw new Error(body.error?.message || `Request failed (${response.status}).`);
  return body.data;
}

function setConnection(online) {
  $('#connection-dot').className = online ? 'online' : 'offline';
  $('#connection-label').textContent = online ? 'All systems connected' : 'Connection unavailable';
}

async function loadData({quiet=false} = {}) {
  try {
    const [students,tasks,submissions,dashboard] = await Promise.all(['/api/students','/api/tasks','/api/submissions','/api/dashboard'].map(p=>api(p)));
    Object.assign(state,{students,tasks,submissions,dashboard,loaded:true});
    setConnection(true);
    if (!dialog.open) render();
    return true;
  } catch (error) {
    setConnection(false);
    if (!state.loaded) {
      $('#main-content').innerHTML = `<div class="panel error-panel">${icon('alert')}<h1>Your workspace is out of reach.</h1><p>${esc(error.message)} Make sure the TAMaral server is running, then reconnect.</p><button class="button gold" data-action="retry">${icon('refresh')} Reconnect workspace</button></div>`;
    } else if (!quiet) toast(error.message,true);
    return false;
  }
}

function heading(title, description, actions = '', kicker = 'THE QUINTAMS WORKSPACE') {
  return `<div class="page-heading"><div><p class="eyebrow">${esc(kicker)}</p><h1>${esc(title)}</h1><p>${esc(description)}</p></div><div class="heading-actions">${actions}</div></div>`;
}
function refreshButton() { return `<button class="button subtle" data-action="refresh" aria-label="Refresh workspace">${icon('refresh')}<span>Refresh</span></button>`; }
function primaryButton(action,label,iconName='plus') { return `<button class="button gold" data-action="${action}">${icon(iconName)}${esc(label)}</button>`; }
function empty(title,description,action='',label='',iconName='spark') {
  return `<div class="panel"><div class="empty-state">${icon(iconName)}<h2>${esc(title)}</h2><p>${esc(description)}</p>${action?primaryButton(action,label):''}</div></div>`;
}
function searchToolbar(placeholder,filters='') {
  return `<div class="toolbar"><label class="search-field">${icon('search')}<input id="view-search" type="search" value="${esc(state.query)}" placeholder="${esc(placeholder)}" aria-label="${esc(placeholder)}" autocomplete="off"></label><div class="toolbar-filters">${filters}<span class="result-count" id="result-count"></span></div></div>`;
}

function dashboardView() {
  const d = state.dashboard;
  const active = state.tasks.filter(t=>(Number(t.assigned_count)||0)===0 || (Number(t.submitted_count)||0)<Number(t.assigned_count));
  const due = [...active].sort((a,b)=>new Date(a.due_at)-new Date(b.due_at)).slice(0,4);
  const all = state.submissions.length;
  const done = completed(state.submissions);
  const progress = pct(d.completion_percentage);
  const onTime = state.submissions.filter(s=>s.status==='submitted').length;
  const late = state.submissions.filter(s=>s.status==='late').length;
  const overdue = state.submissions.filter(s=>s.status==='overdue').length;
  const courses = [...new Set(state.students.map(s=>s.course))].map(course=>({name:course,count:state.students.filter(s=>s.course===course).length})).sort((a,b)=>b.count-a.count).slice(0,4);
  const cards = [
    ['students','users','Students in the grove',state.students.length,'Registered & ready','Every learner has a place'],
    ['tasks','flag','Academic quests',state.tasks.length,`${active.length} active`,'Milestones waiting to happen'],
    ['submissions','clock','Awaiting submission',Math.max(0,all-done),`${overdue} overdue`,'A little focus goes a long way'],
    ['trails','trail','Overall completion',`${prettyPct(progress)}%`,`${done} submitted`,'Progress worth celebrating']
  ];
  return heading('Mission Control','Our shared workspace. Every learner, quest, and milestone connected.',refreshButton()+primaryButton('new-task','Create quest'))+
    `<div class="hero-grid"><section class="panel hero-banner"><div class="hero-badge">${icon('users')} TAMARAL BY QUINTAMS</div><h2>Five Tamaraws.<br><em>One FEUture.</em></h2><p>We turn today’s to-dos into tomorrow’s milestones.<br>Our ambitions grow stronger together.</p><button class="button gold" data-view="tasks">Explore our quests ${icon('arrow')}</button><svg class="hero-sigil" aria-hidden="true"><use href="#i-crest"/></svg><span class="hero-team-signature">QUINTAMS <span>01 / 05 · TOGETHER, WE GO FURTHER</span></span></section><section class="panel hero-orbit" aria-label="Overall task completion"><p class="orbit-kicker">The Tamaraw Trail</p><div class="progress-orbit" style="--progress:${pct(progress)}"><div class="orbit-content"><strong>${prettyPct(progress)}<span>%</span></strong><small>OF THE JOURNEY COMPLETE</small></div></div><div class="orbit-caption"><span><i class="legend-dot"></i>Submitted <b>${number(done)}</b></span><span><i class="legend-dot green"></i>Still to go <b>${number(all-done)}</b></span></div></section></div>`+
    `<div class="stats-grid">${cards.map(([view,ic,title,value,note,foot])=>`<button class="stat" data-view="${view}"${view==='submissions'?' data-status="unsubmitted"':''}><span class="stat-top"><span>${esc(title)}</span>${icon(ic)}</span><span class="stat-value"><strong>${esc(value)}</strong><small>${esc(note)}</small></span><span class="stat-bottom">${icon('arrow')}${esc(foot)}</span></button>`).join('')}</div>`+
    `<div class="dashboard-lower"><section class="panel"><div class="panel-head"><div><p class="panel-kicker">ONE STEP AT A TIME</p><h2>Your next milestones</h2><p>Active quests, ordered by deadline.</p></div><button class="text-button" data-view="tasks">View all ${icon('arrow')}</button></div><div class="deadline-list">${due.length?due.map(t=>`<button class="deadline-row" data-action="task-submissions" data-id="${t.id}"><span class="deadline-icon">${icon('book')}</span><span class="deadline-main"><span class="deadline-name">${esc(t.title)}</span><small>${esc(t.subject)} <span class="muted">·</span> ${Number(t.submitted_count)||0}/${Number(t.assigned_count)||0} submissions</small></span><span class="deadline-right"><strong>${esc(fmtDate(t.due_at))}</strong><small>${esc(relativeDue(t.due_at))}</small></span>${icon('chevron')}</button>`).join(''):'<p class="empty-inline">No active deadlines. Make space for a new quest.</p>'}</div><div class="status-strip"><span><i class="legend-dot green"></i> On time <b>${onTime}</b></span><span><i class="legend-dot late"></i> Late <b>${late}</b></span><span><i class="legend-dot overdue"></i> Overdue <b>${overdue}</b></span></div></section><section class="panel"><div class="panel-head"><div><p class="panel-kicker">GROWING TOGETHER</p><h2>The student grove</h2><p>Your learners, by course.</p></div><span class="number-pill">${state.students.length}</span></div><div class="course-list">${courses.length?courses.map(c=>`<div class="course-row"><div class="course-row-head"><span>${esc(c.name)}</span><span>${c.count} ${c.count===1?'student':'students'}</span></div><div class="bar-track"><span style="width:${state.students.length?c.count/state.students.length*100:0}%"></span></div></div>`).join(''):'<p class="empty-inline">Your grove is waiting to grow.</p>'}</div><div class="course-note">${icon('spark')}Every learner brings a different kind of brilliance.</div></section></div>`;
}

function filteredStudents() {
  const q=state.query.toLowerCase().trim();
  return state.students.filter(s=>!q || [s.name,s.student_id,s.course,s.section,s.email].join(' ').toLowerCase().includes(q));
}
function studentResults() {
  const rows = filteredStudents();
  if (!rows.length) return empty(state.students.length?'No students found.':'Every great grove starts with one learner.',state.students.length?'Try a name, student ID, course, or section.':'Add your first student and help their next milestone take shape.',state.students.length?'':'new-student', 'Add student','users');
  return `<div class="panel table-wrap"><table class="data-table"><caption class="sr-only">Student directory and academic progress</caption><thead><tr><th>Student</th><th>Course / Section</th><th>Assigned</th><th>Progress</th><th>Actions</th></tr></thead><tbody>${rows.map(s=>{
    const a=studentAssignments(s); const done=completed(a); const progress=pct(s.completion_percentage);
    return `<tr><td><div class="student-cell">${avatar(s)}<div><strong>${esc(s.name)}</strong><small>${esc(s.student_id)}</small></div></div></td><td><span class="cell-primary">${esc(s.course)}</span><small class="cell-secondary">${esc(s.section)}</small></td><td><span class="number-pill">${a.length}</span></td><td><div class="row-progress"><div class="bar-track"><span style="width:${pct(progress)}%"></span></div><span>${prettyPct(progress)}%</span></div></td><td><div class="table-actions"><button class="icon-button" data-action="student-submissions" data-id="${s.id}" aria-label="View ${esc(s.name)} assignments" title="View assignments">${icon('trail')}</button><button class="icon-button" data-action="edit-student" data-id="${s.id}" aria-label="Edit ${esc(s.name)}" title="Edit student">${icon('edit')}</button><button class="icon-button danger" data-action="delete-student" data-id="${s.id}" aria-label="Delete ${esc(s.name)}" title="Delete student">${icon('trash')}</button></div></td></tr>`;
  }).join('')}</tbody></table></div>`;
}
function studentsView() { return heading('Student Grove','A place for every learner. A clear path for every ambition.',primaryButton('new-student','Add student'),'PEOPLE MAKE THE POSSIBILITIES')+searchToolbar('Search name, student ID, course, or section')+`<div id="results">${studentResults()}</div>`; }

function filteredTasks() {
  const q = state.query.trim().toLowerCase();
  return state.tasks.filter(t=>{
    const rows=assigned(t); const done=completed(rows); const isOverdue=new Date(t.due_at)<new Date() && done<rows.length;
    return (!q||[t.title,t.subject,t.description].join(' ').toLowerCase().includes(q)) && (state.priority==='all'||t.priority===state.priority) && (state.filter==='all'||(state.filter==='active'&&(rows.length===0||done<rows.length))||(state.filter==='complete'&&rows.length>0&&done===rows.length)||(state.filter==='overdue'&&isOverdue));
  }).sort((a,b)=>new Date(a.due_at)-new Date(b.due_at));
}
function taskResults() {
  const rows=filteredTasks();
  if (!rows.length) return empty(state.tasks.length?'No quests in this view.':'Your next milestone is waiting.',state.tasks.length?'Try another search or adjust your filters.':'Create an academic quest, set its deadline, and bring your students along.',state.tasks.length?'':'new-task','Create quest','flag');
  return `<div class="quest-grid">${rows.map(t=>{
    const assignments=assigned(t),done=completed(assignments),progress=pct(t.completion_percentage);
    const members=(t.student_ids||assignments.map(a=>a.student_id)).map(studentById).filter(Boolean);
    const isOverdue=new Date(t.due_at)<new Date()&&done<assignments.length;
    return `<article class="panel quest-card"><div class="quest-top"><span class="quest-subject">${esc(t.subject || 'ACADEMIC QUEST')}</span>${badge(t.priority)}</div><h2>${esc(t.title)}</h2><p class="quest-description">${esc(t.description || 'One more opportunity to learn, create, and grow.')}</p><div class="quest-due${isOverdue?' is-overdue':''}">${icon('calendar')}<span>${esc(fmtDateTime(t.due_at))}</span></div><div class="quest-progress-head"><span>${done} of ${assignments.length} submissions</span><b>${prettyPct(progress)}%</b></div><div class="bar-track"><span style="width:${pct(progress)}%"></span></div><div class="quest-footer"><div class="avatar-stack">${members.slice(0,3).map(s=>avatar(s,true)).join('')}${members.length>3?`<small>+${members.length-3}</small>`:!members.length?'<small>Not assigned yet</small>':''}</div><div class="quest-icons"><button class="icon-button" data-action="edit-task" data-id="${t.id}" aria-label="Edit ${esc(t.title)}" title="Edit quest">${icon('edit')}</button><button class="icon-button danger" data-action="delete-task" data-id="${t.id}" aria-label="Delete ${esc(t.title)}" title="Delete quest">${icon('trash')}</button></div></div><div class="quest-bottom"><button class="text-button" data-action="task-submissions" data-id="${t.id}">View submissions ${icon('arrow')}</button>${done===assignments.length&&done>0?badge('complete','Complete'):isOverdue?badge('overdue'):''}</div></article>`;
  }).join('')}</div>`;
}
function tasksView() {
  const filter=`<select id="status-filter" class="filter-select" aria-label="Filter quests by progress"><option value="all">All quests</option><option value="active">Active quests</option><option value="complete">Completed</option><option value="overdue">Overdue</option></select><select id="priority-filter" class="filter-select" aria-label="Filter quests by priority"><option value="all">All priorities</option><option value="high">High priority</option><option value="medium">Medium priority</option><option value="low">Low priority</option></select>`;
  return heading('Quest Board','Big ambitions start with small, well-planned steps.',primaryButton('new-task','Create quest'),'MAKE THE NEXT CHAPTER COUNT')+searchToolbar('Search quests, subjects, or descriptions',filter)+`<div class="tagline-row"><span>All deadlines use Asia/Manila time (UTC+08:00).</span><span>One quest closer to your FEUture.</span></div><div id="results">${taskResults()}</div>`;
}

function filteredSubmissions() {
  const q=state.query.trim().toLowerCase();
  return state.submissions.filter(s=>(!q||[s.student_name,s.student_code,s.task_title,s.subject].join(' ').toLowerCase().includes(q)) && (!state.taskFilter||Number(s.task_id)===Number(state.taskFilter)) && (!state.studentFilter||Number(s.student_id)===Number(state.studentFilter)) && (state.filter==='all'||s.status===state.filter||(state.filter==='unsubmitted'&&!s.submitted_at))).sort((a,b)=>new Date(a.due_at)-new Date(b.due_at)||String(a.student_name).localeCompare(String(b.student_name)));
}
function submissionResults() {
  const rows=filteredSubmissions();
  if (!rows.length) return empty(state.submissions.length?'A clear checkpoint.':'No assignments at this checkpoint yet.',state.submissions.length?'No submissions match your current search and filters.':'Create a quest and assign students to start tracking their submissions.',state.submissions.length?'':'new-task','Create quest','check-square');
  return `<div class="panel table-wrap"><table class="data-table submissions-table"><caption class="sr-only">Student assignments and submission status</caption><thead><tr><th>Student</th><th>Academic quest</th><th>Deadline</th><th>Status</th><th>Submission</th></tr></thead><tbody>${rows.map(s=>`<tr><td><div class="student-cell">${avatar({id:s.student_id,name:s.student_name})}<div><strong>${esc(s.student_name)}</strong><small>${esc(s.student_code)}</small></div></div></td><td><div class="cell-stack"><span class="cell-primary">${esc(s.task_title)}</span><span class="cell-secondary">${esc(s.subject)}</span></div></td><td class="no-wrap"><span class="cell-primary">${esc(fmtDate(s.due_at))}</span><span class="cell-secondary">${esc(fmtDate(s.due_at,{hour:'numeric',minute:'2-digit'}).split(', ').slice(1).join(', ')||fmtDate(s.due_at,{hour:'numeric',minute:'2-digit'}))}</span></td><td>${badge(s.status)}</td><td><div class="table-actions"><button class="button small ${s.submitted_at?'subtle':'gold'}" data-action="record-submission" data-student="${s.student_id}" data-task="${s.task_id}" aria-label="${s.submitted_at?'Edit':'Record'} ${esc(s.student_name)} submission for ${esc(s.task_title)}">${icon(s.submitted_at?'edit':'check')}${s.submitted_at?'Edit':'Record'}</button>${s.submitted_at?`<button class="icon-button" data-action="reset-submission" data-student="${s.student_id}" data-task="${s.task_id}" aria-label="Reset ${esc(s.student_name)} submission for ${esc(s.task_title)}" title="Reset to pending">${icon('reset')}</button>`:''}</div></td></tr>`).join('')}</tbody></table></div>`;
}
function submissionsView() {
  const filters=`<select id="status-filter" class="filter-select" aria-label="Filter submissions by status"><option value="all">All statuses</option><option value="unsubmitted">All unsubmitted</option><option value="pending">Pending</option><option value="overdue">Overdue</option><option value="submitted">On time</option><option value="late">Late</option></select>`;
  const task=taskById(state.taskFilter), student=studentById(state.studentFilter);
  const chip=(task||student)?`<div class="task-filter-chip">${icon(task?'flag':'users')}<span>${esc(task?.title||student?.name)}</span><button data-action="clear-context" aria-label="Clear assignment filter">${icon('close')}</button></div>`:'';
  return heading('Submission Checkpoint','Every submission is a step forward. Keep the whole picture in view.',primaryButton('new-submission','Record submission','check'),'KEEP YOUR MOMENTUM')+searchToolbar('Search students, quests, or subjects',filters)+chip+`<div id="results">${submissionResults()}</div>`;
}

function trailResults() {
  const rows=filteredStudents();
  if (!rows.length) return empty(state.students.length?'No trails found.':'The journey begins with a student.',state.students.length?'Try searching for a different student.':'Add a student and assign a quest to begin their Tamaraw Trail.',state.students.length?'':'new-student','Add student','trail');
  return `<div class="trail-grid">${rows.map(s=>{
    const a=studentAssignments(s).sort((x,y)=>new Date(x.due_at)-new Date(y.due_at)),done=completed(a),progress=pct(s.completion_percentage);
    const overdue=a.filter(x=>x.status==='overdue').length;
    const nodes=a.slice(0,8).map((x,i)=>`<span class="trail-node ${x.submitted_at?'done ':''}${esc(x.status)}" title="${esc(x.task_title)} · ${esc(statusLabel(x.status))}" aria-label="${esc(x.task_title)}: ${esc(statusLabel(x.status))}">${x.submitted_at?icon('check'):i+1}</span>${i<Math.min(a.length,8)-1?'<span class="trail-spacer"></span>':''}`).join('');
    return `<article class="panel trail-card"><div class="trail-card-head"><div class="student-cell">${avatar(s)}<div><strong>${esc(s.name)}</strong><small>${esc(s.student_id)} · ${esc(s.course)}</small></div></div><div class="trail-percent">${prettyPct(progress)}<small>%</small></div></div><div class="trail-track" aria-label="${done} of ${a.length} quests submitted">${nodes||'<span class="muted" style="font-size:10px">No quests assigned yet.</span>'}</div><div class="trail-card-meta"><span>${done} of ${a.length} milestones complete${a.length>8?' · first 8 shown':''}</span><span>${a.filter(x=>x.status==='late').length} late</span></div><div class="bar-track"><span style="width:${pct(progress)}%"></span></div><div class="trail-card-bottom"><span class="trail-status">${icon(overdue?'clock':'spark')}${overdue?`${overdue} overdue ${overdue===1?'quest':'quests'}`:done===a.length&&a.length?'All milestones reached':a.length?'Keep the momentum going':'A fresh trail awaits'}</span><button class="text-button" data-action="student-submissions" data-id="${s.id}">View trail ${icon('arrow')}</button></div></article>`;
  }).join('')}</div>`;
}
function trailsView() {
  const completedStudents=state.students.filter(s=>{const a=studentAssignments(s);return a.length&&completed(a)===a.length;}).length;
  return heading('Tamaraw Trail','A little progress, made visible. Celebrate every milestone.',refreshButton(),'EVERY STEP HAS A STORY')+
    `<div class="trail-summary"><div class="panel trail-summary-item"><span class="trail-summary-icon">${icon('users')}</span><div><b>${state.students.length}</b><small>Individual journeys</small></div></div><div class="panel trail-summary-item"><span class="trail-summary-icon">${icon('check')}</span><div><b>${completed(state.submissions)}</b><small>Milestones completed</small></div></div><div class="panel trail-summary-item"><span class="trail-summary-icon">${icon('spark')}</span><div><b>${completedStudents}</b><small>Students at 100%</small></div></div></div>`+
    searchToolbar('Find a student’s trail by name, ID, or course')+`<div id="results">${trailResults()}</div>`;
}

function render() {
  const views={dashboard:dashboardView,students:studentsView,tasks:tasksView,submissions:submissionsView,trails:trailsView};
  $('#main-content').innerHTML=`<div class="view-enter">${views[state.view]()}</div>`;
  document.title=`${labels[state.view]} · TAMaral by QUINTAMS`;
  $('#breadcrumb-current').textContent=labels[state.view];
  $$('.nav-item').forEach(b=>{const active=b.dataset.view===state.view;b.classList.toggle('active',active);active?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current');});
  $('[data-count="students"]').textContent=state.students.length;
  $('[data-count="tasks"]').textContent=state.tasks.length;
  if ($('#status-filter')) $('#status-filter').value=state.filter;
  if ($('#priority-filter')) $('#priority-filter').value=state.priority;
  updateCount();
}
function updateCount() {
  const el=$('#result-count');
  if (!el) return;
  const count=state.view==='students'||state.view==='trails'?filteredStudents().length:state.view==='tasks'?filteredTasks().length:filteredSubmissions().length;
  const noun=state.view==='tasks'?'quest':state.view==='submissions'?'assignment':'student';
  el.textContent=`${number(count)} ${noun}${count===1?'':'s'}`;
}
function updateResults() {
  const el=$('#results');
  if (!el) return;
  el.innerHTML=({students:studentResults,tasks:taskResults,submissions:submissionResults,trails:trailResults}[state.view])();
  updateCount();
}
function navigate(view,options={}) {
  if (!labels[view]) return;
  Object.assign(state,{view,query:'',filter:options.status||'all',priority:'all',taskFilter:options.task||null,studentFilter:options.student||null});
  history.replaceState(null,'',`#${view}`);
  closeMenu();
  if (state.loaded) render();
  window.scrollTo({top:0,behavior:'instant'});
}

function openDialog(title,html,eyebrow='YOUR TAMARAW WORKSPACE') {
  lastFocus=document.activeElement;
  $('#dialog-title').textContent=title;
  $('#dialog-eyebrow').textContent=eyebrow;
  $('#dialog-content').innerHTML=html;
  dialog.showModal();
  const target=$('input:not([type="hidden"]),select,textarea',dialog);
  if (target) setTimeout(()=>target.focus(),20);
}
function closeDialog() { if (!busy) dialog.close(); }
dialog.addEventListener('close',()=>{if(lastFocus&&document.contains(lastFocus))lastFocus.focus();});
dialog.addEventListener('cancel',event=>{if(busy)event.preventDefault();});
dialog.addEventListener('click',event=>{if(event.target===dialog){const b=dialog.getBoundingClientRect();if(event.clientX<b.left||event.clientX>b.right||event.clientY<b.top||event.clientY>b.bottom)closeDialog();}});

function studentDialog(id) {
  const s=studentById(id)||{};
  openDialog(id?'Edit student':'Grow your student grove',`<p class="dialog-description">${id?'Keep this learner’s information up to date. Their assigned quests and submissions stay connected.':'A new learner. A whole world of possibilities. Add their details to begin.'}</p><form id="student-form" data-id="${id||''}"><div class="form-grid"><div class="field"><label for="student-code">Student ID <span class="required-mark">*</span></label><input id="student-code" name="student_id" minlength="3" maxlength="32" required placeholder="e.g. 2026-00001" value="${esc(s.student_id)}" autocomplete="off"></div><div class="field"><label for="student-name">Full name <span class="required-mark">*</span></label><input id="student-name" name="name" minlength="2" maxlength="100" required placeholder="e.g. Alex Rivera" value="${esc(s.name)}" autocomplete="name"></div><div class="field"><label for="student-course">Course <span class="required-mark">*</span></label><input id="student-course" name="course" maxlength="80" required placeholder="e.g. BS Information Technology" value="${esc(s.course)}"></div><div class="field"><label for="student-section">Section <span class="required-mark">*</span></label><input id="student-section" name="section" maxlength="40" required placeholder="e.g. TW01" value="${esc(s.section)}"></div><div class="field full"><label for="student-email">Email address <span>optional</span></label><input id="student-email" type="email" name="email" maxlength="120" placeholder="e.g. alex@example.com" value="${esc(s.email)}" autocomplete="email"></div></div><p class="form-note">Student IDs must be unique. Required fields are marked with an asterisk.</p><div class="form-error" role="alert"></div><div class="dialog-actions"><button class="button subtle" type="button" data-action="close-dialog">Cancel</button><button class="button gold" type="submit">${icon(id?'check':'plus')}${id?'Save changes':'Add student'}</button></div></form>`,id?'KEEP THE GROVE GROWING':'A NEW JOURNEY STARTS HERE');
}

function taskDialog(id) {
  const t=taskById(id)||{};
  const memberIds=new Set((t.student_ids||[]).map(Number));
  const defaultDue=new Date(Date.now()+86400000).toISOString();
  openDialog(id?'Refine your quest':'Create your next quest',`<p class="dialog-description">${id?'Adjust the details or assignments. Existing submissions stay connected for students who remain assigned.':'Give your next milestone a name, a deadline, and a team of learners.'}</p><form id="task-form" data-id="${id||''}"><div class="form-grid"><div class="field full"><label for="task-title">Quest title <span class="required-mark">*</span></label><input id="task-title" name="title" minlength="3" maxlength="120" required placeholder="e.g. Build something extraordinary" value="${esc(t.title)}"></div><div class="field"><label for="task-subject">Subject <span class="required-mark">*</span></label><input id="task-subject" name="subject" maxlength="80" required placeholder="e.g. CS0053" value="${esc(t.subject)}"></div><div class="field"><label for="task-priority">Priority</label><select id="task-priority" name="priority">${['low','medium','high'].map(p=>`<option value="${p}"${(t.priority||'medium')===p?' selected':''}>${p[0].toUpperCase()+p.slice(1)} priority</option>`).join('')}</select></div><div class="field full"><label for="task-due">Deadline <span class="required-mark">*</span></label><input id="task-due" name="due_at" type="datetime-local" value="${esc(dateInput(t.due_at||defaultDue))}" required><small>Asia/Manila time (UTC+08:00). A submission at the exact deadline is on time.</small></div><div class="field full"><label for="task-description">Instructions <span>optional</span></label><textarea id="task-description" name="description" maxlength="2000" rows="3" placeholder="What does success look like?">${esc(t.description)}</textarea></div></div><div class="assignment-head"><h3>Assign students <small>(<span id="assignment-selected">${memberIds.size}</span> selected)</small></h3>${state.students.length?'<button type="button" class="text-button" data-action="assign-all">Select all</button>':''}</div>${state.students.length?`<div class="assignment-list">${state.students.map(s=>`<label class="assignment-choice"><input name="student_ids" type="checkbox" value="${s.id}"${memberIds.has(Number(s.id))?' checked':''}><span>${esc(s.name)}<small>${esc(s.student_id)} · ${esc(s.section)}</small></span></label>`).join('')}</div>`:'<p class="no-data-hint">No students yet. You can save this quest now and assign students after adding them to the grove.</p>'}<p class="form-note">Unassigning a student also removes their submission for this quest.</p><div class="form-error" role="alert"></div><div class="dialog-actions"><button class="button subtle" type="button" data-action="close-dialog">Cancel</button><button class="button gold" type="submit">${icon(id?'check':'flag')}${id?'Save quest':'Create quest'}</button></div></form>`,id?'A CLEARER PATH FORWARD':'A NEW MILESTONE AWAITS');
}

function submissionDialog(studentId,taskId) {
  if (!state.submissions.length) { toast('Create a quest and assign at least one student before recording a submission.',true); return; }
  const fixed=state.submissions.find(s=>Number(s.student_id)===Number(studentId)&&Number(s.task_id)===Number(taskId));
  const selected=fixed||state.submissions.find(s=>!s.submitted_at)||state.submissions[0];
  const selection=fixed?`<input type="hidden" name="assignment" value="${selected.student_id}:${selected.task_id}"><div class="dialog-summary"><strong>${esc(selected.task_title)}</strong>${esc(selected.student_name)} · ${esc(selected.student_code)}<br><small>Deadline ${esc(fmtDateTime(selected.due_at))} · Asia/Manila</small></div>`:`<div class="field full"><label for="submission-assignment">Student and quest <span class="required-mark">*</span></label><select id="submission-assignment" name="assignment">${state.submissions.map(s=>`<option value="${s.student_id}:${s.task_id}"${s===selected?' selected':''}>${esc(s.student_name)} — ${esc(s.task_title)} (${esc(statusLabel(s.status))})</option>`).join('')}</select></div>`;
  openDialog(fixed?.submitted_at?'Update submission':'Record a milestone',`<p class="dialog-description">Capture the moment the work was submitted. The deadline determines whether it is on time or late.</p><form id="submission-form"><div class="form-grid">${selection}<div class="field full"><div class="inline-controls"><label for="submission-time">Submitted at <span class="required-mark">*</span></label><button class="text-button" type="button" data-action="submission-now">Use current time ${icon('clock')}</button></div><input id="submission-time" name="submitted_at" type="datetime-local" value="${esc(dateInput(selected.submitted_at||new Date().toISOString()))}" required><small>Asia/Manila time (UTC+08:00). Both on-time and late submissions count as completed milestones.</small></div><div class="field full"><label for="submission-note">Submission note <span>optional</span></label><textarea id="submission-note" name="note" maxlength="1000" rows="3" placeholder="e.g. Repository link or a short note">${esc(selected.note)}</textarea></div></div><div class="form-error" role="alert"></div><div class="dialog-actions"><button class="button subtle" type="button" data-action="close-dialog">Cancel</button><button class="button gold" type="submit">${icon('check')}Save submission</button></div></form>`,'ANOTHER STEP FORWARD');
}

function deleteDialog(kind,id) {
  const item=kind==='student'?studentById(id):taskById(id);
  if (!item) return;
  const name=kind==='student'?item.name:item.title;
  openDialog(kind==='student'?'Delete this student?':'Delete this quest?',`<div class="danger-symbol">${icon('trash')}</div><p class="danger-copy">You’re about to delete <strong>${esc(name)}</strong>. ${kind==='student'?'Their assignments and recorded submissions will also be permanently removed. Other students’ records will stay intact.':'All assignments and recorded submissions for this quest will also be permanently removed. Student profiles will stay intact.'}</p><p class="form-note">This action cannot be undone.</p><form id="delete-form" data-kind="${kind}" data-id="${id}"><div class="form-error" role="alert"></div><div class="dialog-actions"><button class="button subtle" type="button" data-action="close-dialog">Keep ${kind==='student'?'student':'quest'}</button><button class="button danger" type="submit">${icon('trash')}Delete ${kind==='student'?'student':'quest'}</button></div></form>`,'CONFIRM PERMANENT DELETION');
}

function resetDialog(studentId,taskId) {
  const s=state.submissions.find(a=>Number(a.student_id)===Number(studentId)&&Number(a.task_id)===Number(taskId));
  if (!s) return;
  openDialog('Reset this submission?',`<p class="danger-copy">Clear the submission timestamp and note for <strong>${esc(s.student_name)}</strong> on <strong>${esc(s.task_title)}</strong>? The assignment will remain and its status will become pending or overdue based on the deadline.</p><form id="reset-form" data-student="${s.student_id}" data-task="${s.task_id}"><div class="form-error" role="alert"></div><div class="dialog-actions"><button class="button subtle" type="button" data-action="close-dialog">Keep submission</button><button class="button gold" type="submit">${icon('reset')}Reset to pending</button></div></form>`,'A FRESH START');
}

function aboutTeamDialog() {
  const roster = [
    ['Cruzin, Renz Andrei','Project Manager'],
    ['Bagaindoc III, Antonio','Backend Developer'],
    ['Estrella, Michael Angelo','API and Database Developer'],
    ['Montes, Dessy Rose','UI/UX Designer and Frontend Developer'],
    ['Suliguin, Klark Kent','QA Tester and Documentation Lead']
  ];
  openDialog('Five Tamaraws. One FEUture.',`<div class="quintams-intro"><span class="quintams-lettermark">Q<span>5</span></span><div><p class="eyebrow">THE GROUP BEHIND TAMARAL</p><strong>QUINTAMS</strong><p>Our five-member group. One shared academic workspace.</p></div></div><p class="dialog-description">TAMaral brings our green-and-gold vision to student information, academic quests, and submission progress. We move forward as a group, one milestone at a time.</p><h3 class="team-roles-heading">Our five-member group</h3><p class="team-roles-note">Project Manager: Cruzin, Renz Andrei.</p><ol class="team-roles">${roster.map(([name,role],index)=>`<li><span>${String(index+1).padStart(2,'0')}</span><div><strong>${esc(name)}</strong><small>${esc(role)}</small></div></li>`).join('')}</ol><div class="dialog-actions"><button class="button gold" data-action="close-dialog">${icon('check')}Back to our workspace</button></div>`,'TAMARAL BY QUINTAMS');
}

function toast(message,isError=false) {
  clearTimeout(toastTimer);
  $('#toast-region').innerHTML=`<div class="toast${isError?' error':''}">${icon(isError?'alert':'check')}<span>${esc(message)}</span><button class="icon-button" data-action="close-toast" aria-label="Dismiss notification">${icon('close')}</button></div>`;
  toastTimer=setTimeout(()=>{$('#toast-region').innerHTML='';},6000);
}
function closeMenu() { $('.sidebar').classList.remove('open');$('.sidebar-shade').classList.remove('visible');$('.mobile-menu').setAttribute('aria-expanded','false'); }

document.addEventListener('click',async event=>{
  const nav=event.target.closest('[data-view]');
  if(nav){navigate(nav.dataset.view,{status:nav.dataset.status});return;}
  const button=event.target.closest('[data-action]');
  if(!button)return;
  const action=button.dataset.action;
  if(action==='about-team')aboutTeamDialog();
  else if(action==='new-student')studentDialog();
  else if(action==='edit-student')studentDialog(Number(button.dataset.id));
  else if(action==='delete-student')deleteDialog('student',Number(button.dataset.id));
  else if(action==='new-task')taskDialog();
  else if(action==='edit-task')taskDialog(Number(button.dataset.id));
  else if(action==='delete-task')deleteDialog('task',Number(button.dataset.id));
  else if(action==='new-submission')submissionDialog();
  else if(action==='record-submission')submissionDialog(Number(button.dataset.student),Number(button.dataset.task));
  else if(action==='reset-submission')resetDialog(Number(button.dataset.student),Number(button.dataset.task));
  else if(action==='close-dialog')closeDialog();
  else if(action==='task-submissions')navigate('submissions',{task:Number(button.dataset.id)});
  else if(action==='student-submissions')navigate('submissions',{student:Number(button.dataset.id)});
  else if(action==='clear-context'){state.taskFilter=null;state.studentFilter=null;render();}
  else if(action==='close-toast'){$('#toast-region').innerHTML='';clearTimeout(toastTimer);}
  else if(action==='submission-now')$('#submission-time').value=dateInput();
  else if(action==='assign-all'){
    const inputs=$$('input[name="student_ids"]',dialog),all=inputs.every(x=>x.checked);
    inputs.forEach(x=>x.checked=!all);button.textContent=all?'Select all':'Clear selection';$('#assignment-selected').textContent=inputs.filter(x=>x.checked).length;
  }
  else if(action==='retry'||action==='refresh'){
    button.disabled=true;
    const ok=await loadData();
    if(button.isConnected)button.disabled=false;
    if(ok&&action==='refresh')toast('Workspace refreshed. You’re up to date.');
  }
  else if(action==='toggle-menu'){
    const open=$('.sidebar').classList.toggle('open');$('.sidebar-shade').classList.toggle('visible',open);button.setAttribute('aria-expanded',String(open));
  }
  else if(action==='close-menu')closeMenu();
});

document.addEventListener('input',event=>{
  if(event.target.id==='view-search'){state.query=event.target.value;updateResults();}
});
document.addEventListener('change',event=>{
  if(event.target.id==='status-filter'){state.filter=event.target.value;updateResults();}
  if(event.target.id==='priority-filter'){state.priority=event.target.value;updateResults();}
  if(event.target.name==='student_ids'){
    const inputs=$$('input[name="student_ids"]',dialog),count=inputs.filter(x=>x.checked).length;
    $('#assignment-selected').textContent=count;
    const allButton=$('[data-action="assign-all"]',dialog);if(allButton)allButton.textContent=count===inputs.length?'Clear selection':'Select all';
  }
  if(event.target.id==='submission-assignment'){
    const [student,task]=event.target.value.split(':').map(Number);
    const s=state.submissions.find(x=>Number(x.student_id)===student&&Number(x.task_id)===task);
    if(s){$('#submission-time').value=dateInput(s.submitted_at||new Date().toISOString());$('#submission-note').value=s.note||'';}
  }
});

document.addEventListener('submit',async event=>{
  const form=event.target;
  if(!['student-form','task-form','submission-form','delete-form','reset-form'].includes(form.id))return;
  event.preventDefault();
  if(busy||!form.reportValidity())return;
  busy=true;
  const buttons=$$('button',dialog);buttons.forEach(b=>b.disabled=true);
  const errorEl=$('.form-error',form);errorEl.textContent='';
  const data=new FormData(form);
  let path,method,body,message;
  try{
    if(form.id==='student-form'){
      body=Object.fromEntries(['student_id','name','course','section','email'].map(k=>[k,String(data.get(k)||'').trim()]));
      path=`/api/students${form.dataset.id?'/'+form.dataset.id:''}`;method=form.dataset.id?'PUT':'POST';message=form.dataset.id?'Student details updated.':'A new learner has joined the grove.';
    }else if(form.id==='task-form'){
      body=Object.fromEntries(['title','subject','description','priority'].map(k=>[k,String(data.get(k)||'').trim()]));
      body.due_at=isoInput(String(data.get('due_at')));body.student_ids=data.getAll('student_ids').map(Number);
      path=`/api/tasks${form.dataset.id?'/'+form.dataset.id:''}`;method=form.dataset.id?'PUT':'POST';message=form.dataset.id?'Quest updated. Keep moving forward.':'Your next quest is ready to begin.';
    }else if(form.id==='submission-form'){
      const [student_id,task_id]=String(data.get('assignment')).split(':').map(Number);
      body={student_id,task_id,submitted_at:isoInput(String(data.get('submitted_at'))),note:String(data.get('note')||'').trim()};
      path='/api/submissions';method='PUT';message='Milestone recorded. Another step forward.';
    }else if(form.id==='delete-form'){
      path=`/api/${form.dataset.kind==='student'?'students':'tasks'}/${form.dataset.id}`;method='DELETE';message=form.dataset.kind==='student'?'Student and linked assignments deleted.':'Quest and linked submissions deleted.';
    }else{
      path='/api/submissions';method='PUT';body={student_id:Number(form.dataset.student),task_id:Number(form.dataset.task),submitted_at:null,note:''};message='Submission reset. The assignment is ready for a fresh start.';
    }
    await api(path,{method,...(body?{body:JSON.stringify(body)}:{})});
    busy=false;
    dialog.close();
    const ok=await loadData();
    if(ok)toast(message);else toast(`${message} Refresh the workspace to see the latest data.`,true);
  }catch(error){
    errorEl.textContent=error.message;
    errorEl.tabIndex=-1;errorEl.focus();
  }finally{
    busy=false;buttons.forEach(b=>b.disabled=false);
  }
});

window.addEventListener('hashchange',()=>{const view=location.hash.slice(1);if(labels[view]&&view!==state.view)navigate(view);});
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&!dialog.open)closeMenu();});
function updateClock(){ $('#workspace-date').textContent=new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Manila',month:'short',day:'numeric',year:'numeric'}).format(new Date()); }
updateClock();
setInterval(updateClock,60000);
setInterval(()=>{if(!dialog.open&&!busy)loadData({quiet:true});},60000);
loadData();
