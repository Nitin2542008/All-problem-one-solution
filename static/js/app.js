// All Problem One Solution - Core Frontend Application
let currentLanguage = 'en';
let currentTab = 'home';
let reportStep = 1;
let aiAnalysisData = null;
let leafletMap = null;
let mapMarker = null;
let communityMap = null;
let communityMarkers = [];
let citiesData = [];
let isVoiceListening = false;
let speechRecognizer = null;

// Initialization
document.addEventListener('DOMContentLoaded', async () => {
  initLanguage();
  initLucideIcons();
  await loadCities();
  await loadStats();
  await loadCommunityFeed();
  initSpeechRecognition();

  // Check URL hash for direct tab navigation or reference tracking
  const hash = window.location.hash.replace('#', '');
  if (hash.startsWith('track=')) {
    const ref = hash.split('=')[1];
    switchTab('track');
    document.getElementById('track-input').value = ref;
    searchGrievance(ref);
  } else if (hash && ['home', 'report', 'track', 'community', 'analytics', 'admin', 'database', 'helplines'].includes(hash)) {
    switchTab(hash);
  }
});

function initLucideIcons() {
  if (window.lucide) {
    lucide.createIcons();
  }
}

// Multi-Language Support
function setLanguage(lang) {
  currentLanguage = lang;
  document.querySelectorAll('.lang-btn').forEach(b => {
    b.classList.toggle('bg-blue-900', b.dataset.lang === lang);
    b.classList.toggle('text-white', b.dataset.lang === lang);
    b.classList.toggle('text-slate-600', b.dataset.lang !== lang);
  });
  applyTranslations();
}

function initLanguage() {
  const savedLang = localStorage.getItem('cci_lang') || 'en';
  setLanguage(savedLang);
}

function applyTranslations() {
  const dict = TRANSLATIONS[currentLanguage] || TRANSLATIONS.en;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) {
      el.textContent = dict[key];
    }
  });
  document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
    const key = el.getAttribute('data-i18n-placeholder');
    if (dict[key]) {
      el.placeholder = dict[key];
    }
  });
}

// Navigation Tabs
function switchTab(tabId) {
  currentTab = tabId;
  window.location.hash = tabId;
  
  document.querySelectorAll('.tab-content').forEach(el => el.classList.add('hidden'));
  const activeTabEl = document.getElementById(`tab-${tabId}`);
  if (activeTabEl) {
    activeTabEl.classList.remove('hidden');
    activeTabEl.classList.add('animate-fade-in');
  }

  // Update Nav link styles
  document.querySelectorAll('.nav-link').forEach(link => {
    const isActive = link.dataset.tab === tabId;
    link.classList.toggle('text-blue-700', isActive && tabId !== 'database');
    link.classList.toggle('text-emerald-800', isActive && tabId === 'database');
    link.classList.toggle('font-bold', isActive);
    link.classList.toggle('border-b-2', isActive);
    link.classList.toggle('border-blue-700', isActive && tabId !== 'database');
    link.classList.toggle('border-emerald-700', isActive && tabId === 'database');
    link.classList.toggle('text-slate-600', !isActive && tabId !== 'database');
  });

  if (tabId === 'community') {
    setTimeout(initCommunityMap, 200);
    loadCommunityFeed();
  } else if (tabId === 'analytics') {
    loadAnalyticsDeepDive();
  } else if (tabId === 'admin') {
    loadAdminGrievances();
    loadStats();
  } else if (tabId === 'database') {
    loadDatabaseRecords();
  } else if (tabId === 'report' && reportStep === 3) {
    setTimeout(initReportMap, 200);
  }

  window.scrollTo({ top: 0, behavior: 'smooth' });
  initLucideIcons();
}

// Load Cities
async function loadCities() {
  try {
    const res = await fetch('/api/cities');
    citiesData = await res.json();
    const citySelect = document.getElementById('report-city');
    const filterCity = document.getElementById('community-filter-city');
    const adminFilterCity = document.getElementById('admin-filter-city');

    if (citySelect) {
      citySelect.innerHTML = citiesData.map(c => `<option value="${c.name}">${c.name} (${c.municipal_body_name})</option>`).join('');
    }
    if (filterCity) {
      filterCity.innerHTML = `<option value="All">All Cities</option>` + citiesData.map(c => `<option value="${c.name}">${c.name}</option>`).join('');
    }
    if (adminFilterCity) {
      adminFilterCity.innerHTML = `<option value="All">All Cities</option>` + citiesData.map(c => `<option value="${c.name}">${c.name}</option>`).join('');
    }
  } catch (err) {
    console.error('Failed to load cities', err);
  }
}

// Load Civic Stats
async function loadStats() {
  try {
    const res = await fetch('/api/stats');
    const data = await res.json();
    
    document.querySelectorAll('.stat-total').forEach(el => el.textContent = data.total_grievances.toLocaleString());
    document.querySelectorAll('.stat-resolved').forEach(el => el.textContent = data.resolved_grievances.toLocaleString());
    document.querySelectorAll('.stat-in-progress').forEach(el => el.textContent = data.in_progress_grievances.toLocaleString());
    document.querySelectorAll('.stat-rate').forEach(el => el.textContent = `${data.resolution_rate}%`);
  } catch (err) {
    console.error('Failed to load stats', err);
  }
}

// --- Voice Recognition ---
function initSpeechRecognition() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    const voiceBtn = document.getElementById('btn-voice');
    if (voiceBtn) voiceBtn.style.display = 'none';
    return;
  }

  speechRecognizer = new SpeechRec();
  speechRecognizer.continuous = false;
  speechRecognizer.interimResults = false;
  speechRecognizer.lang = currentLanguage === 'hi' ? 'hi-IN' : (currentLanguage === 'mr' ? 'mr-IN' : 'en-IN');

  speechRecognizer.onstart = () => {
    isVoiceListening = true;
    const voiceBtn = document.getElementById('btn-voice');
    if (voiceBtn) {
      voiceBtn.classList.add('bg-red-500', 'text-white', 'animate-pulse');
      voiceBtn.innerHTML = `<i data-lucide="mic-off" class="w-4 h-4 mr-1"></i> Listening...`;
      initLucideIcons();
    }
  };

  speechRecognizer.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    const input = document.getElementById('problem-text-input');
    if (input) {
      input.value = (input.value ? input.value + " " : "") + transcript;
    }
  };

  speechRecognizer.onerror = (event) => {
    console.warn("Speech recognition error:", event.error);
    stopSpeechRecognition();
  };

  speechRecognizer.onend = () => {
    stopSpeechRecognition();
  };
}

function toggleVoiceInput() {
  if (!speechRecognizer) return;
  if (isVoiceListening) {
    speechRecognizer.stop();
  } else {
    speechRecognizer.lang = currentLanguage === 'hi' ? 'hi-IN' : 'en-IN';
    speechRecognizer.start();
  }
}

