/* ==========================================================================
   BAYYIN (بَيِّن) — Live 4-Lab Edge Controller + Reactive 3D Phone + GSAP 3
   ========================================================================== */

const API_BASE = "https://bayyin-nlp-api.quran1.workers.dev";
const HISTORY_KEY = "bayyin_cyber_history_v3";

const PRESETS = {
  bank: {
    sender: "01122334455",
    body: "عميل البنك الأهلي العزيز: تم إيقاف بطاقتك البنكية مؤقتاً لعدم تحديث البيانات. حدث فوراً عبر cib-verify-eg.top/login وأدخل CVV",
  },
  prize: {
    sender: "01099887766",
    body: "مبروق كسب 50000 جنيه من فودفون كاش! اضغط على الراابط bit.ly/eg-win99 وسجل بيانات الكارت فوراً",
  },
  wallet: {
    sender: "01234567890",
    body: "يا أستاذ معلش حولتلك 1500 جنيه فودافون كاش بالغلط والله، رجعهملي سريع على 01055443322",
  },
  otp: {
    sender: "NBE",
    body: "رمز التحقق الخاص بك هو 482910. صالح لمدة 5 دقائق. لا تشاركه مع أي شخص. البنك الأهلي المصري",
  },
  safe: {
    sender: "01012345678",
    body: "ألف مبروك يا يوسف على التخرج والنجاح، عقبال الدكتوراه يا صاحبي!",
  },
};

const SCAM_ANATOMY = [
  {
    id: "bank",
    label: "انتحال البنوك",
    sender: "01122334455",
    sample: PRESETS.bank.body,
    psych: [
      "استغلال الخوف المفاجئ من إيقاف البطاقة البنكية أو تجميد الرصيد.",
      "ضغط زمني مفتعل (فوراً) لمنع الضحية من الاتصال بالخط الساخن للبنك.",
    ],
    tech: [
      "Lab 1 NER يكشف أن المرسل رقم موبايل 011 شخصي وليس معرّف NBE الرسمي.",
      "رابط تصيد خارجي (.top) وطلب رمز CVV السري.",
    ],
  },
  {
    id: "prize",
    label: "الجوائز الوهمية",
    sender: "01099887766",
    sample: PRESETS.prize.body,
    psych: [
      "إغراء مالي ضخم (50,000 جنيه) دون أي اشتراك مسبق في مسابقة.",
      "استعجال لتسجيل بيانات الكارت قبل انتهاء المهلة الوهمية.",
    ],
    tech: [
      "تمويه إملائي متعمد (مبروق / فودفون / الراابط) يكشفه Lab 3 Char N-Grams.",
      "رابط مختصر (bit.ly) لإخفاء الموقع الاحتيالي.",
    ],
  },
  {
    id: "wallet",
    label: "فودافون كاش بالغلط",
    sender: "01234567890",
    sample: PRESETS.wallet.body,
    psych: [
      "استغلال التعاطف والشهامة المصرية (معلش بالغلط والله).",
      "إشعار نصي عادي مزيف بدون تحويل فعلي على المحفظة.",
    ],
    tech: [
      "Lab 2 يستخرج رقم موبايل ثانٍ مخصص لاستقبال أموال الضحية.",
      "Lab 4 Word2Vec يطابق النمط الدلالي المباشر لاحتيال المحافظ.",
    ],
  },
  {
    id: "delivery",
    label: "شحن وبريد وهمي",
    sender: "EG-POST",
    sample: "البريد المصري: شحنتك رقم EG88412 معلقة بالجمارك. حدث العنوان وادفع 35 جنيه رسوم عبر eg-post-track.xyz/pay",
    psych: [
      "مبلغ زهيد (35 جنيه) لتقليل الشك وسرقة بيانات الكارت كاملاً.",
      "استغلال انتظار المستخدم لشحنة أونلاين.",
    ],
    tech: [
      "نطاق مزيف (.xyz) بدلاً من egyptpost.org الرسمي.",
      "عدم تطابق اسم المرسل مع الكيان الحكومي المذكور.",
    ],
  },
  {
    id: "job",
    label: "وظائف وربح سريع",
    sender: "01554433221",
    sample: "فرصة عمل من المنزل بدخل يومي 3500 جنيه! لايكات على تيك توك وتواصل واتساب على 01055443322 أو bit.ly/job-eg",
    psych: [
      "وعود بدخل يومي مبالغ فيه بدون خبرة مسبقة.",
      "نقل الضحية لمحادثة خاصة لطلب إيداع أو رسوم تسجيل.",
    ],
    tech: [
      "تزامن وعد الدخل اليومي مع رابط مختصر ورقم شخصي.",
      "Lab 4 Word2Vec يصنفها مباشرة ضمن الوظائف الوهمية.",
    ],
  },
];

