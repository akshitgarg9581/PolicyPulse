import { initializeApp } from "https://www.gstatic.com/firebasejs/10.13.1/firebase-app.js";
import {
  getAuth,
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword
} from "https://www.gstatic.com/firebasejs/10.13.1/firebase-auth.js";
import { getFirestore, doc, setDoc, getDoc }
  from "https://www.gstatic.com/firebasejs/10.13.1/firebase-firestore.js";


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

const container = document.getElementById("container");
document.getElementById("toSignup").addEventListener("click", () => {
  container.classList.add("right-panel-active");
});
document.getElementById("toLogin").addEventListener("click", () => {
  container.classList.remove("right-panel-active");
});


function isValidPassword(password) {
  const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).+$/;
  return passwordRegex.test(password);
}

document.getElementById("signupForm").addEventListener("submit", async e => {
  e.preventDefault();
  const firstName = document.getElementById("firstName").value.trim();
  const lastName = document.getElementById("lastName").value.trim();
  const phone = document.getElementById("phone").value.trim();
  const profession = document.getElementById("profession").value.trim();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const confirmPassword = document.getElementById("confirmPassword").value;

  if (password !== confirmPassword) {
    alert("❌ Passwords do not match!");
    return;
  }

  if (!isValidPassword(password)) {
    alert("❌ Password must contain at least one lowercase letter, one uppercase letter, one number, and one special character.");
    return;
  }

  try {
    const userCredential = await createUserWithEmailAndPassword(auth, email, password);
    const user = userCredential.user;

    await setDoc(doc(db, "users", user.uid), {
      firstName,
      lastName,
      phone,
      profession,
      email,
      createdAt: new Date()
    });

    alert("✅ Account created successfully!");
  } catch (err) {
    alert("❌ Signup failed: " + err.message);
  } finally {
    document.querySelectorAll("input").forEach(input => input.value = "");
  }
});

document.getElementById("loginForm").addEventListener("submit", async e => {
  e.preventDefault();
  const email = document.getElementById("loginEmail").value.trim();
  const password = document.getElementById("loginPassword").value;

  try {
    const userCredential = await signInWithEmailAndPassword(auth, email, password);
    const user = userCredential.user;

    const profileDoc = await getDoc(doc(db, "users", user.uid));
    if (profileDoc.exists()) {
      console.log("User profile:", profileDoc.data());
    }

    // Notify Flask backend about successful login
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          uid: user.uid,
          email: user.email
        })
      });
      
      if (response.ok) {
        alert("🎉 Login successful!");
        // Redirect to main dashboard
        window.location.href = '/';
      } else {
        alert("❌ Backend login failed");
      }
    } catch (backendError) {
      console.error("Backend login error:", backendError);
      alert("🎉 Login successful! (Backend connection issue)");
      // Still redirect even if backend fails
      window.location.href = '/';
    }
  } catch (err) {
    alert("❌ Login failed: " + err.message);
  } finally {
    document.querySelectorAll("input").forEach(input => input.value = "");
  }
});