function stopSpeechRecognition() {
  isVoiceListening = false;
  const voiceBtn = document.getElementById('btn-voice');
  if (voiceBtn) {
    voiceBtn.classList.remove('bg-red-500', 'text-white', 'animate-pulse');
    voiceBtn.innerHTML = `<i data-lucide="mic" class="w-4 h-4 mr-1"></i> <span data-i18n="btn_voice_input">Voice Input</span>`;
    initLucideIcons();
    applyTranslations();
  }
}

function insertSampleText(sampleText) {
  const input = document.getElementById('problem-text-input');
  if (input) {
    input.value = sampleText;
    input.focus();
  }
}

// --- Step 1 -> Step 2: AI Problem Analysis & Department Routing ---
async function runAiAnalysis() {
  const text = document.getElementById('problem-text-input').value.trim();
  if (!text || text.length < 3) {
    alert("Please describe the civic issue first.");
    return;
  }

  const analyzeBtn = document.getElementById('btn-analyze');
  const analyzeSpinner = document.getElementById('analyze-spinner');
  const analyzeBtnText = document.getElementById('analyze-btn-text');

  analyzeBtn.disabled = true;
  analyzeSpinner.classList.remove('hidden');
  analyzeBtnText.textContent = "AI Analyzing & Routing to Official Authority...";

  try {
    const res = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text: text,
        city: document.getElementById('report-city')?.value || "Delhi",
        language: currentLanguage
      })
    });

    if (!res.ok) throw new Error("Analysis failed");
    aiAnalysisData = await res.json();

    // Render Step 2 fields
    renderAiAnalysisResults(aiAnalysisData);

    // Trigger AI Proximity Duplicate Detection against MongoDB
    checkNearbyDuplicates({
      category: aiAnalysisData.category,
      city: document.getElementById('report-city')?.value || "Delhi",
      keywords: text
    });

    // Transition to Step 2
    setReportStep(2);
  } catch (err) {
    alert("Could not complete AI classification. Please check network connection.");
    console.error(err);
  } finally {
    analyzeBtn.disabled = false;
    analyzeSpinner.classList.add('hidden');
    analyzeBtnText.textContent = "Analyze & Identify Authority with AI";
  }
}

function renderAiAnalysisResults(data) {
  document.getElementById('res-category-display').textContent = data.category_display;
  
  // Urgency badge styling
  const urgencyEl = document.getElementById('res-urgency-badge');
  urgencyEl.textContent = data.urgency;
  urgencyEl.className = `px-3 py-1 text-xs font-semibold rounded-full uppercase tracking-wider ${
    data.urgency === 'Critical' ? 'bg-red-100 text-red-700 border border-red-300 animate-pulse' :
    data.urgency === 'High' ? 'bg-orange-100 text-orange-700 border border-orange-300' :
    'bg-blue-100 text-blue-700 border border-blue-300'
  }`;

  document.getElementById('res-authority-name').textContent = data.responsible_authority;
  document.getElementById('res-department-name').textContent = data.responsible_department;
  document.getElementById('res-sla-hours').textContent = `${data.sla_hours} Hours`;
  document.getElementById('res-confidence').textContent = `${Math.round(data.confidence_score * 100)}% Confidence`;

  // Editable Complaint Draft
  document.getElementById('draft-title').value = data.structured_title;
  document.getElementById('draft-complaint').value = data.structured_complaint;

  // Key points
  const keyPointsEl = document.getElementById('res-key-points');
  if (keyPointsEl) {
    keyPointsEl.innerHTML = data.key_points.map(kp => `<li class="flex items-start text-xs text-slate-600"><span class="text-blue-600 font-bold mr-2">✓</span> ${kp}</li>`).join('');
  }

  // Submission Channels
  const channelsEl = document.getElementById('res-channels');
  if (channelsEl && data.suggested_channels) {
    channelsEl.innerHTML = data.suggested_channels.map(ch => `
      <div class="p-3 bg-slate-50 border border-slate-200 rounded-lg flex items-center justify-between text-xs">
        <div>
          <div class="font-semibold text-slate-800">${ch.channel_name}</div>
          <div class="text-slate-500">${ch.description || ch.type}</div>
        </div>
        <span class="px-2 py-0.5 rounded text-[11px] font-medium ${ch.badge.includes('Recommended') ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-700'}">${ch.badge}</span>
      </div>
    `).join('');
  }
}

// Proximity Duplicate Detection
async function checkNearbyDuplicates({ category, city, keywords, latitude, longitude }) {
  const banner = document.getElementById('duplicate-alert-banner');
  const listContainer = document.getElementById('duplicate-matches-container');
  const countBadge = document.getElementById('duplicate-count-badge');
  if (!banner || !listContainer) return;

  try {
    const res = await fetch('/api/grievances/check-duplicates', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ category, city, keywords, latitude, longitude })
    });
    if (!res.ok) return;
    const data = await res.json();
    if (data.has_potential_duplicates && data.matches.length > 0) {
      if (countBadge) countBadge.textContent = `${data.count} Found Nearby`;
      listContainer.innerHTML = data.matches.map(m => `
        <div class="p-3 bg-white rounded-xl border border-amber-200 flex items-center justify-between gap-3 text-xs shadow-sm">
          <div class="flex-1 min-w-0">
            <div class="flex items-center space-x-2">
              <span class="font-mono font-bold text-blue-900">${m.reference_id}</span>
              <span class="px-1.5 py-0.5 rounded text-[10px] font-bold ${m.status === 'In Progress' ? 'bg-blue-100 text-blue-800' : 'bg-amber-100 text-amber-800'}">${m.status}</span>
              ${m.distance_meters ? `<span class="text-[10px] text-slate-500 font-medium">📍 ${Math.round(m.distance_meters)}m away</span>` : ''}
            </div>
            <div class="font-bold text-slate-900 truncate mt-0.5">${m.structured_title}</div>
            <div class="text-[11px] text-slate-500 truncate">${m.address}</div>
          </div>
          <button
            onclick="upvoteExistingFromBanner('${m.reference_id}')"
            class="px-3 py-1.5 bg-amber-500 hover:bg-amber-600 text-white font-bold rounded-lg text-xs flex items-center shrink-0 shadow-sm transition"
          >
            <i data-lucide="thumbs-up" class="w-3.5 h-3.5 mr-1"></i>
            <span>Upvote (${m.upvotes_count})</span>
          </button>
        </div>
      `).join('');
      banner.classList.remove('hidden');
      initLucideIcons();
    } else {
      banner.classList.add('hidden');
    }
  } catch (err) {
    console.warn("Could not check duplicate grievances:", err);
    banner.classList.add('hidden');
  }
}

async function upvoteExistingFromBanner(refId) {
  try {
    const res = await fetch(`/api/grievances/${refId}/upvote`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ citizen_identifier: 'web_citizen_' + Math.random().toString(36).substring(7) })
    });
    const result = await res.json();
    alert(`Upvoted! ${result.message}\nOpening tracking page for this existing issue.`);
    switchTab('track');
    document.getElementById('track-input').value = refId;
    searchGrievance(refId);
  } catch (err) {
    console.error(err);
  }
}