const $ = (s) => document.querySelector(s);
const smsInput = $("#sms-input");
const senderInput = $("#sender-input");
const analyzeBtn = $("#analyze-btn");
const pasteBtn = $("#paste-btn");
const inlineError = $("#inline-error");
const edgePillText = $("#edge-pill-text");
const phoneRig = $("#phone-rig");
const phoneVerdictSvg = $("#phone-verdict-svg");
const phoneVerdictTitle = $("#phone-verdict-title");
const phoneVerdictRisk = $("#phone-verdict-risk");
const phoneWhyList = $("#phone-why-list");
const phoneActionBtn = $("#phone-action-btn");
const phoneActionSvg = $("#phone-action-svg");
const phoneActionText = $("#phone-action-text");
const orbitIconL = $("#orbit-icon-l");
const orbitIconR = $("#orbit-icon-r");
const xrayPanel = $("#xray-panel");
const xrayVerdictLabel = $("#xray-verdict-label");
const xrayCatTag = $("#xray-cat-tag");
const xraySenderTag = $("#xray-sender-tag");
const xrayLatencyTag = $("#xray-latency-tag");
const xrayMessageWell = $("#xray-message-well");
const xrayReasonsList = $("#xray-reasons-list");
const xrayEntitiesWrap = $("#xray-entities-wrap");
const xrayAdviceBox = $("#xray-advice-box");
const otpBanner = $("#otp-banner");
const otpDigits = $("#otp-digits");
const historyDrawer = $("#history-drawer");
const drawerBackdrop = $("#drawer-backdrop");
const historyListEl = $("#history-list");
const historyCountEl = $("#history-count");
const toastStack = $("#toast-stack");

let currentScan = null;

