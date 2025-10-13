// app.js — updated to load external JSON files

// ---------- DOM references ----------
const stakeholderSelect = document.getElementById("stakeholderFilter");
const urgencySelect = document.getElementById("urgencyFilter");
const worklistTableBody = document.querySelector("#worklistTable tbody");
const hotClausesContainer = document.getElementById("hot-clauses");
const inboxContent = document.getElementById("inboxContent");
const runAnalysisBtn = document.getElementById("runAnalysisBtn");
const exportCsvBtn = document.getElementById("exportCsvBtn");
const exportPdfBtn = document.getElementById("exportPdfBtn");
const addCommentBtn = document.getElementById("addCommentBtn");

// AI Insights button
const aiInsightsBtn = document.getElementById("aiInsightsBtn");

// Logout button
const logoutBtn = document.getElementById("logoutBtn");

let clauses = [];
let individualComments = [];
let deltaComments = [];
let sentimentChart = null;
let overallAISummary = null;

// ---------- Utilities ----------
function controversyScore(c){
  return c.final_controversy_score || c.controversy_score || (c.comment_volume * (c.negative_percentage/100));
}

function formatPct(n){ return (n*100).toFixed(0) + "%"; }

// ---------- Renderers ----------
function renderHotClauses(filteredClauses){
  const top3 = [...filteredClauses].sort((a,b)=>controversyScore(b)-controversyScore(a)).slice(0,3);
  hotClausesContainer.innerHTML = "";
  top3.forEach(c=>{
    const negPct = formatPct((c.negative_comments||0)/(c.comment_volume||1));
    const urgencyLevel = c.urgency_level || 'medium';
    const urgencyClass = urgencyLevel.toLowerCase();
    
    const card = document.createElement("div");
    card.className = "hot-card";
    card.innerHTML = `
      <div class="title">
        <span class="tag">🔥 Hot</span>
        <div style="flex:1"></div>
        <div class="urgency-indicator ${urgencyClass}">
          <i class="fas fa-exclamation-triangle"></i>
          ${urgencyLevel}
        </div>
        <div class="tag">${c.provision_number}</div>
      </div>
      <div class="stat">${negPct} Negative • ${c.comment_volume} Comments</div>
      <div>Key Concern: <strong>${(c.key_concerns||[])[0] || "—"}</strong></div>
      <div style="display:flex;gap:8px;margin-top:8px">
        <button class="btn-view" data-provision="${c.provision_number}">
          <i class="fas fa-eye"></i> View Details
        </button>
        <div style="align-self:center;color:var(--muted);font-size:13px">Controversy: <strong>${controversyScore(c).toFixed(1)}</strong></div>
      </div>
    `;
    hotClausesContainer.appendChild(card);
  });
}