function setReportStep(step) {
  reportStep = step;
  document.querySelectorAll('.report-step-view').forEach(el => el.classList.add('hidden'));
  const currentView = document.getElementById(`report-step-${step}`);
  if (currentView) {
    currentView.classList.remove('hidden');
    currentView.classList.add('animate-fade-in');
  }

  // Update Stepper indicator
  for (let i = 1; i <= 4; i++) {
    const dot = document.getElementById(`step-dot-${i}`);
    const line = document.getElementById(`step-line-${i}`);
    if (dot) {
      if (i < step) {
        dot.className = "w-8 h-8 rounded-full bg-emerald-600 text-white flex items-center justify-center font-bold text-sm shadow";
        dot.innerHTML = "✓";
      } else if (i === step) {
        dot.className = "w-8 h-8 rounded-full bg-blue-700 text-white flex items-center justify-center font-bold text-sm shadow-md ring-4 ring-blue-100";
        dot.innerHTML = `${i}`;
      } else {
        dot.className = "w-8 h-8 rounded-full bg-slate-200 text-slate-600 flex items-center justify-center font-bold text-sm";
        dot.innerHTML = `${i}`;
      }
    }
    if (line) {
      line.className = i < step ? "flex-1 h-1 bg-emerald-600" : "flex-1 h-1 bg-slate-200";
    }
  }

  if (step === 3) {
    setTimeout(initReportMap, 200);
  }

  window.scrollTo({ top: 120, behavior: 'smooth' });
  initLucideIcons();
}

// --- Step 3: Location Map & Evidence Photo Upload ---
function initReportMap() {
  const mapContainer = document.getElementById('map');
  if (!mapContainer) return;

  const selectedCityName = document.getElementById('report-city')?.value || "Delhi";
  const cityObj = citiesData.find(c => c.name === selectedCityName) || { default_lat: 28.6139, default_lng: 77.2090 };

  if (leafletMap) {
    leafletMap.remove();
  }

  leafletMap = L.map('map').setView([cityObj.default_lat, cityObj.default_lng], 13);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(leafletMap);

  mapMarker = L.marker([cityObj.default_lat, cityObj.default_lng], { draggable: true }).addTo(leafletMap);
  updateCoordinatesInput(cityObj.default_lat, cityObj.default_lng);

  mapMarker.on('dragend', function(e) {
    const pos = e.target.getLatLng();
    updateCoordinatesInput(pos.lat, pos.lng);
  });

  leafletMap.on('click', function(e) {
    mapMarker.setLatLng(e.latlng);
    updateCoordinatesInput(e.latlng.lat, e.latlng.lng);
  });
}

function updateCoordinatesInput(lat, lng) {
  document.getElementById('report-lat').value = lat.toFixed(6);
  document.getElementById('report-lng').value = lng.toFixed(6);
}

function onReportCityChange() {
  const selectedCityName = document.getElementById('report-city')?.value;
  const cityObj = citiesData.find(c => c.name === selectedCityName);
  if (cityObj && leafletMap) {
    leafletMap.setView([cityObj.default_lat, cityObj.default_lng], 13);
    if (mapMarker) mapMarker.setLatLng([cityObj.default_lat, cityObj.default_lng]);
    updateCoordinatesInput(cityObj.default_lat, cityObj.default_lng);
  }
}

function detectUserLocation() {
  if (!navigator.geolocation) {
    alert("Geolocation is not supported by your browser.");
    return;
  }
  const btn = document.getElementById('btn-gps');
  if (btn) btn.innerHTML = `<i data-lucide="loader-2" class="w-4 h-4 animate-spin mr-1"></i> Detecting...`;
  
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const { latitude, longitude } = pos.coords;
      if (leafletMap) {
        leafletMap.setView([latitude, longitude], 16);
        if (mapMarker) mapMarker.setLatLng([latitude, longitude]);
        updateCoordinatesInput(latitude, longitude);
      }
      if (btn) {
        btn.innerHTML = `<i data-lucide="check" class="w-4 h-4 mr-1 text-emerald-600"></i> Location Detected`;
        initLucideIcons();
      }
    },
    (err) => {
      alert("Unable to retrieve your location. Please drop a pin on the map.");
      if (btn) {
        btn.innerHTML = `<i data-lucide="map-pin" class="w-4 h-4 mr-1"></i> Detect My GPS Location`;
        initLucideIcons();
      }
    },
    { enableHighAccuracy: true, timeout: 10000 }
  );
}

// Upload Evidence Photo
async function handlePhotoUpload(input) {
  if (!input.files || !input.files[0]) return;
  const file = input.files[0];
  const formData = new FormData();
  formData.append('file', file);

  const preview = document.getElementById('photo-preview');
  const previewImg = document.getElementById('photo-preview-img');
  const uploadStatus = document.getElementById('photo-upload-status');

  uploadStatus.textContent = "Uploading image...";

  try {
    const res = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error("Upload failed");
    const data = await res.json();
    document.getElementById('report-photo-url').value = data.url;
    previewImg.src = data.url;
    preview.classList.remove('hidden');
    uploadStatus.textContent = "Photo uploaded successfully!";
  } catch (err) {
    uploadStatus.textContent = "Upload failed. Please try another image.";
    console.error(err);
  }
}

// --- Step 4: Submit Grievance ---
async function submitFinalGrievance() {
  const citizenName = document.getElementById('report-citizen-name').value.trim();
  const citizenPhone = document.getElementById('report-citizen-phone').value.trim();
  const address = document.getElementById('report-address').value.trim();

  if (!citizenName || !citizenPhone || !address) {
    alert("Please enter your Name, Phone Number, and Street Address.");
    return;
  }

  const submitBtn = document.getElementById('btn-submit-final');
  submitBtn.disabled = true;
  submitBtn.innerHTML = `<i data-lucide="loader-2" class="w-5 h-5 animate-spin mr-2"></i> Submitting to Authority...`;
  initLucideIcons();

  const payload = {
    citizen_name: citizenName,
    citizen_phone: citizenPhone,
    citizen_email: document.getElementById('report-citizen-email')?.value.trim() || null,
    original_text: document.getElementById('problem-text-input').value.trim(),
    language: currentLanguage,
    category: aiAnalysisData.category,
    urgency: aiAnalysisData.urgency,
    confidence_score: aiAnalysisData.confidence_score,
    responsible_authority: aiAnalysisData.responsible_authority,
    responsible_department: aiAnalysisData.responsible_department,
    submission_channel: "All Problem One Solution Direct",
    official_portal_url: aiAnalysisData.official_portal_url,
    structured_title: document.getElementById('draft-title').value.trim(),
    structured_complaint: document.getElementById('draft-complaint').value.trim(),
    city: document.getElementById('report-city').value,
    ward: document.getElementById('report-ward')?.value.trim() || null,
    pincode: document.getElementById('report-pincode')?.value.trim() || null,
    address: address,
    landmark: document.getElementById('report-landmark')?.value.trim() || null,
    latitude: parseFloat(document.getElementById('report-lat').value) || null,
    longitude: parseFloat(document.getElementById('report-lng').value) || null,
    photo_url: document.getElementById('report-photo-url')?.value || null
  };

  try {
    const res = await fetch('/api/grievances', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!res.ok) throw new Error("Grievance submission failed");
    const result = await res.json();

    // Show Success Screen
    document.getElementById('success-ref-id').textContent = result.reference_id;
    document.getElementById('btn-download-success-pdf').onclick = () => downloadPdf(result.reference_id);
    document.getElementById('btn-track-success').onclick = () => {
      switchTab('track');
      document.getElementById('track-input').value = result.reference_id;
      searchGrievance(result.reference_id);
    };

    setReportStep(4);
    await loadStats();
  } catch (err) {
    alert("Could not register grievance. Please verify details.");
    console.error(err);
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = `<i data-lucide="send" class="w-5 h-5 mr-2"></i> <span data-i18n="btn_submit_grievance">Submit Official Grievance</span>`;
    initLucideIcons();
  }
}

