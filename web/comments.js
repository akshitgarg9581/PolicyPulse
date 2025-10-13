// Firebase-driven comments (delta store) and UI wiring
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.13.1/firebase-app.js";
import { getAuth, onAuthStateChanged } from "https://www.gstatic.com/firebasejs/10.13.1/firebase-auth.js";
import { getFirestore, collection, addDoc, serverTimestamp, query, where, getDocs } from "https://www.gstatic.com/firebasejs/10.13.1/firebase-firestore.js";

// Firebase configuration - API keys should be in environment variables
// For production, these should be loaded from environment variables
const firebaseConfig = {
  apiKey: process.env.FIREBASE_API_KEY || "your-firebase-api-key-here",
  authDomain: process.env.FIREBASE_AUTH_DOMAIN || "your-project.firebaseapp.com",
  projectId: process.env.FIREBASE_PROJECT_ID || "your-project-id",
  storageBucket: process.env.FIREBASE_STORAGE_BUCKET || "your-project.appspot.com",
  messagingSenderId: process.env.FIREBASE_MESSAGING_SENDER_ID || "your-sender-id",
  appId: process.env.FIREBASE_APP_ID || "your-app-id",
  measurementId: process.env.FIREBASE_MEASUREMENT_ID || "your-measurement-id"
};

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const db = getFirestore(app);

// Wait for auth to be ready before enabling submit
let authReady = new Promise(resolve => {
  try {
    onAuthStateChanged(auth, () => resolve(true));
  } catch(_) { resolve(true); }
});

// Elements
const addBtn = document.getElementById("addCommentBtn");
const modal = document.getElementById("addCommentModal");
const closeBtn = document.getElementById("closeModalBtn");
const submitBtn = document.getElementById("submitCommentBtn");
const stakeholderEl = document.getElementById("mcStakeholder");
const provisionEl = document.getElementById("mcProvision");
const textEl = document.getElementById("mcText");

function openModal(){ modal.style.display = "flex"; }
function closeModal(){ modal.style.display = "none"; }

if(addBtn){ addBtn.addEventListener("click", openModal); }
if(closeBtn){ closeBtn.addEventListener("click", closeModal); }
if(modal){ modal.addEventListener("click", (e)=>{ if(e.target === modal) closeModal(); }); }

// Lightweight local sentiment similar to rule-based fallback
function localSentiment(text){
  const t = (text||"").toLowerCase();
  const neg = ["difficult","complex","burden","unfair","problem","against","oppose","fear","alarming","disaster","unacceptable","nightmare"];
  const pos = ["excellent","good","support","beneficial","helpful","effective","great","wonderful","empowering"];
  let score = 0;
  neg.forEach(w=>{ if(t.includes(w)) score -= 1; });
  pos.forEach(w=>{ if(t.includes(w)) score += 1; });
  if(score > 0) return "POSITIVE";
  if(score < 0) return "NEGATIVE";
  return "NEUTRAL";
}

// Submit new comment → Firestore 'comments_delta'
if(submitBtn){
  submitBtn.addEventListener("click", async ()=>{
    // Ensure auth initialized
    await authReady;
    const stakeholder = stakeholderEl.value.trim();
    const provision = provisionEl.value.trim() || "Unspecified";
    const comment = textEl.value.trim();
    if(!comment){ alert("Please write a comment."); return; }

    let uid = "anonymous";
    try{ if(auth.currentUser) uid = auth.currentUser.uid; }catch(_){ }

    const sentiment = localSentiment(comment);

    try{
      const docRef = await addDoc(collection(db, "comments_delta"), {
        stakeholder_type: stakeholder,
        provision_number: provision,
        comment_text: comment,
        sentiment,
        created_at: serverTimestamp(),
        user_id: uid
      });
      console.log("Comment stored with id:", docRef.id);
      alert("✅ Comment submitted!");
      provisionEl.value = "";
      textEl.value = "";
      closeModal();

      // Notify dashboard to reload (listen in app.js)
      window.dispatchEvent(new CustomEvent("comments-delta-updated"));
    }catch(err){
      console.error("Add comment failed", err);
      const msg = err && (err.message || err.code || String(err));
      alert("❌ Failed to submit comment: " + msg + "\nCheck Firestore is enabled and rules allow authenticated writes.");
    }
  });
}

// Helper to fetch deltas for dashboard
export async function fetchCommentsDelta(){
  const snap = await getDocs(collection(db, "comments_delta"));
  const list = [];
  snap.forEach(doc=>{
    const d = doc.data();
    list.push({
      comment_id: `delta_${doc.id}`,
      stakeholder_type: d.stakeholder_type,
      provision_number: d.provision_number,
      comment_text: d.comment_text,
      sentiment: d.sentiment || "NEUTRAL"
    });
  });
  return list;
}


