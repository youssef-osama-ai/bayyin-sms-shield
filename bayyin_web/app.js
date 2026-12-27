/* ==========================================================================
   BAYYIN (بَيِّن) — Live 4-Lab + Stage-5 Edge Controller (Crimson Editorial)
   ========================================================================== */

const API_BASE = "https://bayyin-nlp-api.quran1.workers.dev";

const PRESETS = {
  bank: {
    sender: "",
    body: "عميلنا العزيز، تم إيقاف حسابك البنكي مؤقتاً بسبب نشاط غير معتاد. لاستعادة الحساب فوراً، برجاء إرسال رقم البطاقة وكود OTP إلى فريق الدعم خلال 10 دقائق. في حالة عدم تأكيد البيانات سيتم إلغاء الحساب نهائياً.",
  },
  calm: {
    sender: "",
    body: "عميلنا العزيز، حرصاً على استمرار الاستفادة من خدمات البنك الأهلي المصري، نود إحاطتكم بأنه تم تحديث إجراءات التحقق من بيانات الحساب ضمن المراجعة الدورية. يرجى مراجعة بيانات حسابكم من خلال صفحة التحقق المرفقة، والتأكد من تطابق بيانات صاحب الحساب مع البيانات المسجلة لدينا. في حال عدم إتمام المراجعة، قد يتطلب الأمر إعادة تفعيل بعض الخدمات المصرفية لاحقاً.",
  },
  advisory: {
    sender: "",
    body: 'تحذير أمني لمستخدمي الخدمات المصرفية: انتشرت مؤخراً رسائل نصية تحمل عبارات مثل: "تم إيقاف حسابك، يرجى إرسال رقم البطاقة ورمز OTP لتأكيد هويتك"، وتدّعي أنها مرسلة من البنوك. هذه الرسائل مزيفة، ولا ينبغي اتباع التعليمات الواردة فيها. لا تشارك بياناتك السرية، وتحقق من أي إشعار من خلال تطبيق البنك الرسمي.',
  },
  hijack: {
    sender: "",
    body: "إشعار أمني مهم لعملاء الخدمات المصرفية: نود تنبيهكم إلى انتشار رسائل احتيالية تطلب من العملاء مشاركة رموز OTP وبيانات البطاقات، ونؤكد ضرورة عدم إرسال هذه المعلومات لأي شخص. ولضمان عدم تأثر حسابكم بإجراءات الحماية الجديدة، يرجى استكمال مراجعة بيانات الحساب عبر نموذج التحقق المرفق.",
  },
  safe: {
    sender: "NBE",
    body: "عميلنا العزيز، نحيطكم علماً بأنه تم تنفيذ عملية شراء باستخدام بطاقتكم البنكية بنجاح. يمكنكم مراجعة تفاصيل العملية من خلال تطبيق البنك الأهلي المصري الرسمي. شكراً لاستخدام خدماتنا.",
  },
};

const $ = (s) => document.querySelector(s);
const smsInput = $("#sms-input");
const senderInput = $("#sender-input");
const analyzeBtn = $("#analyze-btn");
const pasteBtn = $("#paste-btn");
const inlineError = $("#inline-error");
const edgeStatusText = $("#edge-status-text");
const xrayPanel = $("#xray-panel");

let lastResult = null;

// Load verified Phosphor icon sprite inline so <use href="#ph-..."> works everywhere
async function loadIconSprite() {
  try {
    const res = await fetch("assets/icons-sprite-crimson.svg?v=4.0");
    if (res.ok) {
      $("#sprite-host").innerHTML = await res.text();
    }
  } catch (_) {
    // Non-blocking fallback
  }
}