let lastCreatedGrievance = null;
let currentTrackedGrievance = null;

function copySuccessReference() {
  const ref = document.getElementById('success-ref-id')?.textContent.trim();
  if (ref) {
    navigator.clipboard.writeText(ref);
    alert(`Copied Reference Code: ${ref}`);
  }
}

function shareGrievanceWhatsApp() {
  const ref = document.getElementById('success-ref-id')?.textContent.trim() || 'APOS-2026';
  const title = aiAnalysisData?.structured_title || 'Civic Grievance';
  const dept = aiAnalysisData?.responsible_authority || 'Municipal Authority';
  const url = window.location.origin + window.location.pathname + `#track=${ref}`;
  const text = `🚨 *Civic Issue Reported on All Problem One Solution*\n\n📌 *Issue:* ${title}\n🏛️ *Authority:* ${dept}\n🔢 *Tracking Ref:* ${ref}\n\nTrack progress or endorse with your upvote here:\n👉 ${url}`;
  window.open(`https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`, '_blank');
}

function shareCurrentTrackedWhatsApp() {
  if (!currentTrackedGrievance) return;
  const g = currentTrackedGrievance;
  const url = window.location.origin + window.location.pathname + `#track=${g.reference_id}`;
  const text = `🚨 *Civic Grievance Status: ${g.status}*\n\n📌 *Issue:* ${g.structured_title}\n📍 *Location:* ${g.address}, ${g.city}\n🏛️ *Authority:* ${g.responsible_authority}\n🔢 *Ref:* ${g.reference_id}\n\nTrack live updates here:\n👉 ${url}`;
  window.open(`https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`, '_blank');
}

function openReopenModal() {
  if (!currentTrackedGrievance) return;
  document.getElementById('reopen-modal-ref').textContent = currentTrackedGrievance.reference_id;
  document.getElementById('reopen-reason-input').value = '';
  document.getElementById('reopen-modal').classList.remove('hidden');
  initLucideIcons();
}

function closeReopenModal() {
  document.getElementById('reopen-modal').classList.add('hidden');
}

async function submitReopenGrievance() {
  if (!currentTrackedGrievance) return;
  const reason = document.getElementById('reopen-reason-input').value.trim();
  if (!reason || reason.length < 5) {
    alert("Please explain clearly why the resolution was unsatisfactory.");
    return;
  }

  try {
    const res = await fetch(`/api/grievances/${currentTrackedGrievance.reference_id}/reopen`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason })
    });
    if (res.ok) {
      closeReopenModal();
      alert("Grievance reopened and escalated to senior supervisory engineers!");
      await searchGrievance(currentTrackedGrievance.reference_id);
      await loadStats();
    } else {
      alert("Could not reopen grievance.");
    }
  } catch (err) {
    console.error(err);
    alert("Network error while reopening grievance.");
  }
}

// Download PDF
function downloadPdf(refId) {
  window.open(`/api/grievances/${refId}/pdf`, '_blank');
}

// --- Tracking Screen ---
async function searchGrievance(refInput) {
  const ref = refInput || document.getElementById('track-input').value.trim();
  if (!ref) {
    alert("Please enter a Reference Tracking ID.");
    return;
  }

  const resultContainer = document.getElementById('track-result');
  const notFoundContainer = document.getElementById('track-not-found');
  const searchBtn = document.getElementById('btn-track-search');

  searchBtn.disabled = true;
  resultContainer.classList.add('hidden');
  notFoundContainer.classList.add('hidden');

  try {
    const res = await fetch(`/api/grievances/${ref}`);
    if (!res.ok) {
      notFoundContainer.classList.remove('hidden');
      return;
    }

    const data = await res.json();
    renderGrievanceTracking(data);
    resultContainer.classList.remove('hidden');
    resultContainer.classList.add('animate-fade-in');
  } catch (err) {
    console.error(err);
    notFoundContainer.classList.remove('hidden');
  } finally {
    searchBtn.disabled = false;
  }
}

