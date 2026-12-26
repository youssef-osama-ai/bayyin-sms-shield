/**
 * ============================================================================
 * BAYYIN (بَيِّن) — 4-LAB ARABIC SMS FRAUD NLP EDGE API (CLOUDFLARE WORKERS)
 * ============================================================================
 * Runs the EXACT trained weights from our 83,158-SMS Arabic+Egyptian AIE241
 * 4-Lab Pipeline at the global Cloudflare Edge (<15ms latency, 100% HTTPS):
 *   - Lab 1: Text Inspector, Tokenizer & Arabic ORG Impersonation NER
 *   - Lab 2: Arabic Normalizer, Regex Shield, Danger Span Highlighter & OTP
 *   - Lab 3: Trained Dual Word (1,2) + Char (3,5) TF-IDF Logistic Regression
 *   - Lab 4: Trained Pure-NumPy Word2Vec SGNS 64-dim Embeddings + 5-Class Matcher
 * ============================================================================
 */

import MODEL from "./model_data.json";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

const ARABIC_INDIC = {
  "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
  "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
};

const TRUSTED_DOMAINS = [
  "google.com", "colab.research.google.com", "gu.edu.eg", "nbe.com.eg",
  "cibeg.com", "banquemisr.com", "instapay.eg", "vodafone.com.eg",
  "orange.eg", "te.eg", "egyptpost.org", "youtube.com", "youtu.be", "github.com",
];

const URL_RE = /(?:https?:\/\/\S+|(?:bit\.ly|tinyurl\.com|cutt\.ly|shorturl\.at|rb\.gy)\/\S+|\b[a-zA-Z0-9-]+\.(?:xyz|top|site|club|online|info|click)\/\S*)/gi;
const EG_PHONE_RE = /(?<!\d)(?:\+?20)?0?1[0125]\d{8}(?!\d)/g;
const MONEY_RE = /(?:\b\d[\d,\.]*\s*(?:جنيه|جنية|جنييه|الف|ألف|مليون|دولار|ريال|EGP|USD|\$)|\b(?:ربع|نص|نصف)\s+مليون\s+جنيه)/gi;
const OTP_CUE_RE = /(?:رمز\s*(?:التحقق|الامان|الأمان)|كود\s*(?:التفعيل|التحقق|التأكيد)|verification\s*code|one[-\s]*time|\bOTP\b)/i;
const OTP_WARN_RE = /(?:لا\s*تشارك|عدم\s*مشارك|never\s*share|do\s*not\s*share)/i;
const OTP_CODE_RE = /(?<!\d)\d{4,8}(?!\d)/;
const WORD_RE = /[\u0600-\u06FFa-zA-Z0-9_]{2,}/g;