// ==========================================================================
// 1. CINEMATIC GSAP 3 INTRO + AMBIENT CYAN PARTICLES + 3D PHONE PARALLAX
// ==========================================================================
function initParticles() {
  const canvas = $("#hero-particles");
  if (!canvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const ctx = canvas.getContext("2d");
  let w = 0, h = 0;
  const pts = [];

  const resize = () => {
    w = canvas.width = canvas.offsetWidth || window.innerWidth;
    h = canvas.height = canvas.offsetHeight || window.innerHeight;
  };
  resize();
  window.addEventListener("resize", resize);

  const count = window.innerWidth < 768 ? 24 : 52;
  for (let i = 0; i < count; i++) {
    pts.push({
      x: Math.random() * w,
      y: Math.random() * h,
      r: 0.8 + Math.random() * 1.9,
      vy: -0.15 - Math.random() * 0.4,
      vx: (Math.random() - 0.5) * 0.25,
      a: 0.25 + Math.random() * 0.65,
    });
  }

  let visible = true;
  new IntersectionObserver((e) => { visible = e[0]?.isIntersecting ?? true; }, { threshold: 0.02 }).observe(canvas);

  function frame() {
    requestAnimationFrame(frame);
    if (!visible) return;
    ctx.clearRect(0, 0, w, h);
    for (const p of pts) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.y < -10) { p.y = h + 10; p.x = Math.random() * w; }
      if (p.x < -10) p.x = w + 10;
      if (p.x > w + 10) p.x = -10;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(94, 238, 255, ${p.a})`;
      ctx.fill();
    }
  }
  frame();
}

function initMotion() {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const stage = $("#intro-stage");

  if (reduced || typeof gsap === "undefined") {
    if (stage) stage.classList.add("is-done");
    document.body.classList.remove("intro-locked");
    return;
  }

  gsap.registerPlugin(ScrollTrigger);
  document.body.classList.add("intro-locked");

  const steps = [
    "LAB 01 // NER IMPERSONATION SHIELD",
    "LAB 02 // ARABIC REGEX EXTRACTOR",
    "LAB 03 // 80K WORD+CHAR TF-IDF",
    "LAB 04 // 64-D WORD2VEC SGNS ONLINE",
  ];
  const telEl = $("#intro-telemetry");

  const finishIntro = () => {
    if (stage.classList.contains("is-done")) return;
    stage.classList.add("is-done");
    document.body.classList.remove("intro-locked");

    gsap.from([".hero-center-col > *", ".phone-rig", ".glass-feature-card", ".hero-stats-capsule"], {
      y: 22,
      opacity: 0,
      duration: 0.52,
      stagger: 0.055,
      ease: "power3.out",
      clearProps: "transform,opacity",
    });
    if (typeof ScrollTrigger !== "undefined") ScrollTrigger.refresh();
  };

  const tl = gsap.timeline({ onComplete: finishIntro });
  tl.to(".intro-emblem-ring", { opacity: 1, scale: 1, duration: 0.4, ease: "power3.out" })
    .to(".intro-word", { opacity: 1, y: 0, duration: 0.34, ease: "power3.out" }, "-=0.2")
    .to([".intro-telemetry", ".intro-meter"], { opacity: 1, duration: 0.2 }, "-=0.14")
    .to(".intro-laser", { opacity: 1, scaleX: 1, duration: 0.14 }, "-=0.14")
    .to(".intro-laser", { y: "106vh", duration: 0.82, ease: "power2.inOut" }, "-=0.05")
    .to(
      ".intro-meter-fill",
      {
        scaleX: 1,
        duration: 0.82,
        ease: "power2.inOut",
        onUpdate: function () {
          const i = Math.min(steps.length - 1, Math.floor(this.progress() * steps.length));
          if (telEl) telEl.textContent = steps[i];
        },
      },
      "<"
    )
    .to([".intro-core", ".intro-skip", ".intro-laser"], { opacity: 0, scale: 0.95, duration: 0.22, ease: "power2.in" })
    .to(".intro-shutter--top", { yPercent: -104, duration: 0.48, ease: "expo.inOut" }, "-=0.05")
    .to(".intro-shutter--bottom", { yPercent: 104, duration: 0.48, ease: "expo.inOut" }, "<");

  $("#intro-skip")?.addEventListener("click", () => {
    tl.kill();
    finishIntro();
  });

  gsap.utils.toArray(".reveal-up").forEach((el) => {
    gsap.from(el, {
      y: 22,
      opacity: 0,
      duration: 0.5,
      ease: "power3.out",
      clearProps: "transform,opacity",
      scrollTrigger: { trigger: el, start: "top 92%", once: true },
    });
  });

  // Subtle Interactive Mouse Tilt on 3D Phone (Desktop Hover Only)
  if (window.matchMedia("(hover: hover)").matches && phoneRig) {
    $("#hero")?.addEventListener("pointermove", (e) => {
      const rx = ((e.clientY / window.innerHeight) - 0.5) * -8 + 5;
      const ry = ((e.clientX / window.innerWidth) - 0.5) * 12 - 17;
      phoneRig.style.transform = `rotateY(${ry.toFixed(1)}deg) rotateX(${rx.toFixed(1)}deg) rotateZ(2.2deg)`;
    });
  }
}

// ==========================================================================
// 2. LIVE CLOUDFLARE EDGE API + OFFLINE LAB 2 FALLBACK
// ==========================================================================
async function checkEdgeHealth() {
  try {
    const ctrl = new AbortController();
    const tid = setTimeout(() => ctrl.abort(), 5000);
    const res = await fetch(`${API_BASE}/health`, { signal: ctrl.signal });
    clearTimeout(tid);
    if (res.ok) {
      edgePillText.textContent = "يعمل أونلاين وأوفلاين";
      return;
    }
  } catch (_) {}
  edgePillText.textContent = "وضع أوفلاين (درع Lab 2)";
}

function runOfflineFallback(sender, body) {
  const t0 = performance.now();
  const raw = body || "";
  const urlRe = /(?:https?:\/\/\S+|(?:bit\.ly|tinyurl\.com|cutt\.ly)\/\S+|\b[a-zA-Z0-9-]+\.(?:xyz|top|site|club|online|click)\/\S*)/gi;
  const phoneRe = /(?<!\d)(?:\+?20)?0?1[0125]\d{8}(?!\d)/g;
  const urls = [...raw.matchAll(urlRe)].map((m) => ({ text: m[0], start: m.index, end: m.index + m[0].length }));
  const phones = [...raw.matchAll(phoneRe)].map((m) => ({ text: m[0], start: m.index, end: m.index + m[0].length }));

  const rules = [
    ["fake_prize_trigger", "ادعاء بالفوز بجائزة مالية وهمية", 0.42, /(?:مبرو+[كق]\s*(?:كسبت?|فزت|ربحت?)|تم\s*اختيار\s*رقمك)/gi],
    ["sensitive_data_request", "طلب بيانات بنكية أو CVV حساسة", 0.5, /(?:بيانات\s*(?:الكارت|البطاق[ةه])|cvv|الرقم\s*السري)/gi],
    ["urgency_threat", "أسلوب إلحاح وتهديد بإيقاف البطاقة", 0.36, /(?:تم\s*(?:ايقاف|إيقاف|تعليق|تجميد)|حدث\s*فورا|تحديث\s*البيانات)/gi],
    ["wallet_mistake_scam", "حيلة تحويل محفظة بالغلط", 0.5, /(?:حولت(?:لك|هم).{0,25}بالغلط|رجعهم(?:لي)?)/gi],
  ];

  let risk = 0;
  const matched = [];
  const reasons = [];
  const spans = [];

  for (const [id, reason, w, re] of rules) {
    const ms = [...raw.matchAll(re)];
    if (ms.length) {
      matched.push(id);
      reasons.push(reason);
      risk += w;
      ms.forEach((m) => spans.push({ text: m[0], start: m.index, end: m.index + m[0].length, type: id, severity: "high" }));
    }
  }
  if (urls.length) {
    risk += 0.35;
    reasons.push(`وجود رابط مشبوه (${urls[0].text})`);
    urls.forEach((u) => spans.push({ ...u, type: "suspicious_url", severity: "high" }));
  }

  const otpCue = /(?:رمز\s*التحقق|كود\s*التفعيل|OTP|verification\s*code)/i.test(raw);
  const otpMatch = raw.replace(phoneRe, "").match(/(?<!\d)\d{4,8}(?!\d)/);
  const isOtp = otpCue && !urls.length && !matched.includes("sensitive_data_request") && Boolean(otpMatch);
  if (isOtp) risk = 0;

  const score = Math.round(Math.min(1, risk) * 100);
  const status = score >= 75 ? "SCAM" : score >= 40 ? "SUSPICIOUS" : isOtp ? "OTP" : "SAFE";

  return {
    sender,
    body,
    latency_ms: Math.round((performance.now() - t0) * 100) / 100,
    _engine: "Offline Lab 2",
    status,
    risk_score: score,
    disable_links: status === "SCAM" || status === "SUSPICIOUS",
    category_ar: status === "SCAM" ? "رسالة نصب واحتيال" : status === "OTP" ? "كود تفعيل (OTP)" : "رسالة آمنة",
    recommendation_ar:
      status === "SCAM"
        ? "احذر! لا تضغط على أي رابط ولا تشارك بياناتك. تم حظر الرابط تلقائياً."
        : status === "OTP"
          ? `كود تفعيل آمن (${otpMatch[0]}) — لا تشاركه مع أي شخص.`
          : "رسالة آمنة تماماً لا تحتوي على مؤشرات احتيال.",
    reasons_ar: reasons,
    highlighted_spans: spans,
    extracted: {
      urls: urls.map((u) => u.text),
      suspicious_urls: urls.map((u) => u.text),
      phones: phones.map((p) => p.text),
      amounts: [],
      otp_code: isOtp ? otpMatch[0] : null,
      entities: [],
      sender_type: "UNKNOWN",
    },
    labs_breakdown: {
      lab_1_inspector_ner: { risk_score: 0, impersonation_detected: false },
      lab_2_regex_shield: { risk_score: score, matched_rules: matched },
      lab_3_tfidf_ngrams: { scam_probability: score, top_suspicious_ngrams: [] },
      lab_4_word2vec_sgns: { scam_probability: score, semantic_category_ar: "درع محلي" },
    },
  };
}

async function analyzeWithApi(sender, body) {
  try {
    const res = await fetch(`${API_BASE}/api/v1/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sender: sender.trim(), body: body.trim() }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    data._engine = "4-Lab Edge";
    return data;
  } catch (_) {
    return runOfflineFallback(sender, body);
  }
}