function renderGrievanceTracking(g) {
  currentTrackedGrievance = g;
  document.getElementById('track-ref-badge').textContent = g.reference_id;
  document.getElementById('track-title-display').textContent = g.structured_title;
  document.getElementById('track-authority-display').textContent = g.responsible_authority;
  document.getElementById('track-dept-display').textContent = g.responsible_department;
  document.getElementById('track-location-display').textContent = `${g.address}, ${g.city} ${g.pincode ? '- ' + g.pincode : ''}`;
  document.getElementById('track-created-display').textContent = new Date(g.created_at).toLocaleString();

  // Status Badge
  const statusBadge = document.getElementById('track-status-badge');
  statusBadge.textContent = g.status;
  statusBadge.className = `px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${
    g.status === 'Resolved' ? 'bg-emerald-100 text-emerald-800 border border-emerald-300' :
    g.status === 'Reopened' ? 'bg-rose-100 text-rose-800 border border-rose-300' :
    g.status === 'In Progress' ? 'bg-blue-100 text-blue-800 border border-blue-300' :
    g.status === 'Acknowledged' ? 'bg-sky-100 text-sky-800 border border-sky-300' :
    'bg-amber-100 text-amber-800 border border-amber-300'
  }`;

  // SLA Countdown & Escalation Logic
  const slaEl = document.getElementById('track-sla-countdown');
  if (slaEl) {
    if (g.status === 'Resolved') {
      slaEl.className = 'px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center';
      slaEl.innerHTML = '<i data-lucide="check-circle" class="w-3.5 h-3.5 mr-1 text-emerald-600"></i> Closed';
    } else if (g.sla_deadline) {
      const diffMs = new Date(g.sla_deadline) - new Date();
      const diffHours = Math.round(diffMs / (1000 * 60 * 60));
      if (diffHours < 0) {
        slaEl.className = 'px-2.5 py-1 rounded-full text-xs font-bold bg-rose-100 text-rose-800 border border-rose-300 animate-pulse flex items-center';
        slaEl.innerHTML = `<i data-lucide="alert-octagon" class="w-3.5 h-3.5 mr-1 text-rose-600"></i> Overdue by ${Math.abs(diffHours)}h (Escalated)`;
      } else {
        slaEl.className = 'px-2.5 py-1 rounded-full text-xs font-bold bg-amber-50 text-amber-800 border border-amber-200 flex items-center';
        slaEl.innerHTML = `<i data-lucide="clock" class="w-3.5 h-3.5 mr-1 text-amber-600"></i> ${diffHours}h SLA remaining`;
      }
    } else {
      slaEl.className = 'hidden';
    }
  }

  // Officer details
  const officerBox = document.getElementById('track-officer-info');
  if (g.assigned_officer) {
    officerBox.classList.remove('hidden');
    document.getElementById('track-officer-name').textContent = g.assigned_officer;
    document.getElementById('track-officer-contact').textContent = g.officer_contact || 'Via Municipal Exchange';
  } else {
    officerBox.classList.add('hidden');
  }

  // Resolution remarks & Proof
  const resBox = document.getElementById('track-resolution-box');
  if (g.status === 'Resolved' || g.resolution_remarks) {
    resBox.classList.remove('hidden');
    document.getElementById('track-resolution-text').textContent = g.resolution_remarks || 'Work verified on-site.';
    const proofImg = document.getElementById('track-resolution-photo');
    if (g.resolution_photo_url) {
      proofImg.src = g.resolution_photo_url;
      proofImg.classList.remove('hidden');
    } else {
      proofImg.classList.add('hidden');
    }
  } else {
    resBox.classList.add('hidden');
  }

  // Timeline render
  const timelineEl = document.getElementById('track-timeline');
  timelineEl.innerHTML = (g.timeline_events || []).map((t, idx) => `
    <div class="relative pl-6 pb-6 last:pb-0 border-l-2 ${idx === 0 ? 'border-blue-600' : 'border-slate-200'}">
      <div class="absolute -left-1.5 top-0 w-3 h-3 rounded-full ${t.status === 'Resolved' ? 'bg-emerald-600' : t.status === 'Reopened' ? 'bg-rose-600' : 'bg-blue-600'}"></div>
      <div class="text-xs text-slate-400 font-mono">${new Date(t.created_at).toLocaleString()}</div>
      <div class="font-bold text-slate-800 text-sm mt-0.5">${t.title}</div>
      <div class="text-xs text-slate-600 mt-1">${t.description}</div>
      ${t.officer_name ? `<div class="text-xs font-semibold text-blue-700 mt-1">Action by: ${t.officer_name}</div>` : ''}
    </div>
  `).join('');

  // Attach PDF download handler
  document.getElementById('btn-track-download-pdf').onclick = () => downloadPdf(g.reference_id);

  // Reopen Container visibility
  const reopenContainer = document.getElementById('reopen-container');
  if (reopenContainer) {
    if (g.status === 'Resolved') {
      reopenContainer.classList.remove('hidden');
    } else {
      reopenContainer.classList.add('hidden');
    }
  }

  // Citizen Feedback rating section
  const feedbackSection = document.getElementById('track-feedback-section');
  if (g.status === 'Resolved' && !g.citizen_feedback_rating) {
    feedbackSection.classList.remove('hidden');
    document.getElementById('btn-submit-feedback').onclick = () => submitGrievanceFeedback(g.reference_id);
  } else if (g.citizen_feedback_rating) {
    feedbackSection.classList.remove('hidden');
    feedbackSection.querySelector('div:first-child').innerHTML = `
      <div class="p-3 bg-emerald-50 border border-emerald-200 rounded-lg text-xs text-emerald-800 flex items-center">
        <i data-lucide="star" class="w-4 h-4 text-amber-500 fill-amber-500 mr-2"></i>
        <span>You rated this resolution: <b>${g.citizen_feedback_rating} / 5 Stars</b></span>
      </div>
    `;
  } else {
    feedbackSection.classList.add('hidden');
  }

  initLucideIcons();
}

async function submitGrievanceFeedback(refId) {
  const rating = parseInt(document.getElementById('feedback-rating').value);
  const notes = document.getElementById('feedback-notes').value.trim();

  try {
    const res = await fetch(`/api/grievances/${refId}/feedback`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rating, notes })
    });
    if (res.ok) {
      alert("Thank you for your rating and feedback!");
      searchGrievance(refId);
    }
  } catch (err) {
    console.error(err);
  }
}

// --- Community Feed & Upvoting ---
let allCommunityGrievances = [];

async function loadCommunityFeed() {
  const city = document.getElementById('community-filter-city')?.value || "All";
  const category = document.getElementById('community-filter-cat')?.value || "All";
  const status = document.getElementById('community-filter-status')?.value || "All";

  try {
    let url = `/api/grievances?city=${encodeURIComponent(city)}&category=${encodeURIComponent(category)}&status=${encodeURIComponent(status)}`;
    const res = await fetch(url);
    allCommunityGrievances = await res.json();
    renderCommunityList(allCommunityGrievances);
    renderCommunityMarkers(allCommunityGrievances);
  } catch (err) {
    console.error("Failed to load community feed", err);
  }
}

function renderCommunityList(list) {
  const container = document.getElementById('community-list');
  if (!container) return;

  if (list.length === 0) {
    container.innerHTML = `<div class="p-8 text-center text-slate-500">No reported issues found in this filter.</div>`;
    return;
  }

  container.innerHTML = list.map(g => `
    <div class="p-4 bg-white border border-slate-200 rounded-xl hover:shadow-md transition-shadow flex flex-col md:flex-row gap-4 justify-between items-start">
      <div class="flex-1">
        <div class="flex flex-wrap items-center gap-2 mb-1.5">
          <span class="font-mono text-xs font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded">${g.reference_id}</span>
          <span class="text-xs px-2 py-0.5 rounded font-medium ${
            g.status === 'Resolved' ? 'bg-emerald-100 text-emerald-800' :
            g.status === 'In Progress' ? 'bg-blue-100 text-blue-800' :
            'bg-amber-100 text-amber-800'
          }">${g.status}</span>
          <span class="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-medium">${g.city}</span>
          ${g.urgency === 'Critical' ? '<span class="text-xs px-2 py-0.5 rounded bg-red-100 text-red-700 font-bold animate-pulse">Critical</span>' : ''}
        </div>
        <h4 class="font-bold text-slate-900 text-sm md:text-base leading-snug">${g.structured_title}</h4>
        <p class="text-xs text-slate-500 mt-1 flex items-center">
          <i data-lucide="map-pin" class="w-3.5 h-3.5 mr-1 text-slate-400"></i> ${g.address} ${g.ward ? `(${g.ward})` : ''}
        </p>
        <p class="text-xs text-slate-600 mt-1">
          <b>Authority:</b> ${g.responsible_authority}
        </p>
      </div>
      
      <div class="flex md:flex-col items-center justify-between w-full md:w-auto gap-3">
        <button onclick="upvoteIssue('${g.reference_id}', this)" class="px-3 py-1.5 rounded-lg border border-orange-200 bg-orange-50 hover:bg-orange-100 text-orange-800 text-xs font-bold flex items-center transition">
          <i data-lucide="arrow-big-up" class="w-4 h-4 mr-1 text-orange-600 fill-orange-600"></i>
          <span>Me Too (<span class="upvote-count">${g.upvotes_count}</span>)</span>
        </button>
        <button onclick="trackFromCommunity('${g.reference_id}')" class="px-3 py-1.5 rounded-lg text-slate-600 hover:bg-slate-100 text-xs font-semibold flex items-center">
          <i data-lucide="eye" class="w-3.5 h-3.5 mr-1"></i> Details
        </button>
      </div>
    </div>
  `).join('');

  initLucideIcons();
}