const SCAM_RULES = [
  [
    "fake_prize_trigger",
    "ادعاء بالفوز بجائزة أو مسابقة مالية",
    0.38,
    /(?:مبرو+[كق]\s*(?:كسبت?|فزت|ربحت?)|تهانينا.{0,20}(?:كسبت?|فزت|فاز|ربحت?)|تم\s*اختيار\s*رقمك|مسابق[ةه]\s*الحلم|(?:كسبت?|ربحت?)\s*(?:جائز[ةه]|جايز[ةه]|مكاف[اأ]ة|هدي[ةه]|ايفون|آيفون|\d+)|50\s*جيجا.{0,15}مجان)/gi,
  ],
  [
    "sensitive_data_request",
    "طلب بيانات بنكية أو شخصية حساسة (رقم الكارت / CVV / OTP / رقم قومي)",
    0.48,
    /(?:رقم\s*(?:الكارت|البطاق[ةه]|الحساب)|بيانات\s*(?:الكارت|البطاق[ةه])|cvv|pin\s*المحفظ[ةه]|الرقم\s*السري|الرقم\s*القومي|صور[ةه]\s*البطاق[ةه]|الـ?\s*16\s*رقم|تاريخ\s*الانتهاء|(?:ابعت|ارسل|شارك|قولنا)\s*(?:كود|رمز)|كود\s*واتساب\s*6)/gi,
  ],
  [
    "urgency_threat",
    "أسلوب ضغط واستعجال أو تهديد بإيقاف الحساب/البطاقة",
    0.34,
    /(?:تم\s*(?:ايقاف|إيقاف|تعليق|تجميد)\s*(?:بطاقتك|حسابك|محفظتك)|سيتم\s*(?:تجميد|ايقاف|إيقاف|اغلاق|إغلاق|فصل|تعطيل)|معرض\s*لل[اإ]غلاق|خلال\s*(?:ساعتين|24\s*ساع[ةه]|12\s*ساع[ةه]|ساعات)|قبل\s*(?:ال[اإ]يقاف|انتهاء\s*المهل[ةه])|تحديث\s*البيانات|حدث\s*بياناتك)/gi,
  ],
  [
    "wallet_mistake_scam",
    "حيلة التحويل بالخطأ على المحفظة الإلكترونية وطلب الإرجاع",
    0.45,
    /(?:حولت(?:لك|هم).{0,25}بالغلط|تحويل.{0,25}بالغلط|رجعهم\s*عل[ىي]|ابعتهم(?:لي)?\s*تاني|حولهم(?:لي)?\s*(?:سريع|تاني))/gi,
  ],
  [
    "upfront_fee_scam",
    "طلب دفع رسوم أو عربون أو تحويل رصيد لاستلام جائزة أو قرض أو شحنة",
    0.36,
    /(?:رسوم\s*(?:اداري[ةه]|إداري[ةه]|تخليص|جمارك|تسجيل|فتح\s*الملف)|عربون\s*شحن|ابعت\s*رصيد|حول\s*رسوم|ادفع\s*(?:\d+|فورا|فوراً))/gi,
  ],
  [
    "fake_job_easy_money",
    "وعد بربح سريع أو قرض/شغل من البيت بمقابل مبالغ فيه",
    0.35,
    /(?:دخل\s*يومي|ربح\s*(?:مضمون|فوري)|ضاعف\s*فلوسك|لايكات\s*عل[ىي]\s*(?:تيك\s*توك|يوتيوب)|ارباح\s*يومي[ةه]|قرض\s*فوري.{0,25}بدون\s*ضامن|منح[ةه]\s*العمال[ةه])/gi,
  ],
];

const OFFICIAL_ORGS = [
  { name: "البنك الأهلي المصري", type: "BANK", aliases: ["البنك الاهلي", "الاهلي المصري", "nbe"], senders: new Set(["nbe", "alahly", "nbe-eg"]) },
  { name: "بنك مصر", type: "BANK", aliases: ["بنك مصر", "banquemisr"], senders: new Set(["banquemisr", "bm", "bankmisr"]) },
  { name: "البنك التجاري الدولي (CIB)", type: "BANK", aliases: ["بنك cib", "التجاري الدولي", "cib"], senders: new Set(["cib", "cib-eg", "cibegypt"]) },
  { name: "بنك القاهرة", type: "BANK", aliases: ["بنك القاهره"], senders: new Set(["bdc", "banqueducaire"]) },
  { name: "بنك QNB", type: "BANK", aliases: ["بنك qnb", "qnb"], senders: new Set(["qnb", "qnbalahli"]) },
  { name: "فودافون كاش", type: "WALLET", aliases: ["فودافون كاش", "فودفون كاش", "vodafone cash", "فودافون"], senders: new Set(["vodafone", "vfcash", "vf-cash"]) },
  { name: "أورانج كاش", type: "WALLET", aliases: ["اورانج كاش", "orange cash"], senders: new Set(["orange", "orangecash"]) },
  { name: "اتصالات كاش", type: "WALLET", aliases: ["اتصالات كاش", "etisalat cash"], senders: new Set(["etisalat", "e&", "etisalatcash"]) },
  { name: "إنستاباي (InstaPay)", type: "WALLET", aliases: ["انستاباي", "انستا باي", "instapay"], senders: new Set(["instapay"]) },
  { name: "البريد المصري", type: "GOV_DELIVERY", aliases: ["البريد المصري", "هيئه البريد", "egypt post"], senders: new Set(["egyptpost", "egpost"]) },
  { name: "جهات حكومية / مرور / تموين", type: "GOV_DELIVERY", aliases: ["اداره المرور", "وزاره التضامن", "وزاره التموين", "شركه الكهرباء"], senders: new Set(["traffic", "eg-gov"]) },
];

