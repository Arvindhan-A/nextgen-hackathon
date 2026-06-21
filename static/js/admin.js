let allData=[];
function check(){
  const pw=document.getElementById('pw').value;
  if(pw==='gokul@007'){
    document.getElementById('gate').style.display='none';
    document.getElementById('app').style.display='block';
    loadData();
  }else{
    document.getElementById('pwerr').style.display='block';
    document.getElementById('pw').value='';
    document.getElementById('pw').focus();
  }
}
function initials(name){
  return (name||'?').split(' ').map(function(w){return w[0]}).join('').substring(0,2).toUpperCase();
}
async function loadData(){
  var c=document.getElementById('cards'),s=document.getElementById('stats');
  try{
    var r=await fetch('/api/registrations');
    var d=await r.json();
    allData=d||[];
    renderStats();
    renderCards(allData);
  }catch(e){
    c.innerHTML='<div class="no-data"><div class="icon"><svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg></div><div>Error loading data.</div></div>';
  }
}
function renderStats(){
  var d=allData,s=document.getElementById('stats');
  var totalTeams=0,schoolTeams=0,individualTeams=0,totalMembers=0;
  var schoolSet={};
  for(var i=0;i<d.length;i++){
    var r=d[i];
    if(r.school_name&&r.reg_type==='school')schoolSet[r.school_name.toLowerCase()]=1;
    var teams=r.teams||[];
    for(var j=0;j<teams.length;j++){
      totalTeams++;
      var members=teams[j].members||[];
      totalMembers+=members.length;
      if(r.reg_type==='school'){schoolTeams++}else{individualTeams++}
    }
  }
  var schoolCount=Object.keys(schoolSet).length;
  s.innerHTML='<div class="stat-card"><div class="num">'+totalTeams+'</div><div class="label">Total Teams</div></div><div class="stat-card"><div class="num">'+totalMembers+'</div><div class="label">Participants</div></div><div class="stat-card"><div class="num">'+schoolCount+'</div><div class="label">Schools</div></div><div class="stat-card"><div class="num">'+individualTeams+'</div><div class="label">Individual</div></div>';
}
function renderCards(data){
  var c=document.getElementById('cards');
  if(!data.length){
    c.innerHTML='<div class="no-data"><div class="icon"><svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M16 4h2a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2h2"/><rect x="8" y="2" width="8" height="4" rx="1" ry="1"/></svg></div><div>No registrations yet.</div></div>';
    return;
  }
  var html='';
  for(var i=0;i<data.length;i++){
    var r=data[i];
    var b=r.reg_type==='school'?'<span class="badge badge-school">School</span>':'<span class="badge badge-individual">Individual</span>';
    var dt=r.created_at?new Date(r.created_at).toLocaleString('en-IN',{day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'}):'-';
    var contacts='';
    if(r.school_email)contacts+='<div class="contact-item"><div class="cl">School Email</div><div class="cv">'+r.school_email+'</div></div>';
    if(r.school_phone)contacts+='<div class="contact-item"><div class="cl">School Phone</div><div class="cv">'+r.school_phone+'</div></div>';
    var teams=r.teams||[];
    var teamsHtml='';
    var totalMembers=0;
    for(var j=0;j<teams.length;j++){
      var t=teams[j];
      var members=t.members||[];
      totalMembers+=members.length;
      var membersHtml='';
      for(var k=0;k<members.length;k++){
        var m=members[k];
        var roleTag=k===0?'<span class="role-tag">LEAD</span>':'';
        var classTag=m.class?'<span class="class-tag">Class '+m.class+'</span>':'';
        var detail=(m.email||'')+(m.phone?' &middot; '+m.phone:'');
        membersHtml+='<div class="member-row"><div class="avatar">'+initials(m.name)+'</div><div class="member-info"><div class="name">'+(m.name||'Unknown')+'</div><div class="detail">'+detail+'</div></div>'+roleTag+classTag+'</div>';
      }
      teamsHtml+='<div class="team-block"><div class="team-title"><div class="team-name">'+(t.team_name||'Team '+(j+1))+'</div><div class="team-count">'+members.length+' member'+(members.length!==1?'s':'')+'</div></div>'+membersHtml+'</div>';
    }
    var teamWord=teams.length!==1?'teams':'team';
    var memberWord=totalMembers!==1?'members':'member';
    html+='<div class="reg-card" id="reg-'+r.id+'">';
    html+='<div class="reg-header" onclick="toggleCard('+r.id+')">';
    html+='<div class="reg-num">'+(i+1)+'</div>';
    html+='<div class="reg-info"><div class="school">'+(r.school_name||'Individual Registration')+'</div>';
    html+='<div class="meta">'+b+'<span>&middot;</span><span>'+teams.length+' '+teamWord+'</span><span>&middot;</span><span>'+totalMembers+' '+memberWord+'</span><span>&middot;</span><span>'+dt+'</span></div></div>';
    html+='<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg></div>';
    html+='<div class="reg-expand"><div class="contact-grid">'+contacts+'</div>'+teamsHtml+'</div></div>';
  }
  c.innerHTML=html;
}
function toggleCard(id){
  var el=document.getElementById('reg-'+id);
  if(el)el.classList.toggle('open');
}
function filterData(){
  var q=document.getElementById('search').value.toLowerCase();
  if(!q){renderCards(allData);return}
  var filtered=[];
  for(var i=0;i<allData.length;i++){
    var r=allData[i];
    var match=false;
    if((r.school_name||'').toLowerCase().indexOf(q)!==-1)match=true;
    if((r.school_email||'').toLowerCase().indexOf(q)!==-1)match=true;
    var teams=r.teams||[];
    for(var j=0;j<teams.length;j++){
      if((teams[j].team_name||'').toLowerCase().indexOf(q)!==-1)match=true;
      var members=teams[j].members||[];
      for(var k=0;k<members.length;k++){
        if((members[k].name||'').toLowerCase().indexOf(q)!==-1)match=true;
        if((members[k].email||'').toLowerCase().indexOf(q)!==-1)match=true;
      }
    }
    if(match)filtered.push(r);
  }
  renderCards(filtered);
}
function exportCSV(){
  if(!allData.length)return;
  var lines=['Reg ID,Type,School Name,School Email,School Phone,Team Name,Member Name,Member Email,Member Phone,Class,Role,Registered At'];
  for(var i=0;i<allData.length;i++){
    var r=allData[i];
    var teams=r.teams||[];
    for(var j=0;j<teams.length;j++){
      var t=teams[j];
      var members=t.members||[];
      for(var k=0;k<members.length;k++){
        var m=members[k];
        var role=k===0?'Lead':'Member';
        var row=[r.id,r.reg_type,r.school_name||'',r.school_email||'',r.school_phone||'',t.team_name||'',m.name||'',m.email||'',m.phone||'',m.class||'',role,r.created_at||''];
        lines.push('"'+row.join('","')+'"');
      }
    }
  }
  var blob=new Blob([lines.join('\n')],{type:'text/csv'});
  var a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  a.download='registrations.csv';
  a.click();
}
loadData();