function initCommunityMap() {
  const mapContainer = document.getElementById('community-map');
  if (!mapContainer) return;

  if (!communityMap) {
    communityMap = L.map('community-map').setView([20.5937, 78.9629], 5);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors'
    }).addTo(communityMap);
  }
  setTimeout(() => {
    communityMap.invalidateSize();
    renderCommunityMarkers(allCommunityGrievances);
  }, 300);
}

function renderCommunityMarkers(list) {
  if (!communityMap) return;

  communityMarkers.forEach(m => communityMap.removeLayer(m));
  communityMarkers = [];

  list.forEach(g => {
    if (g.latitude && g.longitude) {
      const marker = L.marker([g.latitude, g.longitude]).addTo(communityMap);
      marker.bindPopup(`
        <div class="p-1">
          <b class="text-xs text-blue-900">${g.reference_id}</b>
          <div class="font-bold text-xs mt-0.5">${g.structured_title}</div>
          <div class="text-[11px] text-slate-600 mt-1">${g.address}</div>
          <div class="text-[11px] font-semibold text-emerald-700 mt-1">Status: ${g.status}</div>
          <button onclick="trackFromCommunity('${g.reference_id}')" class="mt-2 text-[11px] bg-blue-700 text-white px-2 py-1 rounded">View Details</button>
        </div>
      `);
      communityMarkers.push(marker);
    }
  });

  if (communityMarkers.length > 0 && list.length <= 10) {
    const group = new L.featureGroup(communityMarkers);
    communityMap.fitBounds(group.getBounds().pad(0.2));
  }
}

function trackFromCommunity(refId) {
  switchTab('track');
  document.getElementById('track-input').value = refId;
  searchGrievance(refId);
}

async function upvoteIssue(refId, btn) {
  let citizenId = localStorage.getItem('cci_user_uuid');
  if (!citizenId) {
    citizenId = 'user_' + Math.random().toString(36).substring(2, 10);
    localStorage.setItem('cci_user_uuid', citizenId);
  }

  try {
    const res = await fetch(`/api/grievances/${refId}/upvote`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ citizen_identifier: citizenId })
    });
    const data = await res.json();
    if (data.success) {
      const countSpan = btn.querySelector('.upvote-count');
      if (countSpan) countSpan.textContent = data.upvotes_count;
      btn.classList.add('bg-orange-200');
    } else {
      alert(data.message || "Already upvoted.");
    }
  } catch (err) {
    console.error(err);
  }
}

// --- Department Officer / Admin Portal ---
let currentAdminGrievances = [];
let activeAdminRefId = null;

async function loadAdminGrievances() {
  const city = document.getElementById('admin-filter-city')?.value || "All";
  const status = document.getElementById('admin-filter-status')?.value || "All";
  const search = document.getElementById('admin-search')?.value.trim() || "";

  try {
    let url = `/api/grievances?city=${encodeURIComponent(city)}&status=${encodeURIComponent(status)}&search=${encodeURIComponent(search)}`;
    const res = await fetch(url);
    currentAdminGrievances = await res.json();
    renderAdminTable(currentAdminGrievances);
  } catch (err) {
    console.error(err);
  }
}