const OFFICIAL_VOICE_RE = /(?:عميل|عزيزي|تنبيه|اشعار|تحذير|تم\s*(?:ايقاف|تعليق|تجميد|استلام|ايداع|خصم|رصد)|يرجي|خدمه\s*العملاء|شحنتك|طردك|محفظتك|بطاقتك|حسابك|مخالفه\s*مروريه)/i;

const CAT_AR = {
  fake_prize: "جوائز ومسابقات وهمية",
  bank_impersonation: "انتحال بنكي وتحديث بيانات",
  wallet_fraud: "احتيال محافظ إلكترونية (فودافون كاش / إنستاباي)",
  phishing_delivery: "روابط تصيد وشحن / خدمات وهمية",
  fake_job_investment: "وظائف واستثمار وهمي",
};

function sigmoid(x) {
  const c = Math.max(-20, Math.min(20, x));
  return 1 / (1 + Math.exp(-c));
}

function normalizeArabic(text) {
  if (!text) return "";
  let s = text.replace(/[٠-٩]/g, (d) => ARABIC_INDIC[d] || d);
  s = s.replace(/[\u0617-\u061A\u064B-\u0652\u0670\u0640]+/g, "");
  s = s.replace(/[أإآٱ]/g, "ا").replace(/ة/g, "ه").replace(/ى/g, "ي").replace(/ؤ/g, "و").replace(/ئ/g, "ي").replace(/ڤ/g, "ف");
  s = s.replace(/([^\d])\1{2,}/g, "$1");
  s = s.replace(URL_RE, " __URL__ ").replace(EG_PHONE_RE, " __PHONE__ ");
  return s.replace(/\s+/g, " ").trim();
}

function isSuspiciousUrl(url) {
  const low = url.toLowerCase();
  return !TRUSTED_DOMAINS.some((d) => low.includes(d));
}