// ==========================================================================
// 3. LIVE SYNC RENDERER (UPDATES BOTH 3D PHONE & X-RAY REPORT PANEL)
// ==========================================================================
function esc(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderHighlighted(text, spans) {
  if (!spans || !spans.length) return esc(text);
  const sorted = [...spans]
    .filter((s) => typeof s.start === "number" && typeof s.end === "number" && s.end > s.start)
    .sort((a, b) => a.start - b.start);

  let html = "";
  let cur = 0;
  for (const sp of sorted) {
    if (sp.start < cur) continue;
    html += esc(text.slice(cur, sp.start));
    const isLtr = sp.type === "suspicious_url" || sp.type === "egyptian_phone";
    const cls = isLtr ? "xray-span xray-span--ltr" : "xray-span";
    const inner = isLtr ? `<bdi dir="ltr">${esc(text.slice(sp.start, sp.end))}</bdi>` : esc(text.slice(sp.start, sp.end));
    html += `<mark class="${cls}">${inner}</mark>`;
    cur = sp.end;
  }
  html += esc(text.slice(cur));
  return html;
}

function shortenPhoneReason(r) {
  const txt = String(r);
  if (txt.includes("رابط")) return "وجود رابط مشبوه";
  if (txt.includes("إيقاف") || txt.includes("استعجال") || txt.includes("تهديد")) return "أسلوب إلحاح وتهديد";
  if (txt.includes("انتحال")) return "انتحال اسم بنك";
  if (txt.includes("بيانات") || txt.includes("CVV")) return "طلب بيانات بنكية سرية";
  if (txt.includes("جائزة") || txt.includes("مسابقة")) return "ادعاء جائزة وهمية";
  if (txt.includes("بالخطأ") || txt.includes("بالغلط")) return "حيلة تحويل بالغلط";
  return txt.length > 34 ? `${txt.slice(0, 32)}…` : txt;
}

function renderVerdict(data) {
  currentScan = data;
  const status = data.status || "SAFE";
  const risk = Math.max(0, Math.min(100, Math.round(Number(data.risk_score ?? 0))));

  // --- A. UPDATE FLOATING 3D PHONE LIVE ---
  phoneRig.dataset.status = status;
  const phoneTitles = {
    SCAM: "احتيال مؤكد",
    SUSPICIOUS: "رسالة مشبوهة",
    OTP: "كود OTP آمن",
    SAFE: "رسالة آمنة",
  };
  const phoneIconMap = {
    SCAM: "#icon-ph-warning-bold",
    SUSPICIOUS: "#icon-ph-shield-warning-bold",
    OTP: "#icon-ph-shield-check-bold",
    SAFE: "#icon-ph-check-circle-bold",
  };

  phoneVerdictSvg.setAttribute("href", phoneIconMap[status] || "#icon-ph-warning-bold");
  orbitIconL.setAttribute("href", phoneIconMap[status] || "#icon-ph-warning-bold");
  orbitIconR.setAttribute("href", phoneIconMap[status] || "#icon-ph-warning-bold");
  phoneVerdictTitle.textContent = phoneTitles[status] || "رسالة آمنة";
  phoneVerdictRisk.textContent = `نسبة الخطورة: ${risk}%`;

  const rawReasons = data.reasons_ar && data.reasons_ar.length ? data.reasons_ar : [];
  if (rawReasons.length) {
    const shortList = [...new Set(rawReasons.map(shortenPhoneReason))].slice(0, 3);
    phoneWhyList.innerHTML = shortList
      .map((item) => `<li><span class="phone-why-dot"></span><span>${esc(item)}</span></li>`)
      .join("");
  } else if (status === "OTP") {
    phoneWhyList.innerHTML = `
      <li><span class="phone-why-dot"></span><span>كود تحقق رسمي بدون روابط</span></li>
      <li><span class="phone-why-dot"></span><span>لا يطلب بيانات كارت أو CVV</span></li>
      <li><span class="phone-why-dot"></span><span>تحقق من المرسل: ${esc(data.sender || "بنك رسمي")}</span></li>`;
  } else {
    phoneWhyList.innerHTML = `
      <li><span class="phone-why-dot"></span><span>خالية من الروابط الخبيثة</span></li>
      <li><span class="phone-why-dot"></span><span>لا يوجد انتحال لجهة رسمية</span></li>
      <li><span class="phone-why-dot"></span><span>سياق لغوي طبيعي وآمن</span></li>`;
  }

  if (status === "SCAM" || status === "SUSPICIOUS") {
    phoneActionSvg.setAttribute("href", "#icon-ph-x-circle-bold");
    phoneActionText.textContent = "تم حظر الرابط تلقائياً";
  } else if (status === "OTP" && data.extracted?.otp_code) {
    phoneActionSvg.setAttribute("href", "#icon-ph-copy-bold");
    phoneActionText.textContent = `نسخ الكود: ${data.extracted.otp_code}`;
  } else {
    phoneActionSvg.setAttribute("href", "#icon-ph-check-circle-bold");
    phoneActionText.textContent = "رسالة آمنة وموثوقة";
  }

  // --- B. UPDATE FULL X-RAY FORENSIC PANEL ---
  xrayPanel.dataset.status = status;
  xrayVerdictLabel.textContent = `${phoneTitles[status] || status} • ${risk}%`;
  xrayCatTag.textContent = data.category_ar || "رسالة آمنة";
  xraySenderTag.innerHTML = `<bdi dir="ltr">Sender: ${esc(data.sender || "Unknown")}</bdi>`;
  xrayLatencyTag.innerHTML = `<bdi dir="ltr">${esc(String(data.latency_ms ?? 1))}ms • ${esc(data._engine || "4-Lab Edge")}</bdi>`;
  xrayAdviceBox.textContent = data.recommendation_ar || "";

  if (status === "OTP" && data.extracted?.otp_code) {
    otpDigits.innerHTML = `<bdi dir="ltr">${esc(data.extracted.otp_code)}</bdi>`;
    otpBanner.classList.add("is-visible");
  } else {
    otpBanner.classList.remove("is-visible");
  }

  xrayMessageWell.innerHTML = renderHighlighted(data.body || "", data.highlighted_spans || []);

  if (rawReasons.length) {
    xrayReasonsList.innerHTML = rawReasons
      .map((r) => `<li><svg class="icon icon-sm" aria-hidden="true"><use href="#icon-ph-warning-bold"></use></svg><span>${esc(r)}</span></li>`)
      .join("");
  } else {
    xrayReasonsList.innerHTML = `<li><svg class="icon icon-sm" aria-hidden="true"><use href="#icon-ph-check-circle-bold"></use></svg><span>لم يرصد المحرك أي روابط تصيد أو انتحال بنكي أو عبارات نصب في هذه الرسالة.</span></li>`;
  }

  // Extracted Entities
  const ex = data.extracted || {};
  const entHtml = [];
  (ex.suspicious_urls || []).forEach((u) => {
    entHtml.push(`<span class="entity-tag entity-tag--danger mono"><svg class="icon icon-xs" aria-hidden="true"><use href="#icon-ph-link-break-bold"></use></svg><bdi dir="ltr">${esc(u)}</bdi></span>`);
  });
  (ex.entities || []).forEach((e) => {
    entHtml.push(`<span class="entity-tag"><svg class="icon icon-xs" aria-hidden="true"><use href="#icon-ph-shield-warning-bold"></use></svg><span>${esc(e.text || e)}</span></span>`);
  });
  (ex.phones || []).forEach((p) => {
    entHtml.push(`<span class="entity-tag mono"><bdi dir="ltr">${esc(p)}</bdi></span>`);
  });
  if (!entHtml.length) {
    entHtml.push(`<span class="entity-tag">لا توجد روابط أو كيانات مشبوهة</span>`);
  }
  xrayEntitiesWrap.innerHTML = entHtml.join("");

  // 4-Lab Breakdown
  const lb = data.labs_breakdown || {};
  const l1 = lb.lab_1_inspector_ner || {};
  const l2 = lb.lab_2_regex_shield || {};
  const l3 = lb.lab_3_tfidf_ngrams || {};
  const l4 = lb.lab_4_word2vec_sgns || {};

  const s1 = Math.round(Number(l1.risk_score || 0));
  const s2 = Math.round(Number(l2.risk_score || 0));
  const s3 = Math.round(Number(l3.scam_probability || 0));
  const s4 = Math.round(Number(l4.scam_probability || 0));

  $("#lab1-val").textContent = `${s1}%`;
  $("#lab1-fill").style.width = `${s1}%`;
  $("#lab1-note").textContent = l1.impersonation_detected ? `انتحال مرصود: ${l1.impersonated_entity || ""}` : "لم يُرصد انتحال لجهة رسمية";

  $("#lab2-val").textContent = `${s2}%`;
  $("#lab2-fill").style.width = `${s2}%`;
  $("#lab2-note").textContent = l2.matched_rules?.length ? `قواعد مطابقة: ${l2.matched_rules.join("، ")}` : "لا توجد قواعد نصب مطابقة";

  $("#lab3-val").textContent = `${s3}%`;
  $("#lab3-fill").style.width = `${s3}%`;
  const prettyNg = (l3.top_suspicious_ngrams || []).slice(0, 3).map((ng) =>
    String(ng).replace(/__url__/gi, "رابط مشبوه").replace(/__phone__/gi, "رقم هاتف")
  );
  $("#lab3-note").textContent = prettyNg.length ? `أقوى عبارات: ${prettyNg.join("، ")}` : "توزيع عبارات طبيعي";

  $("#lab4-val").textContent = `${s4}%`;
  $("#lab4-fill").style.width = `${s4}%`;
  $("#lab4-note").textContent = l4.semantic_category_ar || "تمثيل دلالي 64 بُعد";
}

// ==========================================================================
// 4. HISTORY, TOASTS, ANATOMY TABS, FAQ & SCROLL-SPY
// ==========================================================================
function showToast(msg) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  toastStack.appendChild(el);
  requestAnimationFrame(() => el.classList.add("is-shown"));
  setTimeout(() => {
    el.classList.remove("is-shown");
    setTimeout(() => el.remove(), 240);
  }, 2600);
}