function renderAdminTable(list) {
  const tbody = document.getElementById('admin-table-body');
  if (!tbody) return;

  if (list.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="p-8 text-center text-slate-500">No grievances matching current filter.</td></tr>`;
    return;
  }

  tbody.innerHTML = list.map(g => `
    <tr class="border-b border-slate-100 hover:bg-slate-50 transition-colors text-xs">
      <td class="p-3 font-mono font-bold text-blue-800">${g.reference_id}</td>
      <td class="p-3">
        <div class="font-bold text-slate-900 line-clamp-1">${g.structured_title}</div>
        <div class="text-slate-500">${g.address}, ${g.city}</div>
      </td>
      <td class="p-3 font-medium text-slate-700">${g.category}</td>
      <td class="p-3">
        <span class="px-2 py-0.5 rounded font-bold ${
          g.urgency === 'Critical' ? 'bg-red-100 text-red-800' :
          g.urgency === 'High' ? 'bg-orange-100 text-orange-800' :
          'bg-slate-100 text-slate-700'
        }">${g.urgency}</span>
      </td>
      <td class="p-3">
        <span class="px-2 py-0.5 rounded-full font-bold ${
          g.status === 'Resolved' ? 'bg-emerald-100 text-emerald-800' :
          g.status === 'In Progress' ? 'bg-blue-100 text-blue-800' :
          g.status === 'Acknowledged' ? 'bg-sky-100 text-sky-800' :
          'bg-amber-100 text-amber-800'
        }">${g.status}</span>
      </td>
      <td class="p-3 text-slate-500">${new Date(g.created_at).toLocaleDateString()}</td>
      <td class="p-3">
        <button onclick="openStatusModal('${g.reference_id}')" class="px-2.5 py-1 bg-blue-900 text-white rounded hover:bg-blue-800 font-semibold flex items-center">
          <i data-lucide="edit-3" class="w-3 h-3 mr-1"></i> Update
        </button>
      </td>
    </tr>
  `).join('');

  initLucideIcons();
}

function openStatusModal(refId) {
  activeAdminRefId = refId;
  const g = currentAdminGrievances.find(item => item.reference_id === refId);
  if (!g) return;

  document.getElementById('modal-ref-id').textContent = refId;
  document.getElementById('modal-status-select').value = g.status;
  document.getElementById('modal-officer-name').value = g.assigned_officer || '';
  document.getElementById('modal-officer-phone').value = g.officer_contact || '';
  document.getElementById('modal-remarks').value = g.resolution_remarks || '';
  document.getElementById('status-update-modal').classList.remove('hidden');
  initLucideIcons();
}

function closeStatusModal() {
  document.getElementById('status-update-modal').classList.add('hidden');
  activeAdminRefId = null;
}

async function saveGrievanceStatusUpdate() {
  if (!activeAdminRefId) return;

  const status = document.getElementById('modal-status-select').value;
  const assigned_officer = document.getElementById('modal-officer-name').value.trim();
  const officer_contact = document.getElementById('modal-officer-phone').value.trim();
  const resolution_remarks = document.getElementById('modal-remarks').value.trim();
  const status_note = document.getElementById('modal-status-note')?.value.trim();

  try {
    const res = await fetch(`/api/grievances/${activeAdminRefId}/status`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        status,
        assigned_officer,
        officer_contact,
        resolution_remarks,
        status_note
      })
    });

    if (res.ok) {
      closeStatusModal();
      await loadAdminGrievances();
      await loadStats();
      alert(`Grievance ${activeAdminRefId} successfully updated to '${status}'.`);
    } else {
      alert("Failed to update status.");
    }
  } catch (err) {
    console.error(err);
  }
}

// ==================== ADVANCED ANALYTICS (MONGODB PIPELINES) ====================
async function loadAnalyticsDeepDive() {
  try {
    const res = await fetch('/api/analytics/deep-dive');
    if (!res.ok) return;
    const data = await res.json();

    document.getElementById('analytics-total').textContent = data.total_grievances.toLocaleString();
    document.getElementById('analytics-res-rate').textContent = `${data.resolution_rate}%`;
    document.getElementById('analytics-in-progress').textContent = data.in_progress_grievances.toLocaleString();
    document.getElementById('analytics-sla-compliance').textContent = `${data.sla_compliance_rate}%`;
    document.getElementById('analytics-reopened').textContent = data.reopened_grievances.toLocaleString();
    document.getElementById('analytics-overdue').textContent = data.overdue_grievances.toLocaleString();

    // City Leaderboard
    const cityTable = document.getElementById('analytics-city-leaderboard');
    if (cityTable) {
      if (data.city_leaderboard.length === 0) {
        cityTable.innerHTML = `<tr><td colspan="4" class="p-4 text-center text-slate-400">No city records found.</td></tr>`;
      } else {
        cityTable.innerHTML = data.city_leaderboard.map(c => `
          <tr class="hover:bg-slate-50 transition">
            <td class="py-2.5 px-3 font-bold text-slate-900">${c.city}</td>
            <td class="py-2.5 px-3 text-slate-600">${c.total}</td>
            <td class="py-2.5 px-3 text-emerald-700 font-bold">${c.resolved}</td>
            <td class="py-2.5 px-3">
              <div class="flex items-center space-x-2">
                <div class="w-20 bg-slate-100 rounded-full h-2 overflow-hidden">
                  <div class="bg-emerald-500 h-2 rounded-full" style="width: ${c.resolution_rate}%"></div>
                </div>
                <span class="font-bold text-slate-700 text-[11px]">${c.resolution_rate}%</span>
              </div>
            </td>
          </tr>
        `).join('');
      }
    }

    // Category Progress Bars
    const catBars = document.getElementById('analytics-category-bars');
    if (catBars) {
      catBars.innerHTML = data.category_metrics.map(cat => `
        <div class="space-y-1">
          <div class="flex justify-between text-xs">
            <span class="font-bold text-slate-800 capitalize">${cat.category.replace('_', ' ')} (${cat.total} issues)</span>
            <span class="font-bold text-blue-900">${cat.resolution_rate}% Resolved</span>
          </div>
          <div class="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden flex">
            <div class="bg-emerald-500 h-2.5" style="width: ${cat.resolution_rate}%" title="Resolved: ${cat.resolved}"></div>
            <div class="bg-amber-400 h-2.5" style="width: ${cat.total > 0 ? (cat.in_progress / cat.total * 100) : 0}%" title="In Progress: ${cat.in_progress}"></div>
            <div class="bg-rose-500 h-2.5" style="width: ${cat.total > 0 ? (cat.overdue / cat.total * 100) : 0}%" title="Overdue: ${cat.overdue}"></div>
          </div>
          <div class="flex gap-3 text-[10px] text-slate-500">
            <span>✅ ${cat.resolved} Resolved</span>
            <span>⏳ ${cat.in_progress} In Progress</span>
            <span>🚨 ${cat.overdue} Overdue</span>
          </div>
        </div>
      `).join('');
    }

    // Activity Feed
    const actFeed = document.getElementById('analytics-activity-feed');
    if (actFeed) {
      actFeed.innerHTML = data.recent_activity.map(act => `
        <div class="p-3 bg-slate-50 rounded-2xl border border-slate-100 flex items-center justify-between text-xs">
          <div>
            <div class="font-bold text-blue-900 font-mono">${act.reference_id}</div>
            <div class="text-slate-700 font-medium truncate max-w-[180px]">${act.structured_title}</div>
            <div class="text-[10px] text-slate-400">${act.city} • ${act.time}</div>
          </div>
          <span class="px-2 py-0.5 rounded-full text-[10px] font-bold ${
            act.status === 'Resolved' ? 'bg-emerald-100 text-emerald-800' :
            act.status === 'Reopened' ? 'bg-rose-100 text-rose-800' :
            'bg-amber-100 text-amber-800'
          }">${act.status}</span>
        </div>
      `).join('');
    }

    initLucideIcons();
  } catch (err) {
    console.error("Failed to load analytics deep dive:", err);
  }
}

// ==================== MONGODB DATABASE EXPLORER LOGIC ====================
let cachedDbRecords = [];
let activeDocJson = '';

async function loadDatabaseRecords() {
  const tableBody = document.getElementById('db-table-body');
  if (tableBody) {
    tableBody.innerHTML = `<tr><td colspan="9" class="py-8 text-center text-slate-400"><i data-lucide="loader-2" class="w-6 h-6 animate-spin mx-auto mb-2 text-emerald-700"></i> Querying MongoDB Collection...</td></tr>`;
    initLucideIcons();
  }

  // 1. Fetch MongoDB Metadata
  try {
    const infoRes = await fetch('/api/database/info');
    if (infoRes.ok) {
      const info = await infoRes.json();
      document.getElementById('db-info-engine').textContent = 'MongoDB (PyMongo NoSQL)';
      document.getElementById('db-info-total').textContent = `${info.collections.grievances} Documents in Collection`;
      document.getElementById('db-info-file').textContent = `${info.database_name || 'All_problem_one_solutionDB'}`;
      document.getElementById('db-info-tables').textContent = `${Object.keys(info.collections).length} Collections`;

      // Render schema / fields
      const schemaBody = document.getElementById('db-schema-body');
      if (schemaBody && info.grievances_columns) {
        schemaBody.innerHTML = info.grievances_columns.map(col => `
          <tr class="hover:bg-slate-50">
            <td class="py-1 px-3 font-bold text-slate-800">${col.name}</td>
            <td class="py-1 px-3 text-emerald-700">${col.type}</td>
            <td class="py-1 px-3">${col.primary_key ? '<span class="text-amber-600 font-bold">YES (Unique Index)</span>' : '<span class="text-slate-400">Index</span>'}</td>
            <td class="py-1 px-3">${col.nullable ? '<span class="text-slate-400">Optional</span>' : '<span class="text-rose-600 font-bold">Required</span>'}</td>
          </tr>
        `).join('');
      }
    }
  } catch (err) {
    console.warn("Could not fetch DB info:", err);
  }

  // 2. Fetch Records
  const category = document.getElementById('db-filter-category')?.value || 'All';
  const status = document.getElementById('db-filter-status')?.value || 'All';
  const search = document.getElementById('db-search-input')?.value.trim() || '';

  const params = new URLSearchParams();
  if (category !== 'All') params.append('category', category);
  if (status !== 'All') params.append('status', status);
  if (search) params.append('search', search);

  try {
    const res = await fetch(`/api/database/records?${params.toString()}`);
    if (res.ok) {
      const data = await res.json();
      cachedDbRecords = data.records || [];
      renderDatabaseRows(cachedDbRecords);
    } else {
      if (tableBody) tableBody.innerHTML = `<tr><td colspan="9" class="py-8 text-center text-rose-500">Failed to load MongoDB documents.</td></tr>`;
    }
  } catch (err) {
    console.error("Database query error:", err);
    if (tableBody) tableBody.innerHTML = `<tr><td colspan="9" class="py-8 text-center text-rose-500">Error connecting to MongoDB database.</td></tr>`;
  }
}

function renderDatabaseRows(records) {
  const tableBody = document.getElementById('db-table-body');
  if (!tableBody) return;

  if (records.length === 0) {
    tableBody.innerHTML = `
      <tr>
        <td colspan="9" class="py-12 text-center text-slate-400">
          <i data-lucide="inbox" class="w-8 h-8 mx-auto mb-2 text-slate-300"></i>
          <div>No matching documents in the MongoDB database.</div>
        </td>
      </tr>`;
    initLucideIcons();
    return;
  }

  const categoryBadgeMap = {
    potholes: 'bg-amber-100 text-amber-800 border-amber-200',
    garbage: 'bg-emerald-100 text-emerald-800 border-emerald-200',
    streetlights: 'bg-indigo-100 text-indigo-800 border-indigo-200',
    water_supply: 'bg-cyan-100 text-cyan-800 border-cyan-200',
    drainage: 'bg-slate-100 text-slate-800 border-slate-200'
  };

  const statusBadgeMap = {
    Submitted: 'bg-blue-100 text-blue-800 border-blue-200',
    Acknowledged: 'bg-purple-100 text-purple-800 border-purple-200',
    'In Progress': 'bg-amber-100 text-amber-800 border-amber-200',
    Resolved: 'bg-emerald-100 text-emerald-800 border-emerald-200',
    Reopened: 'bg-rose-100 text-rose-800 border-rose-200'
  };

  tableBody.innerHTML = records.map(r => {
    const catClass = categoryBadgeMap[r.category] || 'bg-slate-100 text-slate-700';
    const statusClass = statusBadgeMap[r.status] || 'bg-slate-100 text-slate-700';
    const urgencyColor = r.urgency === 'Critical' ? 'text-rose-600 font-extrabold' : r.urgency === 'High' ? 'text-orange-600 font-bold' : 'text-slate-500';

    return `
      <tr class="hover:bg-slate-50/80 transition-colors">
        <td class="py-3 px-4 font-mono font-bold text-slate-400">#${r.id}</td>
        <td class="py-3 px-4 font-mono font-bold text-blue-900">
          <button onclick="switchTab('track'); document.getElementById('track-input').value='${r.reference_id}'; searchGrievance('${r.reference_id}');" class="hover:underline text-left">
            ${r.reference_id}
          </button>
        </td>
        <td class="py-3 px-4 text-slate-500 whitespace-nowrap">${r.created_at || 'N/A'}</td>
        <td class="py-3 px-4">
          <div class="font-bold text-slate-900">${r.citizen_name || 'Anonymous'}</div>
          <div class="text-[11px] text-slate-400">${r.citizen_phone || ''}</div>
        </td>
        <td class="py-3 px-4">
          <span class="inline-block px-2 py-0.5 rounded-full text-[10px] font-bold border ${catClass} capitalize">
            ${r.category.replace('_', ' ')}
          </span>
          <div class="text-[10px] mt-0.5 ${urgencyColor}">● ${r.urgency} Urgency</div>
        </td>
        <td class="py-3 px-4">
          <div class="font-bold text-slate-800">${r.responsible_authority}</div>
          <div class="text-[11px] text-slate-500 truncate max-w-xs">${r.responsible_department}</div>
        </td>
        <td class="py-3 px-4 text-slate-600">
          <div class="font-medium">${r.city}${r.ward ? ` (${r.ward})` : ''}</div>
          <div class="text-[11px] text-slate-400 truncate max-w-xs">${r.address}</div>
        </td>
        <td class="py-3 px-4 whitespace-nowrap">
          <span class="inline-block px-2.5 py-1 rounded-full text-[11px] font-bold border ${statusClass}">
            ${r.status}
          </span>
        </td>
        <td class="py-3 px-4 text-right whitespace-nowrap">
          <button onclick="switchTab('track'); document.getElementById('track-input').value='${r.reference_id}'; searchGrievance('${r.reference_id}');" class="p-1.5 hover:bg-blue-100 rounded-lg text-blue-700 transition" title="Track Live Status">
            <i data-lucide="eye" class="w-4 h-4"></i>
          </button>
          <button onclick="viewMongoDocument('${r.reference_id}')" class="p-1.5 hover:bg-purple-100 rounded-lg text-purple-700 transition ml-1" title="Inspect Raw MongoDB Document">
            <i data-lucide="code" class="w-4 h-4"></i>
          </button>
          <button onclick="downloadPdf('${r.reference_id}')" class="p-1.5 hover:bg-emerald-100 rounded-lg text-emerald-700 transition ml-1" title="Download Official PDF">
            <i data-lucide="download" class="w-4 h-4"></i>
          </button>
        </td>
      </tr>
    `;
  }).join('');

  initLucideIcons();
}

async function viewMongoDocument(refId) {
  try {
    const res = await fetch(`/api/database/document/${refId}`);
    if (!res.ok) {
      alert("Could not load MongoDB document.");
      return;
    }
    const data = await res.json();
    document.getElementById('doc-modal-ref').textContent = refId;
    activeDocJson = JSON.stringify(data.document, null, 2);
    document.getElementById('doc-modal-json').textContent = activeDocJson;
    document.getElementById('mongo-doc-modal').classList.remove('hidden');
    initLucideIcons();
  } catch (err) {
    console.error(err);
    alert("Error fetching MongoDB document.");
  }
}

function closeDocModal() {
  document.getElementById('mongo-doc-modal').classList.add('hidden');
  activeDocJson = '';
}

function copyDocJson() {
  if (activeDocJson) {
    navigator.clipboard.writeText(activeDocJson);
    alert("MongoDB Document JSON copied to clipboard!");
  }
}

function filterDatabaseRecords() {
  const search = document.getElementById('db-search-input')?.value.toLowerCase().trim() || '';
  if (!search) {
    renderDatabaseRows(cachedDbRecords);
    return;
  }
  const filtered = cachedDbRecords.filter(r => 
    (r.reference_id && r.reference_id.toLowerCase().includes(search)) ||
    (r.citizen_name && r.citizen_name.toLowerCase().includes(search)) ||
    (r.original_text && r.original_text.toLowerCase().includes(search)) ||
    (r.responsible_authority && r.responsible_authority.toLowerCase().includes(search)) ||
    (r.city && r.city.toLowerCase().includes(search))
  );
  renderDatabaseRows(filtered);
}

function exportDatabaseCsv() {
  window.open('/api/database/export', '_blank');
}