// ============================================================================
// LAB 2: REGEX SHIELD & INFORMATION EXTRACTOR
// ============================================================================
function runLab2(body) {
  const raw = body || "";
  const norm = normalizeArabic(raw);
  const urls = [];
  const suspiciousUrls = [];
  const phones = [];
  const amounts = [];
  const spans = [];
  const matchedRules = [];
  const reasons = [];
  let risk = 0;

  for (const m of raw.matchAll(URL_RE)) {
    const u = m[0].replace(/[.,!?)]+$/, "");
    urls.push(u);
    if (isSuspiciousUrl(u)) {
      suspiciousUrls.push(u);
      spans.push({ text: u, start: m.index, end: m.index + u.length, type: "suspicious_url", severity: "high" });
    }
  }
  for (const m of raw.matchAll(EG_PHONE_RE)) {
    phones.push(m[0]);
    spans.push({ text: m[0], start: m.index, end: m.index + m[0].length, type: "egyptian_phone", severity: "medium" });
  }
  for (const m of raw.matchAll(MONEY_RE)) {
    amounts.push(m[0]);
  }
  for (const [id, reason, weight, re] of SCAM_RULES) {
    const matches = [...raw.matchAll(re)];
    if (matches.length > 0) {
      matchedRules.push(id);
      reasons.push(reason);
      risk += weight;
      for (const m of matches) {
        spans.push({ text: m[0], start: m.index, end: m.index + m[0].length, type: id, severity: "high" });
      }
    }
  }
  if (suspiciousUrls.length > 0) {
    risk += 0.32;
    reasons.push(`يحتوي على رابط مشبوه أو مختصر (${suspiciousUrls[0]})`);
  }
  if (phones.length > 0 && (matchedRules.length > 0 || amounts.length > 0)) {
    risk += 0.16;
    reasons.push(`يطلب التواصل أو التحويل عبر رقم موبايل شخصي (${phones[0]})`);
  }
  if (amounts.length > 0 && (suspiciousUrls.length > 0 || matchedRules.includes("fake_prize_trigger") || matchedRules.includes("fake_job_easy_money"))) {
    risk += 0.15;
  }

  let otpCode = null;
  let isLegitOtp = false;
  if (OTP_CUE_RE.test(raw) && suspiciousUrls.length === 0 && !matchedRules.includes("sensitive_data_request")) {
    const noPhones = raw.replace(EG_PHONE_RE, "");
    const om = noPhones.match(OTP_CODE_RE);
    if (om) {
      otpCode = om[0];
      isLegitOtp = true;
      if (OTP_WARN_RE.test(raw)) risk = Math.max(0, risk - 0.35);
    }
  }

  risk = Math.min(1, Math.max(0, risk));
  spans.sort((a, b) => a.start - b.start);

  const numericFeatures = {
    has_url: urls.length > 0 ? 1 : 0,
    has_suspicious_url: suspiciousUrls.length > 0 ? 1 : 0,
    has_phone_in_body: phones.length > 0 ? 1 : 0,
    has_money_amount: amounts.length > 0 ? 1 : 0,
    scam_rule_count: matchedRules.length,
    has_sensitive_req: matchedRules.includes("sensitive_data_request") ? 1 : 0,
    has_prize_trigger: matchedRules.includes("fake_prize_trigger") ? 1 : 0,
    has_urgency_threat: matchedRules.includes("urgency_threat") ? 1 : 0,
    has_wallet_mistake: matchedRules.includes("wallet_mistake_scam") ? 1 : 0,
    is_legit_otp_pattern: isLegitOtp ? 1 : 0,
    regex_risk_score: risk,
  };

  return { norm, urls, suspiciousUrls, phones, amounts, otpCode, isLegitOtp, matchedRules, reasons, spans, risk, numericFeatures };
}