function loadHistory() {
  try { return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]"); }
  catch { return []; }
}

function saveHistory(result) {
  const list = loadHistory().filter((x) => x.body !== result.body);
  list.unshift({
    sender: result.sender || "",
    body: result.body,
    status: result.status,
    risk_score: Math.round(Number(result.risk_score ?? 0)),
    time: new Date().toLocaleTimeString("ar-EG", { hour: "2-digit", minute: "2-digit" }),
    full: result,
  });
  localStorage.setItem(HISTORY_KEY, JSON.stringify(list.slice(0, 20)));
  renderHistory();
}

function renderHistory() {
  const list = loadHistory();
  historyCountEl.textContent = String(list.length);
  if (!list.length) {
    historyListEl.innerHTML = `<p style="color:var(--ink-muted);text-align:center;padding:36px 12px;font-size:0.86rem">لا توجد رسائل مفحوصة بعد.</p>`;
    return;
  }
  historyListEl.innerHTML = list
    .map((item, i) => `
      <button type="button" class="history-item" data-h="${i}">
        <div style="display:flex;justify-content:space-between;font-size:0.75rem">
          <strong class="mono" style="color:${item.status === "SCAM" ? "#ff5b6e" : item.status === "OTP" ? "#fde68a" : "#34d399"}"><bdi dir="ltr">${esc(item.status)} • ${item.risk_score}%</bdi></strong>
          <span class="mono" style="color:var(--ink-muted)">${esc(item.time)}</span>
        </div>
        <p>${esc(item.body)}</p>
      </button>`)
    .join("");

  historyListEl.querySelectorAll("[data-h]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = loadHistory()[Number(btn.dataset.h)];
      if (!item) return;
      senderInput.value = item.sender;
      smsInput.value = item.body;
      renderVerdict(item.full);
      toggleDrawer(false);
    });
  });
}

