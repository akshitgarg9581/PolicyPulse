// AI Insights Page JavaScript

// DOM references
const executiveSummaryText = document.getElementById("executive-summary-text");
const prioritiesList = document.getElementById("priorities-list");
const overallUrgency = document.getElementById("overall-urgency");
const recommendationsGrid = document.getElementById("recommendations-grid");

let overallAISummary = null;
let clauses = [];

// Load AI insights data
async function loadAIInsights() {
  try {
    // Try API endpoint first, fallback to direct file
    let response;
    try {
      response = await fetch("/api/provision-summary");
    } catch (apiError) {
      console.log("API not available, trying direct file access...");
      response = await fetch("provision_summary.json");
    }
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    overallAISummary = data;
    clauses = data.provision_analysis || [];
    
    // Render AI insights
    renderAIInsights(data);
    renderRecommendations();
    
  } catch (error) {
    console.error("Error loading AI insights:", error);
    executiveSummaryText.textContent = "Error loading AI insights. Please ensure the backend is running.";
    recommendationsGrid.innerHTML = '<p class="placeholder" style="color: #ff6b6b;">Error loading recommendations.</p>';
  }
}

// Render AI insights
function renderAIInsights(data) {
  if (!data.overall_ai_summary) return;
  
  const summary = data.overall_ai_summary;
  
  // Update executive summary
  if (executiveSummaryText) {
    executiveSummaryText.textContent = summary.executive_summary || "No summary available";
  }
  
  // Update urgency badge
  if (overallUrgency) {
    const urgency = summary.urgency_assessment || 'medium';
    overallUrgency.textContent = `${urgency.charAt(0).toUpperCase() + urgency.slice(1)} Urgency`;
    overallUrgency.className = `urgency-badge ${urgency}`;
  }
  
  // Update government priorities
  if (prioritiesList && summary.top_5_government_priorities) {
    prioritiesList.innerHTML = summary.top_5_government_priorities.map(priority => 
      `<li>${priority}</li>`
    ).join('');
  }
}

// Render AI recommendations
function renderRecommendations() {
  if (!clauses || clauses.length === 0) {
    recommendationsGrid.innerHTML = '<p class="placeholder">No recommendations available.</p>';
    return;
  }
  
  recommendationsGrid.innerHTML = '';
  
  clauses.forEach(clause => {
    if (!clause.ai_recommendations || clause.ai_recommendations.length === 0) return;
    
    const card = document.createElement("div");
    card.className = "recommendation-card";
    
    const urgencyLevel = clause.urgency_level || 'medium';
    const urgencyClass = urgencyLevel.toLowerCase();
    
    card.innerHTML = `
      <div class="recommendation-header">
        <h3>${clause.provision_number}</h3>
        <div class="urgency-indicator ${urgencyClass}">
          <i class="fas fa-exclamation-triangle"></i>
          ${urgencyLevel}
        </div>
      </div>
      <div class="recommendation-stats">
        <span>${clause.comment_volume} Comments</span>
        <span>${Math.round(clause.negative_percentage || 0)}% Negative</span>
        <span>Score: ${(clause.final_controversy_score || 0).toFixed(1)}</span>
      </div>
      <div class="recommendation-list">
        ${clause.ai_recommendations.map((rec, idx) => `
          <div class="recommendation-item">
            <div class="recommendation-number">${idx + 1}</div>
            <div class="recommendation-text">${rec}</div>
          </div>
        `).join('')}
      </div>
    `;
    
    recommendationsGrid.appendChild(card);
  });
}

// Load data when page loads
document.addEventListener("DOMContentLoaded", loadAIInsights);