// ============================================================================
// LAB 1: TEXT INSPECTOR & NER IMPERSONATION CHECKER
// ============================================================================
function runLab1(body, sender, normText) {
  const raw = (body || "").trim();
  const lowNorm = normText.toLowerCase();
  const words = lowNorm.match(WORD_RE) || [];
  const exclamations = (raw.match(/!/g) || []).length;
  const digits = (raw.match(/\d/g) || []).length;
  const digitRatio = digits / Math.max(1, raw.length);

  const sClean = (sender || "").trim();
  const digitsOnly = sClean.replace(/[\s\-()+]/g, "");
  let senderType = "UNKNOWN";
  if (/^(?:\+?20)?0?1[0125]\d{8}$/.test(sClean) || (/^\d+$/.test(digitsOnly) && digitsOnly.length >= 10)) {
    senderType = "PERSONAL_MOBILE";
  } else if (/[a-zA-Z]/.test(sClean)) {
    senderType = "OFFICIAL_ALPHANUMERIC";
  }

  const entities = [];
  const matchedOrgs = [];
  for (const org of OFFICIAL_ORGS) {
    if (org.aliases.some((a) => lowNorm.includes(a))) {
      matchedOrgs.push(org);
      entities.push({ text: org.name, label: "ORG", subtype: org.type });
    }
  }

  let impersonation = false;
  let impersonatedEntity = null;
  let risk = 0;
  const reasons = [];
  const officialVoice = OFFICIAL_VOICE_RE.test(lowNorm);

  if (matchedOrgs.length > 0 && senderType === "PERSONAL_MOBILE" && officialVoice) {
    impersonation = true;
    impersonatedEntity = matchedOrgs[0].name;
    risk += 0.65;
    reasons.push(`انتحال شخصية: المُرسِل رقم موبايل شخصي (${sender}) لكنه يتحدث بصفة جهة رسمية (${impersonatedEntity})`);
  } else if (matchedOrgs.length > 0 && senderType === "OFFICIAL_ALPHANUMERIC" && officialVoice) {
    if (!matchedOrgs[0].senders.has(sClean.toLowerCase())) {
      impersonation = true;
      impersonatedEntity = matchedOrgs[0].name;
      risk += 0.45;
      reasons.push(`اسم المُرسِل (${sender}) لا يطابق الاسم الرسمي للجهة المذكورة (${impersonatedEntity})`);
    }
  }
  if (exclamations >= 2) risk += 0.12;
  risk = Math.min(1, Math.max(0, risk));

  const numericFeatures = {
    char_count: raw.length,
    word_count: words.length,
    exclamation_count: exclamations,
    digit_ratio: digitRatio,
    sender_is_personal: senderType === "PERSONAL_MOBILE" ? 1 : 0,
    sender_is_official: senderType === "OFFICIAL_ALPHANUMERIC" ? 1 : 0,
    mentioned_official_org: matchedOrgs.length > 0 ? 1 : 0,
    impersonation_detected: impersonation ? 1 : 0,
    inspector_risk_score: risk,
  };

  return { wordCount: words.length, entities, senderType, impersonation, impersonatedEntity, risk, reasons, numericFeatures };
}

// ============================================================================
// LAB 3: TRAINED DUAL WORD (1,2) + CHAR (3,5) TF-IDF CLASSIFIER
// ============================================================================
function runLab3(normText, combinedNum) {
  const l3 = MODEL.lab3;
  const low = normText.toLowerCase();
  const tokens = low.match(WORD_RE) || [];

  // Word unigrams + bigrams counts
  const wCounts = new Map();
  for (let i = 0; i < tokens.length; i++) {
    const u = tokens[i];
    if (l3.words[u]) wCounts.set(u, (wCounts.get(u) || 0) + 1);
    if (i + 1 < tokens.length) {
      const bi = `${u} ${tokens[i + 1]}`;
      if (l3.words[bi]) wCounts.set(bi, (wCounts.get(bi) || 0) + 1);
    }
  }

  // Char_wb 3..5 n-grams counts
  const cCounts = new Map();
  for (const tok of tokens) {
    const pad = ` ${tok} `;
    for (let n = 3; n <= 5; n++) {
      for (let i = 0; i <= pad.length - n; i++) {
        const g = pad.slice(i, i + n);
        if (l3.chars[g]) cCounts.set(g, (cCounts.get(g) || 0) + 1);
      }
    }
  }

  // Sublinear TF-IDF + L2 normalize per block (exact sklearn TfidfVectorizer math)
  let wNormSq = 0;
  const wTfidf = [];
  for (const [term, cnt] of wCounts.entries()) {
    const entry = l3.words[term];
    const val = (1 + Math.log(cnt)) * entry[0];
    wNormSq += val * val;
    wTfidf.push([term, val, entry[1], entry[2]]);
  }
  const wNorm = Math.sqrt(wNormSq) || 1;

  let cNormSq = 0;
  const cTfidf = [];
  for (const [gram, cnt] of cCounts.entries()) {
    const entry = l3.chars[gram];
    const val = (1 + Math.log(cnt)) * entry[0];
    cNormSq += val * val;
    cTfidf.push([val, entry[1], entry[2]]);
  }
  const cNorm = Math.sqrt(cNormSq) || 1;

  let zFused = l3.intercept_fused;
  let zText = l3.intercept_text;
  const topContribs = [];

  for (const [term, val, cf, ct] of wTfidf) {
    const x = val / wNorm;
    zFused += x * cf;
    zText += x * ct;
    if (x * ct > 0.05) topContribs.push([term, x * ct]);
  }
  for (const [val, cf, ct] of cTfidf) {
    const x = val / cNorm;
    zFused += x * cf;
    zText += x * ct;
  }

  // Numeric features block (scaled * 0.45 matching Lab 3 Python!)
  for (let i = 0; i < l3.num_features.length; i++) {
    const k = l3.num_features[i];
    const v = combinedNum[k] || 0;
    const scaled = ((v - l3.scaler_mean[i]) / (l3.scaler_scale[i] || 1)) * 0.45;
    zFused += scaled * l3.num_coefs[i];
  }

  topContribs.sort((a, b) => b[1] - a[1]);

  return {
    probFused: sigmoid(zFused),
    probText: sigmoid(zText),
    topNgrams: topContribs.slice(0, 5).map((x) => x[0]),
  };
}