function renderTable(filteredClauses){
  const rows = [...filteredClauses].sort((a,b)=>controversyScore(b)-controversyScore(a));
  worklistTableBody.innerHTML = "";
  rows.forEach(c=>{
    const negPct = Math.round(c.negative_percentage||0);
    const neuPct = Math.round(100 - (c.negative_percentage||0) - (c.positive_percentage||0));
    const posPct = Math.round(c.positive_percentage||0);

    const miniBar = `
      <div class="mini-bar" title="Neg:${negPct}% Neu:${neuPct}% Pos:${posPct}%">
        <i class="neg" style="width:${negPct}%"></i>
        <i class="neu" style="width:${neuPct}%"></i>
        <i class="pos" style="width:${posPct}%"></i>
      </div>
    `;
    
    const concernsHtml = (c.key_concerns||[]).slice(0,3).map(k=>`<span class="concern-pill">${k}</span>`).join("");
    
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${c.provision_number}</strong></td>
      <td>${c.comment_volume}</td>
      <td>${miniBar}</td>
      <td><div class="key-concerns">${concernsHtml}</div></td>
      <td>${controversyScore(c).toFixed(1)}</td>
      <td><button class="btn-view" data-provision="${c.provision_number}">View Details</button></td>
    `;
    worklistTableBody.appendChild(tr);
  });

  // inside renderHotClauses and renderTable, change button listener:
  document.querySelectorAll(".btn-view").forEach(btn => {
    btn.addEventListener("click", e => {
      const provision = e.currentTarget.dataset.provision;
      // store the provision in localStorage for the details page
      localStorage.setItem("selectedProvision", provision);
      window.location.href = `clause-details.html?provision=${encodeURIComponent(provision)}`;
    });
  });
}

function renderSentimentChart(filteredClauses){
  const total = filteredClauses.reduce((acc,c)=>({
    pos: acc.pos + (c.positive_comments||0),
    neg: acc.neg + (c.negative_comments||0),
    neu: acc.neu + (c.neutral_comments||0)
  }), {pos:0,neg:0,neu:0});
  const grand = total.pos + total.neg + total.neu || 1;
  const labels = ["Negative","Positive","Neutral"];
  const data = [total.neg/grand, total.pos/grand, total.neu/grand].map(v=>Math.round(v*100));
  const ctx = document.getElementById("sentimentChart").getContext("2d");
  if(sentimentChart) sentimentChart.destroy();
  sentimentChart = new Chart(ctx, {
    type: 'doughnut',
    data:{
      labels: labels,
      datasets:[{
        data: data,
        backgroundColor: ['#ff6b6b','#33d69f','#cbd5e1'],
        borderWidth:0
      }]
    },
    options:{
      responsive: true,
      maintainAspectRatio: false,
      plugins:{
        legend:{position:'bottom',labels:{color:'#cbd5e1', font: {size: 14}}},
        tooltip:{callbacks:{
          label: ctx=>{
            return `${ctx.label}: ${ctx.parsed}%`;
          }
        }}
      },
      elements:{arc:{borderWidth:0}}
    }
  });
}

function renderWordCloud(){
  const text = individualComments.concat(deltaComments).map(c=>c.comment_text).join(" ");
  const stopwords = new Set(['the','and','on','of','is','a','to','in','for','with','be','it','are','this','that','as','an','by','or','from']);
  const words = text.toLowerCase().split(/\W+/).filter(Boolean).filter(w=>!stopwords.has(w));
  const freq = {};
  words.forEach(w=>freq[w]= (freq[w]||0)+1);
  const list = Object.entries(freq).map(([w,c])=>[w,c*10]);
  const wordcloudElement = document.getElementById("wordcloud");
  WordCloud(wordcloudElement, {
    list,
    gridSize: Math.round(16 * wordcloudElement.offsetWidth / 1024),
    weightFactor: (size) => Math.pow(size,1.1),
    rotateRatio: 0.25,
    rotationSteps: 2,
    backgroundColor: '#0b1220',
    color: function(word){
      if(word.includes('penalty')||word.includes('burden')||word.includes('compliance')) return '#ff6b6b';
      return '#94a3b8';
    }
  });
}

function openSmartInbox(provisionNumber){
  const combined = individualComments.concat(deltaComments);
  const provisionComments = combined.filter(c=>c.provision_number===provisionNumber);
  if(provisionComments.length === 0){
    inboxContent.innerHTML = `<p>No comments for ${provisionNumber}</p>`;
    return;
  }
  const html = `
    <h3>${provisionNumber} — ${provisionComments.length} comments</h3>
    <ul>
      ${provisionComments.map(c=>`<li>[${c.stakeholder_type}] "${c.comment_text}" — ${c.sentiment}</li>`).join("")}
    </ul>
  `;
  inboxContent.innerHTML = html;
}


// ---------- Filtering ----------
function filterByStakeholder(stakeholder){
  const combined = individualComments.concat(deltaComments);

  function buildClauseStats(baseClause, comments){
    const total = comments.length || 0;
    const neg = comments.filter(ic => ic.sentiment === "NEGATIVE").length;
    const pos = comments.filter(ic => ic.sentiment === "POSITIVE").length;
    const neu = comments.filter(ic => ic.sentiment === "NEUTRAL").length;
    const negative_percentage = total ? (neg/total)*100 : 0;
    const positive_percentage = total ? (pos/total)*100 : 0;
    const final_controversy_score = (total * 0.2) + (negative_percentage * 0.8);
    return {
      provision_number: baseClause.provision_number,
      comment_volume: total,
      negative_comments: neg,
      positive_comments: pos,
      neutral_comments: neu,
      negative_percentage,
      positive_percentage,
      final_controversy_score,
      ai_recommendations: baseClause.ai_recommendations,
      urgency_level: baseClause.urgency_level,
      key_concerns: baseClause.key_concerns,
      main_themes: baseClause.main_themes
    };
  }

  if(stakeholder === "All Stakeholders"){
    return clauses.map(base => {
      const provComments = combined.filter(ic => ic.provision_number === base.provision_number);
      return buildClauseStats(base, provComments);
    });
  }

  return clauses.map(base => {
    const provComments = combined.filter(ic => ic.provision_number === base.provision_number && ic.stakeholder_type === stakeholder);
    if(provComments.length === 0) return null;
    return buildClauseStats(base, provComments);
  }).filter(Boolean);
}

function filterByUrgency(clauses, urgency) {
  if (urgency === "All Levels") return clauses;
  return clauses.filter(c => (c.urgency_level || 'medium').toLowerCase() === urgency.toLowerCase());
}


// ---------- Export functions ----------
function downloadCSV(rows, filename='priority_worklist.csv'){
  const headers = ['Clause','Total Comments','Pct Negative','Pct Positive','Pct Neutral','Key Concerns','ControversyScore'];
  const lines = [headers.join(',')];
  rows.forEach(c=>{
    const line = [
      `"${c.provision_number}"`,
      c.comment_volume,
      (c.negative_percentage||0).toFixed(3),
      (c.positive_percentage||0).toFixed(3),
      (c.neutral_comments||0).toFixed(3),
      `"${(c.top_concerns||[]).slice(0,3).join(';')}"`,
      controversyScore(c).toFixed(3)
    ].join(',');
    lines.push(line);
  });
  const blob = new Blob([lines.join('\n')], {type:'text/csv;charset=utf-8;'});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = filename;
  document.body.appendChild(a); a.click(); a.remove();
  URL.revokeObjectURL(url);
}

async function exportPdf(rows){
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF({unit:'pt', format:'a4'});
  doc.setFontSize(14);
  doc.text('Priority Worklist Report', 40, 50);
  doc.setFontSize(10);
  doc.text(`Generated: ${new Date().toLocaleString()}`, 40, 66);
  let y = 90;
  doc.setFontSize(9);
  doc.text('Clause', 40, y); doc.text('Comments',140,y); doc.text('Neg%',200,y); doc.text('Controversy',260,y);
  y += 12;
  rows.forEach(c=>{
    if(y>750){ doc.addPage(); y=40; }
    doc.text(c.provision_number,40,y);
    doc.text(String(c.comment_volume),140,y);
    doc.text(formatPct((c.negative_percentage||0)/100),200,y);
    doc.text(String(controversyScore(c).toFixed(1)),260,y);
    y += 12;
  });
  doc.save('priority_worklist_report.pdf');
}

// ---------- Main update ----------
function updateDashboard(){
  console.log("Updating dashboard...");
  console.log("Clauses available:", clauses.length);
  
  const stakeholder = stakeholderSelect.value;
  const urgency = urgencySelect.value;
  let filtered = filterByStakeholder(stakeholder);
  filtered = filterByUrgency(filtered, urgency);
  
  console.log("Filtered clauses:", filtered.length);
  
  renderHotClauses(filtered);
  renderTable(filtered);
  renderSentimentChart(filtered);
  renderWordCloud();
}

// ---------- Events ----------
stakeholderSelect.addEventListener("change", ()=> updateDashboard());
urgencySelect.addEventListener("change", ()=> updateDashboard());

runAnalysisBtn.addEventListener("click", async ()=>{
  // Simple cooldown to reduce GROQ calls
  if(runAnalysisBtn.dataset.cooldown === '1'){
    alert('Please wait before running analysis again.');
    return;
  }
  runAnalysisBtn.textContent = "Running Analysis...";
  runAnalysisBtn.disabled = true;
  runAnalysisBtn.dataset.cooldown = '1';
  
  try {
    const response = await fetch("/api/run-analysis", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      }
    });
    
    const result = await response.json();
    
    if (result.status === "success") {
      // Reload data after successful analysis
      await loadData();
      alert("Analysis completed successfully! Data has been updated.");
    } else {
      alert(`Analysis failed: ${result.message}`);
    }
  } catch (error) {
    console.error("Error running analysis:", error);
    alert("Error running analysis. Please check the console for details.");
  } finally {
    runAnalysisBtn.textContent = "Run Analysis";
    runAnalysisBtn.disabled = false;
    // 2-minute cooldown
    setTimeout(()=>{ runAnalysisBtn.dataset.cooldown = '0'; }, 120000);
  }
});

exportCsvBtn.addEventListener("click", ()=>{
  const filtered = filterByStakeholder(stakeholderSelect.value);
  downloadCSV(filtered);
});
exportPdfBtn.addEventListener("click", ()=>{
  const filtered = filterByStakeholder(stakeholderSelect.value);
  exportPdf(filtered);
});

// ---------- Fetch data ----------
async function loadData(){
  try {
    console.log("Starting data load...");
    
    // Try API endpoints first, fallback to direct files
    let provResp, indResp;
    
    try {
      console.log("Trying API endpoints...");
      provResp = await fetch("/api/provision-summary");
      indResp = await fetch("/api/individual-comments");
    } catch (apiError) {
      console.log("API not available, trying direct file access...");
      provResp = await fetch("provision_summary.json");
      indResp = await fetch("individual_comments.json");
    }
    
    if (!provResp.ok || !indResp.ok) {
      throw new Error(`HTTP error! status: ${provResp.status || indResp.status}`);
    }
    
    const provJson = await provResp.json();
    const indJson = await indResp.json();

    console.log("Data loaded:", { 
      provisions: provJson.provision_analysis?.length || 0, 
      comments: indJson?.length || 0 
    });

    clauses = provJson.provision_analysis || [];
    individualComments = indJson || [];

    // Load Firestore delta comments (module import)
    try {
      const { fetchCommentsDelta } = await import('./comments.js');
      deltaComments = await fetchCommentsDelta();
      console.log("Delta comments:", deltaComments.length);
    } catch (e) {
      console.warn("Delta comments not available:", e);
      deltaComments = [];
    }
    
    console.log("Clauses:", clauses.length, "Comments:", individualComments.length);
    
    updateDashboard();
  } catch (error) {
    console.error("Error loading data:", error);
    // Show error message to user
    document.querySelector("#worklistTable tbody").innerHTML = 
      '<tr><td colspan="6" style="text-align: center; color: #ff6b6b;">Error loading data. Please ensure the backend is running.</td></tr>';
    
    // Also show error in hot clauses
    document.getElementById("hot-clauses").innerHTML = 
      '<div class="hot-card"><p style="color: #ff6b6b;">Error loading data. Please check console for details.</p></div>';
  }
}

// AI Insights button event
aiInsightsBtn.addEventListener("click", () => {
  window.location.href = "ai-insights.html";
});

// Add Comment button shows modal (handled in comments.js), no-op here
if(addCommentBtn){
  addCommentBtn.addEventListener("click", ()=>{});
}

// Listen to deltas update to refresh dashboard without GROQ
window.addEventListener('comments-delta-updated', async ()=>{
  try{
    const { fetchCommentsDelta } = await import('./comments.js');
    deltaComments = await fetchCommentsDelta();
    updateDashboard();
  }catch(e){ console.warn('Failed to refresh deltas', e); }
});

// Logout button event
logoutBtn.addEventListener("click", async () => {
  try {
    const response = await fetch('/api/auth/logout', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    
    if (response.ok) {
      // Redirect to login page
      window.location.href = '/login';
    } else {
      alert('Logout failed. Please try again.');
    }
  } catch (error) {
    console.error('Logout error:', error);
    // Still redirect even if API call fails
    window.location.href = '/login';
  }
});

// Load data and show fallback if needed
loadData().catch(() => {
  console.log("Data loading failed, showing fallback content");
  // Show fallback content
  document.getElementById("hot-clauses").innerHTML = `
    <div class="hot-card">
      <div class="title">
        <span class="tag">⚠️</span>
        <div style="flex:1"></div>
        <div class="tag">No Data</div>
      </div>
      <div class="stat">Please run analysis first</div>
      <div>Click "Run Analysis" button to generate data</div>
    </div>
  `;
  
  document.querySelector("#worklistTable tbody").innerHTML = `
    <tr>
      <td colspan="6" style="text-align: center; color: var(--text-muted);">
        No data available. Please click "Run Analysis" to generate policy analysis.
      </td>
    </tr>
  `;
});