function toggleDrawer(open) {
  historyDrawer.classList.toggle("is-open", open);
  drawerBackdrop.classList.toggle("is-open", open);
}

function initAnatomy() {
  const tabsWrap = $("#anatomy-tabs");
  const panelWrap = $("#anatomy-panel");

  const show = (id) => {
    const it = SCAM_ANATOMY.find((x) => x.id === id) || SCAM_ANATOMY[0];
    tabsWrap.querySelectorAll(".anatomy-tab").forEach((b) => b.classList.toggle("is-active", b.dataset.id === it.id));
    panelWrap.innerHTML = `
      <div>
        <div class="anatomy-sample">
          <div class="mono" style="font-size:0.74rem;color:#fda4af;margin-bottom:8px"><bdi dir="ltr">From: ${esc(it.sender)}</bdi></div>
          <div>${esc(it.sample)}</div>
        </div>
        <button type="button" id="try-anatomy-btn" class="btn-analyze-glow">
          <span>اختبر المثال ده في الفاحص الآن</span>
          <svg class="icon icon-sm" aria-hidden="true"><use href="#icon-ph-magnifying-glass-bold"></use></svg>
        </button>
      </div>
      <div class="anatomy-bullets">
        <div class="anatomy-box">
          <h4><svg class="icon icon-sm" style="color:var(--cyan-bright)" aria-hidden="true"><use href="#icon-ph-eye-bold"></use></svg><span>المحفزات النفسية</span></h4>
          <ul>${it.psych.map((p) => `<li>• ${esc(p)}</li>`).join("")}</ul>
        </div>
        <div class="anatomy-box">
          <h4><svg class="icon icon-sm" style="color:var(--crimson-bright)" aria-hidden="true"><use href="#icon-ph-flag-bold"></use></svg><span>المؤشرات التقنية</span></h4>
          <ul>${it.tech.map((t) => `<li>• ${esc(t)}</li>`).join("")}</ul>
        </div>
      </div>`;

    $("#try-anatomy-btn")?.addEventListener("click", () => {
      senderInput.value = it.sender;
      smsInput.value = it.sample;
      $("#hero").scrollIntoView({ behavior: "smooth" });
      runAnalysis({ save: true, scrollToXray: false });
    });
  };

  tabsWrap.innerHTML = SCAM_ANATOMY.map((it) => `<button type="button" class="anatomy-tab" data-id="${it.id}">${esc(it.label)}</button>`).join("");
  tabsWrap.querySelectorAll(".anatomy-tab").forEach((b) => b.addEventListener("click", () => show(b.dataset.id)));
  show(SCAM_ANATOMY[0].id);
}