// ============================================================================
// LAB 4: TRAINED WORD2VEC SGNS 64-DIM EMBEDDINGS + 5-CLASS CATEGORY MATCHER
// ============================================================================
function runLab4(normText) {
  const l4 = MODEL.lab4;
  const dim = l4.dim;
  const tokens = normText.toLowerCase().match(WORD_RE) || [];
  const vec = new Float64Array(dim);
  let totalW = 0;

  for (const tok of tokens) {
    const entry = l4.vocab[tok];
    if (entry) {
      const idf = entry[0];
      const qv = entry[1];
      for (let d = 0; d < dim; d++) vec[d] += idf * (qv[d] / 100.0);
      totalW += idf;
    }
  }
  if (totalW > 0) {
    for (let d = 0; d < dim; d++) vec[d] /= totalW;
  }
  let normSq = 0;
  for (let d = 0; d < dim; d++) normSq += vec[d] * vec[d];
  const norm = Math.sqrt(normSq);
  if (norm > 1e-8) {
    for (let d = 0; d < dim; d++) vec[d] /= norm;
  }

  // Binary semantic scam probability
  let zBin = l4.bin_intercept;
  for (let d = 0; d < dim; d++) zBin += vec[d] * l4.bin_coef[d];
  const scamProb = sigmoid(zBin);

  // 5-Class Scam Category prediction
  let bestIdx = 0;
  let bestScore = -1e9;
  for (let c = 0; c < l4.cat_classes.length; c++) {
    let sc = l4.cat_intercept[c];
    const row = l4.cat_coef[c];
    for (let d = 0; d < dim; d++) sc += vec[d] * row[d];
    if (sc > bestScore) {
      bestScore = sc;
      bestIdx = c;
    }
  }
  const catKey = l4.cat_classes[bestIdx] || "fake_prize";
  const centroid = l4.centroids[catKey];
  let cosSim = 0;
  if (centroid) {
    for (let d = 0; d < dim; d++) cosSim += vec[d] * centroid[d];
  }

  return {
    scamProb,
    catKey,
    catAr: CAT_AR[catKey] || "احتيال ونصب عام",
    cosSim: Math.round(cosSim * 10000) / 10000,
  };
}

