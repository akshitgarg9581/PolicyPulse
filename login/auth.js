import { initializeApp } from "https://www.gstatic.com/firebasejs/10.13.1/firebase-app.js";
import {
  getAuth,
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword
} from "https://www.gstatic.com/firebasejs/10.13.1/firebase-auth.js";
import { getFirestore, doc, setDoc, getDoc }
  from "https://www.gstatic.com/firebasejs/10.13.1/firebase-firestore.js";


const firebaseConfig = {
  apiKey: "AIzaSyCGqXlnWT4Own3zgdr8fGTCsUvj-cGOEfE",
  authDomain: "hackathon-38b7f.firebaseapp.com",
  projectId: "hackathon-38b7f",
  storageBucket: "hackathon-38b7f.firebasestorage.app",
  messagingSenderId: "172628262527",
  appId: "1:172628262527:web:726ca0fed7a6653418c94a",
  measurementId: "G-JX2XBC96CD"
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