function initFaq() {
  document.querySelectorAll(".faq-q").forEach((btn) => {
    btn.addEventListener("click", () => {
      const parent = btn.closest(".faq-item");
      const wasOpen = parent.classList.contains("is-open");
      document.querySelectorAll(".faq-item").forEach((x) => x.classList.remove("is-open"));
      if (!wasOpen) parent.classList.add("is-open");
    });
  });
}

function initScrollEffects() {
  const header = $("#site-header");
  window.addEventListener("scroll", () => {
    header?.classList.toggle("is-scrolled", window.scrollY > 24);
  }, { passive: true });

  const links = [...document.querySelectorAll(".nav-menu a[href^='#']")];
  const secs = links.map((a) => ({ a, el: document.querySelector(a.getAttribute("href")) })).filter((x) => x.el);
  if (!secs.length || typeof IntersectionObserver === "undefined") return;
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      links.forEach((l) => l.classList.remove("is-active"));
      const m = secs.find((s) => s.el === en.target);
      if (m) m.a.classList.add("is-active");
    });
  }, { rootMargin: "-30% 0px -55% 0px", threshold: 0.05 });
  secs.forEach((s) => io.observe(s.el));
}

// ==========================================================================
// 5. MAIN USER ACTIONS
// ==========================================================================
async function runAnalysis({ save = true, scrollToXray = false } = {}) {
  const body = smsInput.value.trim();
  const sender = senderInput.value.trim();
  inlineError.classList.remove("is-visible");

  if (!body) {
    inlineError.textContent = "من فضلك الصق أو اكتب نص الرسالة أولاً عشان بَيِّن يحللها.";
    inlineError.classList.add("is-visible");
    smsInput.focus();
    return;
  }

  analyzeBtn.disabled = true;
  phoneVerdictTitle.textContent = "جاري الفحص...";
  const data = await analyzeWithApi(sender, body);
  analyzeBtn.disabled = false;

  renderVerdict(data);
  if (save) saveHistory(data);
  if (scrollToXray) {
    $("#xray-section").scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

async function handlePaste() {
  try {
    const clip = await navigator.clipboard.readText();
    if (clip && clip.trim()) {
      smsInput.value = clip.trim();
      showToast("تم لصق الرسالة بنجاح — جاري التحليل الفوري...");
      runAnalysis({ save: true, scrollToXray: false });
    } else {
      showToast("الحافظة فاضية — انسخ الرسالة الأول ثم اضغط لصق.");
    }
  } catch {
    smsInput.focus();
    showToast("اضغط Ctrl + V للصق الرسالة داخل المربع.");
  }
}

async function sendFeedback(label) {
  if (!currentScan) return;
  try {
    await fetch(`${API_BASE}/api/v1/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sender: currentScan.sender || "", body: currentScan.body || "", user_label: label }),
    });
  } catch (_) {}
  showToast(label === "SCAM" ? "شكراً! تم تسجيل البلاغ بنجاح." : "شكراً! تم تسجيل ملاحظتك بأن الرسالة آمنة.");
}

document.addEventListener("DOMContentLoaded", () => {
  initParticles();
  initMotion();
  initScrollEffects();
  checkEdgeHealth();
  renderHistory();
  initAnatomy();
  initFaq();

  analyzeBtn.addEventListener("click", () => runAnalysis({ save: true, scrollToXray: true }));
  pasteBtn.addEventListener("click", handlePaste);
  smsInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      runAnalysis({ save: true, scrollToXray: false });
    }
  });

  document.querySelectorAll("[data-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = PRESETS[btn.dataset.preset];
      if (!p) return;
      document.querySelectorAll(".quick-chip").forEach((c) => c.classList.toggle("is-active", c.dataset.preset === btn.dataset.preset));
      senderInput.value = p.sender;
      smsInput.value = p.body;
      runAnalysis({ save: true, scrollToXray: false });
    });
  });

  phoneActionBtn.addEventListener("click", async () => {
    if (currentScan?.status === "OTP" && currentScan.extracted?.otp_code) {
      try {
        await navigator.clipboard.writeText(currentScan.extracted.otp_code);
        showToast(`تم نسخ الكود بأمان: ${currentScan.extracted.otp_code}`);
      } catch {
        showToast(`الكود: ${currentScan.extracted.otp_code}`);
      }
    } else {
      $("#xray-section").scrollIntoView({ behavior: "smooth" });
    }
  });

  $("#copy-otp-btn")?.addEventListener("click", async () => {
    const code = otpDigits.textContent.trim();
    if (!code) return;
    try { await navigator.clipboard.writeText(code); showToast(`تم نسخ رمز التحقق: ${code}`); }
    catch { showToast(`رمز التحقق: ${code}`); }
  });

  $("#fb-scam-btn")?.addEventListener("click", () => sendFeedback("SCAM"));
  $("#fb-safe-btn")?.addEventListener("click", () => sendFeedback("SAFE"));

  $("#open-history-btn")?.addEventListener("click", () => toggleDrawer(true));
  $("#close-history-btn")?.addEventListener("click", () => toggleDrawer(false));
  drawerBackdrop?.addEventListener("click", () => toggleDrawer(false));
  $("#clear-history-btn")?.addEventListener("click", () => {
    localStorage.removeItem(HISTORY_KEY);
    renderHistory();
    showToast("تم مسح سجل الفحص");
  });

  // Live initial scan populating the X-Ray panel while keeping the Hero input placeholder crisp
  // and keeping the 3D Phone showcasing the iconic Scam Alert live!
  analyzeWithApi(PRESETS.bank.sender, PRESETS.bank.body).then((data) => {
    renderVerdict(data);
  });
});