// ============================================================================
// MASTER 4-LAB FUSION ENGINE
// ============================================================================
function analyzeMessage(body, sender = "") {
  const t0 = performance.now();
  const l2 = runLab2(body);
  const l1 = runLab1(body, sender, l2.norm);
  const combinedNum = { ...l2.numericFeatures, ...l1.numericFeatures };
  const l3 = runLab3(l2.norm, combinedNum);
  const l4 = runLab4(l2.norm);

  let fused = 0.48 * l3.probFused + 0.30 * l4.scamProb + 0.22 * l2.risk + 0.20 * l1.risk;

  if (l1.impersonation && (l2.suspiciousUrls.length > 0 || l2.matchedRules.includes("sensitive_data_request"))) {
    fused = Math.max(fused, 0.92);
  }
  if (l2.matchedRules.length >= 2) fused = Math.max(fused, 0.86);
  if (l4.scamProb >= 0.95 && l3.probFused >= 0.50 && (l2.suspiciousUrls.length > 0 || l2.phones.length > 0 || l2.amounts.length > 0)) {
    fused = Math.max(fused, 0.80);
  }
  if (l2.isLegitOtp && l1.senderType === "OFFICIAL_ALPHANUMERIC" && !l1.impersonation && l2.suspiciousUrls.length === 0 && l2.matchedRules.length === 0) {
    fused = Math.min(fused, 0.10);
  }

  const riskScore = Math.round(Math.min(1, Math.max(0, fused)) * 100);

  let status, uiColor, recommendation, disableLinks;
  if (riskScore >= 75) {
    status = "SCAM";
    uiColor = "RED";
    recommendation = "احذر! لا تضغط على أي رابط ولا تشارك أي بيانات. يُنصح بحظر المُرسِل فوراً.";
    disableLinks = true;
  } else if (riskScore >= 40) {
    status = "SUSPICIOUS";
    uiColor = "AMBER";
    recommendation = "انتبه: الرسالة تحتوي على مؤشرات مشبوهة. تأكد من هوية المُرسِل قبل التفاعل.";
    disableLinks = true;
  } else if (l2.isLegitOtp && l2.otpCode) {
    status = "OTP";
    uiColor = "BLUE";
    recommendation = `كود تفعيل آمن (${l2.otpCode}) — لا تشاركه مع أي شخص.`;
    disableLinks = false;
  } else {
    status = "SAFE";
    uiColor = "GREEN";
    recommendation = "رسالة آمنة لا تحتوي على مؤشرات نصب.";
    disableLinks = false;
  }

  const reasons = [...l1.reasons, ...l2.reasons];
  if (status === "SCAM" || status === "SUSPICIOUS") {
    if (l3.probFused >= 0.70 && l3.topNgrams.length > 0) {
      reasons.push(`تحليل العبارات (TF-IDF N-Grams) رصد أنماط احتيال قوية مثل: (${l3.topNgrams.slice(0, 3).join("، ")})`);
    }
    if (l4.scamProb >= 0.70) {
      reasons.push("التحليل الدلالي (Word2Vec Embeddings) يطابق أسلوب ومعاني رسائل النصب العربية والمصرية");
    }
  }
  const uniqueReasons = [...new Set(reasons)];

  let catKey = l4.catKey;
  let catAr = l4.catAr;
  if (status === "SCAM" || status === "SUSPICIOUS") {
    const eTypes = new Set(l1.entities.map((e) => e.subtype));
    if (l2.matchedRules.includes("wallet_mistake_scam")) catKey = "wallet_fraud";
    else if (l2.matchedRules.includes("fake_prize_trigger")) catKey = "fake_prize";
    else if (l2.matchedRules.includes("fake_job_easy_money")) catKey = "fake_job_investment";
    else if (eTypes.has("BANK") && (l2.matchedRules.includes("urgency_threat") || l2.matchedRules.includes("sensitive_data_request"))) catKey = "bank_impersonation";
    else if (eTypes.has("GOV_DELIVERY") && l2.suspiciousUrls.length > 0) catKey = "phishing_delivery";
    catAr = CAT_AR[catKey] || "احتيال ونصب عام";
  } else if (status === "OTP") {
    catKey = "safe_otp";
    catAr = "كود تفعيل / رمز تحقق (OTP)";
  } else {
    catKey = "safe_message";
    catAr = "رسالة آمنة";
  }

  return {
    sender,
    body,
    latency_ms: Math.round((performance.now() - t0) * 100) / 100,
    status,
    ui_badge_color: uiColor,
    risk_score: riskScore,
    is_scam: status === "SCAM",
    disable_links: disableLinks,
    category_key: catKey,
    category_ar: catAr,
    recommendation_ar: recommendation,
    reasons_ar: uniqueReasons,
    highlighted_spans: (status === "SCAM" || status === "SUSPICIOUS") ? l2.spans : [],
    extracted: {
      urls: l2.urls,
      suspicious_urls: l2.suspiciousUrls,
      phones: l2.phones,
      amounts: l2.amounts,
      otp_code: status === "OTP" ? l2.otpCode : null,
      entities: l1.entities,
      sender_type: l1.senderType,
    },
    labs_breakdown: {
      lab_1_inspector_ner: {
        source: "Lab 1 — Tokenization, Text Stats & NER",
        risk_score: Math.round(l1.risk * 1000) / 10,
        word_count: l1.wordCount,
        impersonation_detected: l1.impersonation,
        impersonated_entity: l1.impersonatedEntity,
        entities: l1.entities,
      },
      lab_2_regex_shield: {
        source: "Lab 2 — Regular Expressions",
        risk_score: Math.round(l2.risk * 1000) / 10,
        matched_rules: l2.matchedRules,
        normalized_text: l2.norm,
      },
      lab_3_tfidf_ngrams: {
        source: "Lab 3 — TF-IDF & N-Grams (Word + Char)",
        scam_probability: Math.round(l3.probFused * 1000) / 10,
        text_only_probability: Math.round(l3.probText * 1000) / 10,
        top_suspicious_ngrams: l3.topNgrams,
      },
      lab_4_word2vec_sgns: {
        source: "Lab 4 — Static Word Embeddings (Word2Vec SGNS)",
        scam_probability: Math.round(l4.scamProb * 1000) / 10,
        semantic_category_ar: l4.catAr,
        cosine_similarity: l4.cosSim,
      },
    },
  };
}

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...CORS_HEADERS },
  });
}

