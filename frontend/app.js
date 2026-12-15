"use strict";

(function () {
  const I18N = {
    en: {
      subtitle: "Ancient Wisdom. Modern Intelligence.",
      askHeading: "Share Your Real-Life Situation",
      dailyHeading: "Daily Shloka & Authentic Story",
      libraryHeading: "Verified Scripture & Literary Collection",
      graphHeading: "Wisdom Knowledge Graph Summary",
      listen: "Listen (Browser Speech)",
      offlineHint: "FastAPI backend unreachable — verify python run_api.py is running locally.",
    },
    te: {
      subtitle: "ప్రాచీన విజ్ఞానం. ఆధునిక మేధస్సు.",
      askHeading: "మీ జీవిత పరిస్థితిని లేదా సందేహాన్ని పంచుకోండి",
      dailyHeading: "నేటి శ్లోకం & ప్రామాణిక కథ",
      libraryHeading: "ప్రామాణిక గ్రంథ సంగ్రహం",
      graphHeading: "విజ్ఞాన సంబంధాల గ్రాఫ్",
      listen: "వినండి (Web Speech)",
      offlineHint: "FastAPI సర్వర్ అందుబాటులో లేదు — python run_api.py ప్రారంభించండి.",
    },
    hi: {
      subtitle: "प्राचीन ज्ञान, आधुनिक बुद्धिमत्ता।",
      askHeading: "अपनी परिस्थिति या प्रश्न साझा करें",
      dailyHeading: "दैनिक श्लोक और प्रामाणिक कथा",
      libraryHeading: "सत्यापित शास्त्र एवं साहित्य संग्रह",
      graphHeading: "ज्ञान संबंध ग्राफ",
      listen: "सुनें (Web Speech)",
      offlineHint: "FastAPI सर्वर उपलब्ध नहीं है — कृपया python run_api.py चलाएँ।",
    },
  };

  let currentLang = "en";
  let darkMode = false;
  let largeText = false;

  const el = (id) => document.getElementById(id);
  const apiBase = () => el("apiBaseInput").value.trim().replace(/\/+$/, "");

  function textNode(tag, text, cls) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    node.textContent = text;
    return node;
  }

  function applyLanguage(lang) {
    currentLang = I18N[lang] ? lang : "en";
    const t = I18N[currentLang];
    el("brandSubtitle").textContent = t.subtitle;
    el("askHeading").textContent = t.askHeading;
    el("dailyHeading").textContent = t.dailyHeading;
    el("libraryHeading").textContent = t.libraryHeading;
    el("graphHeading").textContent = t.graphHeading;
  }

  function speakText(text) {
    if (!("speechSynthesis" in window) || !text) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    const map = { en: "en-IN", te: "te-IN", hi: "hi-IN" };
    utter.lang = map[currentLang] || "en-IN";
    window.speechSynthesis.speak(utter);
  }

  function renderVerseBlock(container, verse) {
    const box = document.createElement("div");
    box.className = "card";
    box.appendChild(textNode("h3", verse.canonical_ref + " (" + verse.work + ")"));
    box.appendChild(textNode("div", verse.sanskrit_devanagari, "shloka-box"));
    box.appendChild(textNode("p", verse.transliteration_iast));
    const meaning = (verse.meanings && (verse.meanings[currentLang] || verse.meanings.en)) || "";
    box.appendChild(textNode("p", meaning));
    const listenBtn = textNode("button", I18N[currentLang].listen, "btn-secondary");
    listenBtn.type = "button";
    listenBtn.addEventListener("click", () => speakText(meaning));
    box.appendChild(listenBtn);
    container.appendChild(box);
  }

  async function checkApiHealth() {
    const badge = el("apiStatusBadge");
    badge.textContent = "Checking...";
    try {
      const resp = await fetch(apiBase() + "/ready");
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      badge.textContent = "Online (" + data.verses + " verses, " + data.stories + " stories)";
    } catch (err) {
      badge.textContent = "Offline";
    }
  }

  async function submitGuidance() {
    const q = el("queryInput").value.trim();
    const stack = el("guidanceResult");
    stack.replaceChildren();
    if (!q) return;

    stack.appendChild(textNode("div", "Retrieving verified guidance...", "card"));
    try {
      const resp = await fetch(apiBase() + "/v1/guidance", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: q,
          language: currentLang,
          mode: el("modeSelect").value,
          work_filter: el("workSelect").value,
        }),
      });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      stack.replaceChildren();

      if (data.is_crisis_response) {
        const alertCard = document.createElement("div");
        alertCard.className = "card";
        alertCard.appendChild(textNode("h3", data.understanding));
        alertCard.appendChild(textNode("p", data.safety_notice || ""));
        stack.appendChild(alertCard);
        return;
      }

      const understandCard = document.createElement("div");
      understandCard.className = "card";
      understandCard.appendChild(textNode("h3", "Understanding"));
      understandCard.appendChild(textNode("p", data.understanding));
      stack.appendChild(understandCard);

      if (data.story) {
        const sCard = document.createElement("div");
        sCard.className = "card";
        sCard.appendChild(textNode("h3", data.story.title));
        sCard.appendChild(textNode("p", data.story.summary));
        sCard.appendChild(textNode("p", data.story.connection_to_problem));
        stack.appendChild(sCard);
      }

      if (Array.isArray(data.verses)) {
        data.verses.forEach((v) => renderVerseBlock(stack, v));
      }
    } catch (_err) {
      stack.replaceChildren(textNode("div", I18N[currentLang].offlineHint, "card"));
    }
  }

  async function loadDaily() {
    const target = el("dailyContent");
    target.replaceChildren(textNode("p", "Loading..."));
    try {
      const resp = await fetch(apiBase() + "/v1/daily");
      const data = await resp.json();
      target.replaceChildren();
      renderVerseBlock(target, data.verse);
      if (data.story && data.story.summary) {
        const sum = data.story.summary[currentLang] || data.story.summary.en;
        target.appendChild(textNode("p", sum));
      }
    } catch (_err) {
      target.replaceChildren(textNode("p", I18N[currentLang].offlineHint));
    }
  }

  async function loadLibrary() {
    const target = el("libraryContent");
    target.replaceChildren(textNode("p", "Loading..."));
    try {
      const resp = await fetch(apiBase() + "/v1/verses?limit=25");
      const data = await resp.json();
      target.replaceChildren();
      data.items.forEach((v) => renderVerseBlock(target, v));
    } catch (_err) {
      target.replaceChildren(textNode("p", I18N[currentLang].offlineHint));
    }
  }

  async function loadGraphSummary() {
    const target = el("graphContent");
    target.replaceChildren(textNode("p", "Loading..."));
    try {
      const resp = await fetch(apiBase() + "/v1/graph?limit=40");
      const data = await resp.json();
      target.replaceChildren();
      const s = data.summary;
      target.appendChild(
        textNode("p", "Nodes: " + s.total_nodes + " | Edges: " + s.total_edges)
      );
      data.edges.slice(0, 15).forEach((edge) => {
        target.appendChild(
          textNode("div", edge.source + " —[" + edge.relation + "]→ " + edge.target, "status-pill")
        );
      });
    } catch (_err) {
      target.replaceChildren(textNode("p", I18N[currentLang].offlineHint));
    }
  }

  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
      btn.classList.add("active");
      const view = btn.dataset.view;
      el("view-" + view).classList.add("active");
      if (view === "daily") loadDaily();
      if (view === "library") loadLibrary();
      if (view === "graph") loadGraphSummary();
    });
  });

  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      el("queryInput").value = chip.dataset.prompt || "";
    });
  });

  el("langSelect").addEventListener("change", (e) => applyLanguage(e.target.value));
  el("themeToggle").addEventListener("click", () => {
    darkMode = !darkMode;
    document.body.setAttribute("data-theme", darkMode ? "dark" : "light");
  });
  el("largeTextToggle").addEventListener("click", () => {
    largeText = !largeText;
    document.body.classList.toggle("large-text", largeText);
  });
  el("checkHealthBtn").addEventListener("click", checkApiHealth);
  el("askBtn").addEventListener("click", submitGuidance);

  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
})();