async function checkEdgeHealth() {
  try {
    const r = await fetch(`${API_BASE}/health`);
    if (r.ok) {
      const data = await r.json();
      edgeStatusText.textContent = data.models_ready ? "محرك بَيِّن السحابي جاهز" : "متصل بالخادم";
    }
  } catch (_) {
    edgeStatusText.textContent = "جاهز للتحليل";
  }
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderHighlighted(body, spans) {
  if (!spans || !spans.length) return escapeHtml(body);
  const sorted = [...spans].sort((a, b) => a.start - b.start);
  let out = "";
  let cursor = 0;
  for (const sp of sorted) {
    if (sp.start < cursor) continue;
    out += escapeHtml(body.slice(cursor, sp.start));
    const cls = sp.severity === "medium" ? "hl-mark medium" : "hl-mark";
    out += `<mark class="${cls}" title="${escapeHtml(sp.label_ar || sp.type)}">${escapeHtml(body.slice(sp.start, sp.end))}</mark>`;
    cursor = sp.end;
  }
  out += escapeHtml(body.slice(cursor));
  return out;
}

function renderXray(res) {
  lastResult = res;
  xrayPanel.hidden = false;

  const statusMap = {
    SCAM: { label: "احتيال مؤكد", cls: "scam" },
    SUSPICIOUS: { label: "رسالة مشبوهة", cls: "suspicious" },
    OTP: { label: "كود تحقق آمن (OTP)", cls: "otp" },
    SAFE: { label: "رسالة آمنة", cls: "safe" },
  };
  const meta = statusMap[res.status] || statusMap.SAFE;

  const pill = $("#xray-verdict-pill");
  pill.className = `verdict-pill ${meta.cls}`;
  pill.textContent = `${meta.label} • خطورة ${res.risk_score}%`;

  $("#xray-risk-level").textContent = res.risk_level_ar || "—";
  $("#xray-confidence").textContent = `ثقة التوافق: ${res.confidence_score ?? 90}%`;
  const intent = res.decision_math?.detected_intent || "NORMAL_INFO";
  $("#xray-intent").textContent = intent;
  $("#xray-category").textContent = res.category_ar || "رسالة آمنة";
  $("#xray-latency").textContent = `${res.latency_ms ?? 1}ms • 4-Lab + Stage 5`;

  const disBanner = $("#xray-disagreement");
  if (res.disagreement_note_ar) {
    disBanner.textContent = res.disagreement_note_ar;
    disBanner.hidden = false;
  } else {
    disBanner.hidden = true;
  }

  $("#xray-highlighted-text").innerHTML = renderHighlighted(res.body, res.highlighted_spans);
  const legendEl = $("#xray-span-legend");
  if (res.highlighted_spans && res.highlighted_spans.length) {
    legendEl.innerHTML = res.highlighted_spans
      .slice(0, 6)
      .map((s) => `<span class="legend-chip">«${escapeHtml(s.text.slice(0, 34))}» ← ${escapeHtml(s.label_ar || s.type)}</span>`)
      .join("");
    legendEl.hidden = false;
  } else {
    legendEl.hidden = true;
  }

  const reasonsEl = $("#xray-reasons");
  const reasons = res.reasons_ar && res.reasons_ar.length
    ? res.reasons_ar
    : ["لم يرصد المحرك أي روابط تصيد أو انتحال بنكي أو طلب بيانات في هذه الرسالة."];
  reasonsEl.innerHTML = reasons.map((r) => `<li>${escapeHtml(r)}</li>`).join("");

  const ext = res.extracted || {};
  const extParts = [];
  if (ext.entities && ext.entities.length) {
    extParts.push(`<div><strong>الجهات المذكورة:</strong> ${ext.entities.map((e) => `<span class="entity-tag">${escapeHtml(e.text)}</span>`).join("")}</div>`);
  }
  if (ext.url_analysis && ext.url_analysis.length) {
    extParts.push(
      `<div><strong>الروابط:</strong> ${ext.url_analysis
        .map((u) => `<span class="entity-tag ${u.is_suspicious ? "url-bad" : ""}">${escapeHtml(u.host || u.url)}</span>`)
        .join("")}</div>`
    );
  }
  if (ext.phones && ext.phones.length) {
    extParts.push(`<div><strong>أرقام هاتف:</strong> ${ext.phones.map((p) => `<span class="entity-tag ltr">${escapeHtml(p)}</span>`).join("")}</div>`);
  }
  if (ext.otp_code) {
    extParts.push(`<div><strong>كود التحقق (OTP):</strong> <span class="entity-tag ltr">${escapeHtml(ext.otp_code)}</span></div>`);
  }
  $("#xray-extracted").innerHTML = extParts.length ? extParts.join("") : "لا توجد روابط أو كيانات أو أرقام هاتف داخل النص.";

  // 4-Lab Breakdown Cards
  const lb = res.labs_breakdown || {};
  const imp = res.layer_impacts || {};
  const labs = [
    {
      name: "Lab 1: NER والانتحال",
      score: imp.lab_1_ner?.score_pct ?? lb.lab_1_inspector_ner?.risk_score ?? 0,
      weight: imp.lab_1_ner?.weight_pct ?? 15,
      pts: imp.lab_1_ner?.risk_points ?? 0,
      detail: lb.lab_1_inspector_ner?.impersonation_detected
        ? `انتحال: ${lb.lab_1_inspector_ner.impersonated_entity}`
        : ext.entities?.length
        ? `جهة مذكورة دون إثبات انتحال`
        : "لم يُرصد انتحال لجهة رسمية",
    },
    {
      name: "Lab 2: Regex والسياق",
      score: imp.lab_2_regex?.score_pct ?? lb.lab_2_regex_shield?.risk_score ?? 0,
      weight: imp.lab_2_regex?.weight_pct ?? 25,
      pts: imp.lab_2_regex?.risk_points ?? 0,
      detail: lb.lab_2_regex_shield?.matched_rules?.length
        ? `قواعد مطابقة: ${lb.lab_2_regex_shield.matched_rules.join("، ")}`
        : "لا توجد قواعد نصب مطابقة",
    },
    {
      name: "Lab 3: TF-IDF N-Grams",
      score: imp.lab_3_tfidf?.score_pct ?? lb.lab_3_tfidf_ngrams?.scam_probability ?? 0,
      weight: imp.lab_3_tfidf?.weight_pct ?? 40,
      pts: imp.lab_3_tfidf?.risk_points ?? 0,
      detail: lb.lab_3_tfidf_ngrams?.top_suspicious_ngrams?.length
        ? `أقوى عبارات: ${lb.lab_3_tfidf_ngrams.top_suspicious_ngrams.slice(0, 3).join("، ")}`
        : "سياق لغوي طبيعي",
    },
    {
      name: "Lab 4: Word2Vec الدلالي",
      score: imp.lab_4_w2v?.score_pct ?? lb.lab_4_word2vec_sgns?.scam_probability ?? 0,
      weight: imp.lab_4_w2v?.weight_pct ?? 20,
      pts: imp.lab_4_w2v?.risk_points ?? 0,
      detail: lb.lab_4_word2vec_sgns?.semantic_category_ar || "سياق طبيعي",
    },
  ];

  $("#xray-labs-grid").innerHTML = labs
    .map(
      (l) => `
      <div class="lab-card">
        <div class="lab-card-top">
          <span class="lab-name">${escapeHtml(l.name)}</span>
          <span class="lab-score ltr">${Math.round(l.score)}%</span>
        </div>
        <div class="lab-meta">وزن ${l.weight}% • أثر +${l.pts} نقطة</div>
        <div class="lab-bar"><div class="lab-bar-fill" style="width:${Math.min(100, Math.max(0, l.score))}%"></div></div>
        <div class="lab-detail">${escapeHtml(l.detail)}</div>
      </div>`
    )
    .join("");

  const dm = res.decision_math || {};
  const eq = `0.15×${Math.round(labs[0].score)} + 0.25×${Math.round(labs[1].score)} + 0.40×${Math.round(labs[2].score)} + 0.20×${Math.round(labs[3].score)} = ${dm.base_weighted_score ?? res.risk_score}%`;
  const ov = dm.override_reason_ar ? ` | ${dm.override_reason_ar}` : "";
  $("#xray-math-box").textContent = `معادلة القرار (مجموع الأوزان = 100%): ${eq}${ov}`;

  $("#xray-recommendation").textContent = res.recommendation_ar || "";
  $("#fb-thanks").hidden = true;
  xrayPanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function runAnalysis() {
  const body = smsInput.value.trim();
  const sender = senderInput.value.trim();
  if (!body) {
    inlineError.textContent = "من فضلك الصق نص الرسالة أولاً ثم اضغط تحليل.";
    inlineError.hidden = false;
    return;
  }
  inlineError.hidden = true;
  analyzeBtn.disabled = true;
  const orig = analyzeBtn.innerHTML;
  analyzeBtn.textContent = "جاري التحليل...";

  try {
    const resp = await fetch(`${API_BASE}/api/v1/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ body, sender }),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    renderXray(data);
  } catch (err) {
    inlineError.textContent = "تعذر الاتصال بمحرك بَيِّن السحابي مؤقتاً. تأكد من اتصالك بالإنترنت وحاول مرة أخرى.";
    inlineError.hidden = false;
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.innerHTML = orig;
  }
}

document.querySelectorAll(".preset-chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    const p = PRESETS[btn.dataset.preset];
    if (!p) return;
    smsInput.value = p.body;
    senderInput.value = p.sender;
    runAnalysis();
  });
});

analyzeBtn.addEventListener("click", runAnalysis);

pasteBtn.addEventListener("click", async () => {
  try {
    const text = await navigator.clipboard.readText();
    if (text) smsInput.value = text;
  } catch (_) {
    smsInput.focus();
  }
});

$("#hero-demo-btn")?.addEventListener("click", () => {
  smsInput.value = PRESETS.bank.body;
  senderInput.value = PRESETS.bank.sender;
  $("#analyzer").scrollIntoView({ behavior: "smooth" });
  setTimeout(runAnalysis, 450);
});

document.querySelectorAll(".fb-btn").forEach((btn) => {
  btn.addEventListener("click", async () => {
    if (!lastResult) return;
    try {
      await fetch(`${API_BASE}/api/v1/feedback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          body: lastResult.body,
          predicted: lastResult.status,
          user_vote: btn.dataset.vote,
        }),
      });
    } catch (_) {}
    $("#fb-thanks").hidden = false;
  });
});

loadIconSprite();
checkEdgeHealth();