export default {
  async fetch(request) {
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }
    const url = new URL(request.url);
    const path = url.pathname;

    if (path === "/" || path === "/health") {
      return jsonResponse({
        status: "ok",
        models_ready: true,
        engine: "Bayyin 4-Lab Arabic NLP Edge Engine (Cloudflare Workers)",
        model_meta: MODEL.meta,
      });
    }

    if (path === "/api/v1/analyze" && request.method === "POST") {
      try {
        const body = await request.json();
        if (!body?.body || typeof body.body !== "string") {
          return jsonResponse({ error: "Field `body` is required" }, 400);
        }
        return jsonResponse(analyzeMessage(body.body, body.sender || ""));
      } catch (e) {
        return jsonResponse({ error: "Invalid JSON payload" }, 400);
      }
    }

    if (path === "/api/v1/analyze/batch" && request.method === "POST") {
      try {
        const t0 = performance.now();
        const body = await request.json();
        const list = Array.isArray(body?.messages) ? body.messages.slice(0, 200) : [];
        const results = list.map((m) => analyzeMessage(String(m?.body || ""), String(m?.sender || "")));
        return jsonResponse({
          count: results.length,
          total_latency_ms: Math.round((performance.now() - t0) * 100) / 100,
          results,
        });
      } catch (e) {
        return jsonResponse({ error: "Invalid batch JSON payload" }, 400);
      }
    }

    if (path === "/api/v1/feedback" && request.method === "POST") {
      try {
        const body = await request.json();
        console.log(JSON.stringify({ event: "user_feedback", ...body }));
        return jsonResponse({
          saved: true,
          message_ar: "شكراً لك! تم تسجيل بلاغك على سيرفر بَيِّن لتحسين دقة الحماية.",
        });
      } catch (e) {
        return jsonResponse({ error: "Invalid feedback payload" }, 400);
      }
    }

    if (path === "/api/v1/stats" && request.method === "GET") {
      return jsonResponse({
        engine: "Bayyin 4-Lab Edge API",
        model_evaluation: MODEL.meta,
      });
    }

    return jsonResponse({ error: "Not found" }, 404);
  },
};
