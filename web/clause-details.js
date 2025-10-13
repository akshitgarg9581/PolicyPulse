async function loadComments() {
  // Get clause ID
  const urlParams = new URLSearchParams(window.location.search);
  const provision = urlParams.get("provision") || localStorage.getItem("selectedProvision");
  
  // Update page title
  document.getElementById("provision-title").textContent = `Analysis for ${provision}`;

  try {
    // Load both comments and provision data
    let commentsResponse, provisionResponse;
    
    try {
      commentsResponse = await fetch("/api/individual-comments");
      provisionResponse = await fetch("/api/provision-summary");
    } catch (apiError) {
      console.log("API not available, trying direct file access...");
      commentsResponse = await fetch("individual_comments.json");
      provisionResponse = await fetch("provision_summary.json");
    }
    
    if (!commentsResponse.ok || !provisionResponse.ok) {
      throw new Error(`HTTP error! status: ${commentsResponse.status || provisionResponse.status}`);
    }
    
    const baseComments = await commentsResponse.json();
    const provisionData = await provisionResponse.json();
    
    // Merge Firestore delta comments
    let delta = [];
    try {
      const { fetchCommentsDelta } = await import('./comments.js');
      delta = await fetchCommentsDelta();
    } catch (e) {
      console.warn('Delta comments unavailable on details page:', e);
    }
    const allComments = baseComments.concat(delta);
    
    // Find the specific provision data
    const provisionInfo = provisionData.provision_analysis?.find(p => p.provision_number === provision);
    
    // Render provision summary using merged comments to reflect live counts
    const provisionComments = allComments.filter(c => c.provision_number === provision);
    renderProvisionSummary(provisionInfo, provisionComments);

    // Use merged comments for this provision
    const comments = provisionComments;

    const container = document.getElementById("comments-container");
    container.innerHTML = "";

    if (!comments.length) {
      container.innerHTML = `<p class="placeholder">No comments found for ${provision}</p>`;
      return;
    }

    // Build cards for each comment
    comments.forEach((c, idx) => {
      const card = document.createElement("div");
      card.className = "hot-card";
      const sentimentClass = c.sentiment.toLowerCase();
      card.innerHTML = `
        <div class="title">
          <strong>${c.stakeholder_type}</strong>
          <div style="flex:1"></div>
          <span class="tag ${sentimentClass}">${c.sentiment}</span>
        </div>
        <div class="stat">Comment #${idx + 1}</div>
        <p>${c.comment_text}</p>
        <div class="key-concerns">
          <span class="concern-pill">Provision: ${c.provision_number}</span>
        </div>
      `;
      container.appendChild(card);
    });
  } catch (error) {
    console.error("Error loading comments:", error);
    const container = document.getElementById("comments-container");
    container.innerHTML = `<p class="placeholder" style="color: #ff6b6b;">Error loading comments. Please ensure the backend is running.</p>`;
  }
}

function renderProvisionSummary(provisionInfo, provisionComments) {
  if (!provisionInfo) {
    document.getElementById("provision-stats").innerHTML = "No data available for this provision.";
    document.getElementById("provision-recommendations").innerHTML = "No recommendations available.";
    return;
  }
  
  // Update urgency badge
  const urgencyElement = document.getElementById("provision-urgency");
  const urgency = provisionInfo.urgency_level || 'medium';
  urgencyElement.textContent = `${urgency.charAt(0).toUpperCase() + urgency.slice(1)} Urgency`;
  urgencyElement.className = `urgency-badge ${urgency}`;
  
  // Recompute stats from merged comments so counts reflect Firestore deltas
  const total = (provisionComments || []).length;
  const neg = (provisionComments || []).filter(c => c.sentiment === 'NEGATIVE').length;
  const pos = (provisionComments || []).filter(c => c.sentiment === 'POSITIVE').length;
  const negative_percentage = total ? (neg/total)*100 : (provisionInfo.negative_percentage || 0);
  const positive_percentage = total ? (pos/total)*100 : (provisionInfo.positive_percentage || 0);
  const final_controversy_score = (total * 0.2) + (negative_percentage * 0.8);

  // Render statistics
  const statsElement = document.getElementById("provision-stats");
  statsElement.innerHTML = `
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 16px;">
      <div class="stat-card">
        <div class="stat-number">${total || provisionInfo.comment_volume || 0}</div>
        <div class="stat-label">Total Comments</div>
      </div>
      <div class="stat-card">
        <div class="stat-number">${Math.round(negative_percentage || 0)}%</div>
        <div class="stat-label">Negative</div>
      </div>
      <div class="stat-card">
        <div class="stat-number">${Math.round(positive_percentage || 0)}%</div>
        <div class="stat-label">Positive</div>
      </div>
      <div class="stat-card">
        <div class="stat-number">${(final_controversy_score || provisionInfo.final_controversy_score || 0).toFixed(1)}</div>
        <div class="stat-label">Controversy Score</div>
      </div>
    </div>
  `;
  
  // Render AI recommendations
  const recommendationsElement = document.getElementById("provision-recommendations");
  if (provisionInfo.ai_recommendations && provisionInfo.ai_recommendations.length > 0) {
    recommendationsElement.innerHTML = provisionInfo.ai_recommendations.map((rec, idx) => `
      <div class="recommendation-item">
        <div class="recommendation-number">${idx + 1}</div>
        <div class="recommendation-text">${rec}</div>
      </div>
    `).join('');
  } else {
    recommendationsElement.innerHTML = '<p style="color: var(--text-muted);">No AI recommendations available for this provision.</p>';
  }
}

document.addEventListener("DOMContentLoaded", loadComments);
