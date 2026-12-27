/**
 * ============================================================================
 * BAYYIN (بَيِّن) — 4-LAB ARABIC SMS FRAUD NLP EDGE API (CLOUDFLARE WORKERS)
 * ============================================================================
 * Runs the EXACT trained weights from our 88,000+ SMS Arabic+Egyptian AIE241
 * 4-Lab Pipeline at the global Cloudflare Edge (<15ms latency, 100% HTTPS):
 *   - Lab 1: Text Inspector, Tokenizer, Separated Telecom/Wallet/Bank NER &
 *            Sender + Domain-vs-Brand Impersonation Verification
 *   - Lab 2: Arabic Normalizer, Regex Shield, Independent URL Domain Forensics,
 *            Danger Span Highlighter & OTP Extractor
 *   - Lab 3: Trained Dual Word (1,2) + Char (3,5) TF-IDF Logistic Regression
 *            with Stopword-Filtered Bigram Explanations & Calibration
 *   - Lab 4: Trained Pure-NumPy Word2Vec SGNS 64-dim Embeddings + 5-Class Matcher
 *   - Fusion: Calibrated Weighted Ensemble + Anti-Single-Lab FP Guard +
 *            Confidence Score + Layer Contributions + Disagreement Transparency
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
  "orange.eg", "etisalat.eg", "eand.com.eg", "te.eg", "egyptpost.org",
  "youtube.com", "youtu.be", "github.com",
];

const SHORTENER_HOSTS = ["bit.ly", "tinyurl.com", "cutt.ly", "shorturl.at", "t.co", "rb.gy", "is.gd"];
const HIGH_RISK_TLDS = [".xyz", ".top", ".site", ".club", ".online", ".info", ".click", ".vip"];

const URL_RE = /(?:https?:\/\/\S+|(?:bit\.ly|tinyurl\.com|cutt\.ly|shorturl\.at|rb\.gy)\/\S+|\b[a-zA-Z0-9-]+\.(?:xyz|top|site|club|online|info|click)\/\S*)/gi;
const EG_PHONE_RE = /(?<!\d)(?:\+?20)?0?1[0125]\d{8}(?!\d)/g;
const MONEY_RE = /(?:\b\d[\d,\.]*\s*(?:جنيه|جنية|جنييه|الف|ألف|مليون|دولار|ريال|EGP|USD|\$)|\b(?:ربع|نص|نصف)\s+مليون\s+جنيه)/gi;
const OTP_CUE_RE = /(?:رمز\s*(?:التحقق|الامان|الأمان)|كود\s*(?:التفعيل|التحقق|التأكيد)|verification\s*code|one[-\s]*time|\bOTP\b)/i;
const OTP_WARN_RE = /(?:لا\s*تشارك|عدم\s*مشارك|never\s*share|do\s*not\s*share)/i;
const OTP_CODE_RE = /(?<!\d)\d{4,8}(?!\d)/;
const WORD_RE = /[\u0600-\u06FFa-zA-Z0-9_]{2,}/g;

const NEGATION_SCOPE_RE = /(?:لا\s*(?:تشارك\S*|ترسل\S*|تبعت\S*|تعط\S*|تقد[مّ]\S*|تضغط\S*|تستجيب\S*|تفصح\S*|تقول\S*|تقم\s*ب(?:مشارك\S*|إرسال|ارسال)|تقوم\s*ب(?:إرسال|ارسال|مشارك\S*))|حافظ\s*عل[ىي]\s*سري[ةه]|(?:عدم|تجن[بّ]|ممنوع|احذر\s*(?:من)?|إياك|اياك|اوع[ىي]|أوع[ىي])\s*(?:مشارك[ةه]|إرسال|ارسال|إعطاء|اعطاء|الضغط|تقديم|إدخال|ادخال)|(?:لن|لا)\s*(?:يطلب\S*|نطلب\S*|تطلب\S*|يس[اأ]ل\S*|نس[اأ]ل\S*)|(?:متبعتش|مترسلش|متشاركش|متديش|ما\s*تشاركش|ما\s*تبعتش|مش\s*بيطلب)|(?:(?<![\u0600-\u06FF])(?:اوع[ىي]|أوع[ىي]|بلاش)\s*(?:ت[دض]ي|تبعت|ترسل|تقول|تشارك)[\u0600-\u06FF]*|(?<![\u0600-\u06FF])ما?\s*(?:تدي|تضغط|تفتح|تدخل|تبعت|تقول)[\u0600-\u06FF]*|عمره[اا]?\s*ما\s*(?:هيطلب|هتطلب|يطلب|بيطلب)|امسح[\u0600-\u06FF]*|مت(?:فتح|دخل|ضغط)[\u0600-\u06FF]*|ماتضغطش|متفتحش)|(?:never\s*share|do\s*not\s*share|don't\s*share|will\s*never\s*ask|never\s*send))/i;

const SECURITY_ADVISORY_RE = /(?:تنبيه\s*[اأ]مني|تحذير\s*[اأ]مني|[إا]شعار\s*[اأ]مني|توعي[ةه]\s*[اأ]مني[ةه]|نصيح[ةه]\s*[اأ]مني[ةه]|[إا]رشاد\s*[اأ]مني|حفاظ[اًًا]*\s*عل[ىي]\s*[اأ]مان|للحفاظ\s*عل[ىي]\s*(?:سري[ةه]|[اأ]مان)|هذه\s*الرسائل\s*مزيف|لا\s*ينبغي\s*اتباع\s*التعليمات|يرج[ىي]\s*تجاهل\s*هذه\s*الرسائل|انتشرت\s*(?:مؤخر[اًًا]*\s*)?رسائل\s*(?:نصي[ةه]|احتيالي[ةه])|يحذر\s*(?:البنك|الشرك[ةه]|فودافون|الجهاز).{0,55}رسائل|في\s*رسايل\s*نصب\s*منتشر[ةه]|حافظ\s*عل[ىي]\s*سري[ةه]|تنبيهكم\s*[إا]ل[ىي]\s*انتشار\s*رسائل|(?:البنك|الشرك[ةه]|فودافون|إنستاباي|انستاباي|الهيئ[ةه]|موظفو\s*البنك)\s*(?:لن|لا)\s*(?:يطلب\S*|تطلب\S*)|لا\s*تشارك\S*.{0,50}(?:رقم\s*البطاق|الرقم\s*السري|كود|رمز|OTP|بيانات)|عدم\s*مشارك[ةه].{0,50}(?:رقم\s*البطاق|الرقم\s*السري|كود|رمز|OTP|بيانات))/i;

const QUOTED_SPAN_RE = /(?:["“«][^"”»]{5,260}["”»]|'[^']{8,260}'|(?<=نصها\s)\([^)]{5,260}\))/g;
const REPORTED_SCAM_INTRO_RE = /(?:تحمل\s*عبارات\s*مثل|عبارات\s*مثل|تقول\s*الرسال[ةه]|نصها\s*:|بتقول\s*:?|رسائل\s*(?:نصي[ةه]\s*)?(?:احتيالي[ةه]|نصب|مزيف[ةه])\s*(?:تطلب|تحمل|تقول|تدّ?عي))/i;
const SOFT_CONSEQUENCE_RE = /(?:قد\s*يتطلب\s*ال[أا]مر\s*[إا]عاد[ةه]\s*تفعيل(?:\s*بعض\s*الخدمات(?:\s*المصرفي[ةه])?)?|لضمان\s*عدم\s*ت[أا]ثر\s*حسابك\S*(?:\s*ب[إا]جراءات\s*الحماي[ةه](?:\s*الجديد[ةه])?)?|تجنب[اًًا]*\s*لت[أا]ثر\s*الخدمات)/gi;

function isInQuotedWarning(text, matchStart, matchEnd, quotedRanges, hasWarningCtx) {
  if (!hasWarningCtx) return false;
  for (const [qs, qe] of quotedRanges) {
    if (qs <= matchStart && matchEnd <= qe) return true;
  }
  const prefix = text.slice(0, matchStart);
  let sentStart = 0;
  for (const m of prefix.matchAll(/[.!؟?\n]/g)) sentStart = m.index + m[0].length;
  const localSent = afterLastPivot(prefix.slice(sentStart));
  return REPORTED_SCAM_INTRO_RE.test(localSent);
}

const CONTRAST_PIVOT_RE = /(?<![\u0600-\u06FFa-zA-Z])(?:لكن|ولكن|بس|إلا\s*أن|الا\s*ان|غير\s*أن|غير\s*ان|ومع\s*ذلك|رغم\s*ذلك|however|but)(?![\u0600-\u06FFa-zA-Z])/gi;
const META_WARNING_RE = /(?:(?:خلي\s*بالك|احذر|انتبه|حذار|تحذير|اوع[ىي]|يحذر\s*(?:البنك|الشرك[ةه]))[^.!؟\n]{0,70}(?:رسائل|رسايل|رسالة|نصب|احتيال|نصابين|مكالم\S*)|في\s*رسايل\s*نصب\s*منتشر[ةه]|(?:رسائل|رسايل|رسالة)\s*(?:نصب|احتيال)[^.!؟\n]{0,80}(?:امسح\S*|متفتح\S*|متدخل\S*|ماتضغط\S*|متضغط\S*|ماتفتح\S*|تجاهل\S*|تتعامل\S*))/i;

function afterLastPivot(segment) {
  let last = null;
  for (const m of segment.matchAll(CONTRAST_PIVOT_RE)) last = m;
  return last ? segment.slice(last.index + last[0].length) : segment;
}

function isNegatedInClause(text, matchStart) {
  const prefix = text.slice(0, matchStart);
  let sentStart = 0;
  for (const m of prefix.matchAll(/[.!؟?\n]/g)) sentStart = m.index + m[0].length;
  const localSent = afterLastPivot(prefix.slice(sentStart));
  if (NEGATION_SCOPE_RE.test(localSent)) return true;
  const trailing = text.slice(matchStart, Math.min(text.length, matchStart + 55));
  if (/(?:لا\s*تشارك|لا\s*تقم\s*بمشارك|عدم\s*مشارك|ممنوع\s*مشارك|لن\s*يطلب|لا\s*يطلب|never\s*share)/i.test(trailing)) return true;
  return false;
}

const SCAM_RULES = [
  [
    "otp_theft_request",
    "[المؤشر الأخطر] طلب مشاركة أو إرسال كود التحقق السري (OTP) — مؤشر احتيال شديد الخطورة",
    "طلب رمز تحقق سري (OTP) — المؤشر الأخطر",
    0.58,
    /(?:(?<![\u0600-\u06FFa-zA-Z])(?:إرسال|ارسال|ابعت|أرسل|ارسل|شارك|قولنا|قولي|املي|مليهولي|ابعتلي|ابعتلنا)(?![\u0600-\u06FFa-zA-Z]).{0,55}(?:كود|رمز|الرمز|الكود)\s*(?:OTP|التحقق|التفعيل|التأكيد|الامان|الأمان|واتساب)|(?:كود|رمز)\s*(?:OTP|التحقق|التفعيل)\s*(?:المرسل\s*(?:إليك|اليك|لك)|اللي\s*(?:وصلك|هتوصلك|هيجيلك|جالك))|(?:الارقام|الأرقام|الرمز|الكود)\s*اللي\s*(?:هتوصلك|وصلتك|وصلك|هيجيلك|جالك)|كود\s*واتساب\s*6|(?:[6٦]|ست)\s*[اأ]رقام.{0,55}(?:ابعت\S*|ارسل\S*|أرسل\S*|قول\S*|هات\S*|تمل\S*|مل[يى]\S*)|(?:ابعت\S*|ارسل\S*|أرسل\S*|قول\S*|هات\S*|تمل\S*|مل[يى]\S*).{0,55}(?:[6٦]|ست)\s*[اأ]رقام)/gi,
  ],
  [
    "fake_prize_trigger",
    "ادعاء بالفوز بجائزة أو مكافأة مالية غير متوقعة",
    "جائزة غير متوقعة",
    0.38,
    /(?:مبرو+[كق]\s*(?:كسبت?(?!\s*(?:المنح[ةه]|الماتش|المباراه|المباراة|القضي[ةه]|الدعوى|الجول))|فزت|ربحت?)|mabrook?\s*(?:kesebt|kasabt|fezt|rebe7t)|kasab(?:t)?\s*(?:gayza|gaiza|\d+)|تهانينا.{0,20}(?:كسبت?|فزت|فاز|ربحت?)|تم\s*اختيار(?:ك|رقمك)(?:\s*(?:للحصول\s*عل[ىي]|للفوز(?:\s*بـ?)?))?(?:\s*(?:مكاف[اأ][ةه]|جائز[ةه]|جايز[ةه]|هدي[ةه])(?:\s*\d[\d,\.]*\s*(?:جنيه|جنية|دولار|ريال)?)?)?|مسابق[ةه]\s*الحلم|(?:كسبت?|ربحت?)\s*(?:جائز[ةه]|جايز[ةه]|مكاف[اأ][ةه]|هدي[ةه]|ايفون|آيفون|\d+)|مكاف[اأ][ةه]\s*(?:مالي[ةه]\s*)?(?:فوري[ةه]\s*)?\d[\d,\.]*\s*(?:جنيه|جنية|دولار|ريال)?|استلام\s*(?:الجائز[ةه]|المكاف[اأ][ةه]|الهدي[ةه])|50\s*جيجا.{0,15}مجان)/gi,
  ],
  [
    "sensitive_data_request",
    "طلب بيانات بنكية أو شخصية حساسة (رقم البطاقة / الكارت / CVV / الرقم القومي)",
    "طلب بيانات حساسة",
    0.48,
    /(?:(?:raqam|rakam)\s*el\s*(?:kart|card|bitaqa|pin|serry)|dakhal\s*(?:raqam|rakam)|رقم\s*(?:الكارت|البطاق[ةه]|بطاقتك(?:\s*(?:الشخصي[ةه]|البنكي[ةه]))?|كارتك)|بيانات\s*(?:الكارت|البطاق[ةه]|بطاقتك)|cvv|pin\s*المحفظ[ةه]|الرقم\s*السري|الرقم\s*القومي|صور[ةه]\s*البطاق[ةه]|الـ?\s*16\s*رقم|تاريخ\s*الانتهاء|(?<![\u0600-\u06FFa-zA-Z])(?:إرسال|ارسال|ابعت|أرسل|ارسل|تقديم)\s*(?:رقم\s*)?(?:بطاقتك(?:\s*(?:الشخصي[ةه]|البنكي[ةه]))?|بياناتك|كارتك)|ت[اأ]كيد\s*(?:الارقام|الأرقام|بياناتك|هويتك|بيانات\s*الكارت))/gi,
  ],
  [
    "urgency_threat",
    "أسلوب ضغط زمني واستعجال أو تهديد بإيقاف الحساب أو إلغاء المكافأة",
    "استعجال وضغط نفسي",
    0.34,
    /(?:تم\s*(?:ايقاف|إيقاف|تعليق|تجميد)\s*(?:بطاقتك|حسابك|محفظتك)|سيتم\s*(?:تجميد|ايقاف|إيقاف|اغلاق|إغلاق|فصل|تعطيل|الغاء|إلغاء|حذف)(?:\s*(?:الحساب|البطاق[ةه]|الجائز[ةه]|المكاف[اأ][ةه]))?|معرض\s*لل[اإ]غلاق|خلال\s*(?:ساعتين|\d+\s*(?:دقيق[ةه]|دقايق|دقائق|ساع[ةه]|ساعات)|ساعات)(?:\s*قبل\s*(?:إلغاء|الغاء|انتهاء)\s*(?:المكاف[اأ][ةه]|الجائز[ةه]|العرض|المهل[ةه]))?|قبل\s*(?:ال[اإ]يقاف|(?:إلغاء|الغاء)\s*(?:المكاف[اأ][ةه]|الجائز[ةه]|العرض|الطلب)|انتهاء\s*(?:المهل[ةه]|العرض|الوقت))|تحديث\s*البيانات|حدث\s*بياناتك|(?:card|account)\s*(?:is\s*|has\s*been\s*)?(?:temporarily\s*)?(?:suspended|blocked|locked)|hatetwa2af|etwa2af|verify(?:ing)?\s*(?:now|immediately|your\s*(?:account|card|credentials|identity))|(?:بسبب\s*)?(?:نشاط|حرك[ةه])\s*غير\s*معتاد[ةه]?|محاول[ةه]\s*(?:دخول|سحب|شراء)\s*(?:غير\s*مصرح|مشبوه))/gi,
  ],
  [
    "wallet_mistake_scam",
    "حيلة التحويل بالخطأ على المحفظة الإلكترونية وطلب الإرجاع",
    "حيلة تحويل بالغلط",
    0.45,
    /(?:حولت(?:لك|هم).{0,25}بالغلط|تحويل.{0,25}بالغلط|رجعهم\s*عل[ىي]|ابعتهم(?:لي)?\s*تاني|حولهم(?:لي)?\s*(?:سريع|تاني))/gi,
  ],
  [
    "upfront_fee_scam",
    "طلب دفع رسوم أو عربون أو تحويل رصيد لاستلام جائزة أو قرض أو شحنة",
    "طلب رسوم مسبقة",
    0.36,
    /(?:رسوم\s*(?:اداري[ةه]|إداري[ةه]|تخليص|جمارك|تسجيل|ت[اأ]مين|فتح\s*الملف)|عربون\s*شحن|ابعت\s*رصيد|حول\s*رسوم|ادفع\s*(?:\d+|فورا|فوراً)|rosoom\s*(?:tasgeel|sha7n|idareya|edareya))/gi,
  ],
  [
    "fake_job_easy_money",
    "وعد بربح سريع أو قرض/شغل من البيت بمقابل مبالغ فيه",
    "وعد ربح سريع وهمي",
    0.35,
    /(?:دخل\s*يومي|ربح\s*(?:مضمون|فوري)|ضاعف\s*فلوسك|لايكات\s*عل[ىي]\s*(?:تيك\s*توك|يوتيوب)|ارباح\s*يومي[ةه]|قرض\s*فوري.{0,25}بدون\s*ضامن|منح[ةه]\s*العمال[ةه]|مرتب\s*\d+\s*جنيه\s*(?:يومي|اسبوعي)|تداول\s*(?:عملات|كريبتو|الكريبتو)|راتب\s*يومي|عمل\s*(?:اون|أون)لاين\s*من\s*(?:المنزل|البيت)|اربح\s*يومي[اًًا]*|مهام\s*لايكات|\bUSDT\b)/gi,
  ],
  [
    "attached_form_phishing",
    "طلب مراجعة أو استكمال بيانات الحساب عبر صفحة أو نموذج تحقق مرفق غير محدد المصدر — نمط تصيد هادئ",
    "طلب تحقق عبر صفحة/نموذج مرفق",
    0.44,
    /(?:(?:عبر|من\s*خلال|بواسطة)\s*(?:صفح[ةه]|نموذج|استمار[ةه]|رابط)\s*(?:التحقق|التحديث|التأكيد|التاكيد|المراجع[ةه])\s*(?:المرفق[ةه]?|التالي[ةه]?|أدناه|ادناه|المشار)|(?:صفح[ةه]|نموذج|استمار[ةه])\s*(?:التحقق|التحديث|التأكيد|التاكيد)\s*(?:المرفق[ةه]?|التالي[ةه]?|أدناه|ادناه)|(?:استكمال|إتمام|اتمام|مراجع[ةه]|تحديث)\s*(?:بيانات\s*(?:الحساب|حسابك\S*)|إجراءات\s*التحقق).{0,70}(?:صفح[ةه]|نموذج|استمار[ةه]|رابط)\s*(?:التحقق|التحديث|المرفق|التالي))/gi,
  ],
  [
    "impersonation_emergency_transfer",
    "انتحال شخصية قريب في موقف طارئ لطلب تحويل أموال عاجل",
    "طلب تحويل طارئ (انتحال قريب)",
    0.45,
    /(?:(?:رقمي|موبايلي|تليفوني|محفظتي|حسابي)\s*(?:القديم\s*)?(?:اتسرق|اتقفل|ضاع|اتهكر)\S*|(?:انا|أنا)\s*(?:اخوك|أخوك|ابنك|بنتك|صاحبك|اختك|أختك|ابن\s*عمك).{0,60}(?:حول\S*|ابعت\S*)|حول(?:لي|ي)\s*\d[\d,\.]*\s*(?:جنيه|جنية)?.{0,40}(?:بسرعة|بسرعه|ضروري|حالا|حالاً|دلوقتي))/gi,
  ],
];

// Strictly separates E-Wallets from Telecom Brands + includes official domains for spoof detection
const OFFICIAL_ORGS = [
  { name: "البنك الأهلي المصري", type: "BANK", aliases: ["البنك الاهلي", "الاهلي المصري", "الاهلي نت", "nbe", "national bank of egypt"], senders: new Set(["nbe", "alahly", "nbe-eg"]), officialDomains: ["nbe.com.eg"], domainTokens: ["nbe", "alahly"] },
  { name: "بنك مصر", type: "BANK", aliases: ["بنك مصر", "banquemisr", "banque misr", "bm online"], senders: new Set(["banquemisr", "bm", "bankmisr"]), officialDomains: ["banquemisr.com"], domainTokens: ["banquemisr", "misr-bank", "bankmisr"] },
  { name: "البنك التجاري الدولي (CIB)", type: "BANK", aliases: ["بنك cib", "التجاري الدولي", "cib mobile", "cib"], senders: new Set(["cib", "cib-eg", "cibegypt"]), officialDomains: ["cibeg.com"], domainTokens: ["cib"] },
  { name: "بنك القاهرة", type: "BANK", aliases: ["بنك القاهره", "banque du caire", "bdc"], senders: new Set(["bdc", "banqueducaire"]), officialDomains: ["bdc.com.eg"], domainTokens: ["banqueducaire", "bdc"] },
  { name: "البنك المركزي المصري", type: "BANK", aliases: ["البنك المركزي", "central bank of egypt", "cbe"], senders: new Set(["cbe", "cbe-eg"]), officialDomains: ["cbe.org.eg"], domainTokens: ["cbe", "centralbank"] },
  { name: "بنك QNB", type: "BANK", aliases: ["بنك qnb", "qnb", "قطر الوطني"], senders: new Set(["qnb", "qnbalahli"]), officialDomains: ["qnb.com.eg", "qnbalahli.com"], domainTokens: ["qnb"] },
  { name: "فودافون كاش", type: "WALLET", aliases: ["فودافون كاش", "فودفون كاش", "vodafone cash", "vf cash"], senders: new Set(["vodafone", "vfcash", "vf-cash"]), officialDomains: ["vodafone.com.eg"], domainTokens: ["vodafone", "vfcash"] },
  { name: "فودافون مصر (Vodafone)", type: "TELECOM", aliases: ["فودافون مصر", "فودافون", "فودفون", "ana vodafone", "vodafone"], senders: new Set(["vodafone", "vodafone-eg"]), officialDomains: ["vodafone.com.eg"], domainTokens: ["vodafone"], skipIfPresent: "فودافون كاش" },
  { name: "أورانج كاش", type: "WALLET", aliases: ["اورانج كاش", "اورنج كاش", "orange cash"], senders: new Set(["orange", "orangecash"]), officialDomains: ["orange.eg"], domainTokens: ["orange"] },
  { name: "أورانج مصر (Orange)", type: "TELECOM", aliases: ["اورانج", "اورنج", "my orange", "orange"], senders: new Set(["orange", "orange-eg"]), officialDomains: ["orange.eg"], domainTokens: ["orange"], skipIfPresent: "أورانج كاش" },
  { name: "اتصالات كاش", type: "WALLET", aliases: ["اتصالات كاش", "etisalat cash", "e& cash"], senders: new Set(["etisalat", "e&", "etisalatcash"]), officialDomains: ["etisalat.eg", "eand.com.eg"], domainTokens: ["etisalat"] },
  { name: "اتصالات مصر (e&)", type: "TELECOM", aliases: ["اتصالات مصر", "my etisalat", "etisalat"], senders: new Set(["etisalat", "e&"]), officialDomains: ["etisalat.eg", "eand.com.eg"], domainTokens: ["etisalat"], skipIfPresent: "اتصالات كاش" },
  { name: "إنستاباي (InstaPay)", type: "WALLET", aliases: ["انستاباي", "انستا باي", "instapay"], senders: new Set(["instapay"]), officialDomains: ["instapay.eg"], domainTokens: ["instapay"] },
  { name: "البريد المصري", type: "GOV_DELIVERY", aliases: ["البريد المصري", "هيئه البريد", "egypt post"], senders: new Set(["egyptpost", "egpost"]), officialDomains: ["egyptpost.org"], domainTokens: ["egyptpost", "eg-post"] },
  { name: "جهات حكومية / مرور / تموين", type: "GOV_DELIVERY", aliases: ["اداره المرور", "وزاره التضامن", "وزاره التموين", "شركه الكهرباء"], senders: new Set(["traffic", "eg-gov"]), officialDomains: ["digital.gov.eg"], domainTokens: ["traffic", "tamween", "takaful", "eg-gov", "eg-grant"] },
];

const DOMAIN_BRAND_MAP = [
  ["vodafone", "فودافون مصر (Vodafone)"],
  ["orange", "أورانج مصر (Orange)"],
  ["etisalat", "اتصالات مصر (e&)"],
  ["instapay", "إنستاباي (InstaPay)"],
  ["cib", "البنك التجاري الدولي (CIB)"],
  ["nbe", "البنك الأهلي المصري"],
  ["banquemisr", "بنك مصر"],
  ["misr-bank", "بنك مصر"],
  ["eg-post", "البريد المصري"],
  ["egyptpost", "البريد المصري"],
];

const OFFICIAL_VOICE_RE = /(?:عميل|عزيزي|تنبيه|اشعار|تحذير|تم\s*(?:اختيار\s*رقمك|ايقاف|تعليق|تجميد|استلام|ايداع|خصم|رصد)|سيتم\s*(?:الغاء|ايقاف|تجميد)|يرجي|شحنتك|طردك|محفظتك|بطاقتك|حسابك|مخالفه\s*مروريه|قسم\s*(?:مراجعه|الامان|البطاقات)|اداره\s*الامان|فريق\s*الحمايه|الدعم\s*الفني\s*للبنك)/i;
const GENERIC_BANK_ROLE_RE = /(?:قسم\s*(?:مراجعه\s*الحسابات|الامان|البطاقات|متابعه\s*العملاء)|اداره\s*الامان\s*البنكي|فريق\s*الحمايه\s*البنكيه|موظف\s*(?:الدعم\s*الفني\s*للبنك|قسم\s*البطاقات)|مراجع\s*الحسابات|خدمه\s*عملاء\s*(?:البنك|المحافظ))/i;

const EXPLAIN_STOPWORDS = new Set([
  "من", "في", "علي", "على", "الي", "إلى", "عن", "مع", "هذا", "هذه", "قبل", "بعد",
  "خلال", "لو", "ولو", "ان", "إن", "او", "أو", "يا", "اللي", "كان", "هو", "هي",
  "تم", "فقط", "اي", "أي", "كل", "ما", "لا", "لم", "لن", "قد", "حتي", "حتى",
  "التي", "الذي", "لك", "بها", "فيها", "عليها", "منها", "عندك", "عند", "غير",
  "خدمه", "العرض", "التالي", "ملحوظه", "تواصل", "بكل", "الخاص", "بك", "لكل",
  "يرجي", "يرجى", "التواصل", "اشعار", "إشعار", "ارسال", "إرسال", "البيانات", "حسابك", "الرسايل", "الرسائل", "منك", "الرقم",
  "مساء", "الخير", "بس", "el", "mn", "or", "to", "will", "be", "on", "at", "in", "of", "is", "it",
  "the", "and", "for", "with", "your", "from", "this", "that", "you", "are",
]);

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

function calibrateProb(rawProb, temperature) {
  const p = Math.min(1 - 1e-6, Math.max(1e-6, rawProb));
  const logit = Math.log(p / (1 - p));
  const cal = 1 / (1 + Math.exp(-logit / temperature));
  return Math.min(0.99, Math.max(0.01, cal));
}

function isMeaningfulNgram(term) {
  const t = term.trim().toLowerCase();
  if (!t || EXPLAIN_STOPWORDS.has(t)) return false;
  if (/^\d+$/.test(t)) return false;
  const parts = t.split(/\s+/);
  if (parts.every((p) => EXPLAIN_STOPWORDS.has(p) || /^\d+$/.test(p))) return false;
  return true;
}

function normalizeArabic(text) {
  if (!text) return "";
  let s = text.replace(/[٠-٩]/g, (d) => ARABIC_INDIC[d] || d);
  s = s.replace(/[\u0617-\u061A\u064B-\u0652\u0670\u0640]+/g, "");
  s = s.replace(/[أإآٱ]/g, "ا").replace(/ة/g, "ه").replace(/ى/g, "ي").replace(/ؤ/g, "و").replace(/ئ/g, "ي").replace(/ڤ/g, "ف");
  s = s.replace(/(?<![\u0600-\u06FF])([\u0600-\u06FF](?:\s+[\u0600-\u06FF]){2,})(?![\u0600-\u06FF])/g, (_, g1) => g1.replace(/\s+/g, ""));
  s = s.replace(/([^\d])\1{2,}/g, "$1");
  s = s.replace(/!+/g, "!");
  s = s.replace(URL_RE, " __URL__ ").replace(EG_PHONE_RE, " __PHONE__ ");
  return s.replace(/\s+/g, " ").trim();
}

function extractHost(url) {
  return String(url || "")
    .trim()
    .replace(/^https?:\/\//i, "")
    .split("/")[0]
    .split("?")[0]
    .split("#")[0]
    .split(":")[0]
    .toLowerCase();
}

function analyzeUrl(url) {
  const host = extractHost(url);
  const parts = host ? host.split(".") : [];
  const tld = parts.length >= 2 ? `.${parts[parts.length - 1]}` : "";
  const isOfficial = TRUSTED_DOMAINS.some((d) => host === d || host.endsWith(`.${d}`));
  const isShortener = SHORTENER_HOSTS.some((sh) => host.includes(sh));
  const highRiskTld = HIGH_RISK_TLDS.includes(tld);

  let spoofedBrand = null;
  if (!isOfficial) {
    for (const [tok, brandName] of DOMAIN_BRAND_MAP) {
      if (host.includes(tok)) {
        spoofedBrand = brandName;
        break;
      }
    }
  }

  let riskReason;
  if (isOfficial) riskReason = "نطاق رسمي موثوق";
  else if (spoofedBrand) riskReason = `دومين ينتحل اسم (${spoofedBrand}) على نطاق غير رسمي (${tld || host})`;
  else if (isShortener) riskReason = `رابط مختصر يخفي الوجهة الحقيقية (${host})`;
  else if (highRiskTld) riskReason = `نطاق خارجي غير معتاد عالي الخطورة (${tld})`;
  else riskReason = `رابط خارجي غير موثّق (${host})`;

  return {
    url,
    host,
    tld,
    is_official: isOfficial,
    is_suspicious: !isOfficial,
    is_shortener: isShortener,
    spoofed_brand: spoofedBrand,
    risk_reason_ar: riskReason,
  };
}

// ============================================================================
// LAB 2: REGEX SHIELD & INDEPENDENT URL FORENSICS
// ============================================================================
function runLab2(body) {
  const raw = body || "";
  const norm = normalizeArabic(raw);
  const urls = [];
  const suspiciousUrls = [];
  const urlAnalysis = [];
  const phones = [];
  const amounts = [];
  const spans = [];
  const matchedRules = [];
  const reasons = [];
  let risk = 0;

  for (const m of raw.matchAll(URL_RE)) {
    const u = m[0].replace(/[.,!?)]+$/, "");
    urls.push(u);
    const info = analyzeUrl(u);
    urlAnalysis.push(info);
    if (info.is_suspicious) {
      suspiciousUrls.push(u);
      spans.push({ text: u, start: m.index, end: m.index + u.length, type: "suspicious_url", label_ar: info.spoofed_brand ? "رابط مشبوه / دومين مزيف" : "رابط خارجي مشبوه", severity: "high" });
    }
  }
  for (const m of raw.matchAll(EG_PHONE_RE)) {
    phones.push(m[0]);
    spans.push({ text: m[0], start: m.index, end: m.index + m[0].length, type: "egyptian_phone", label_ar: "رقم موبايل شخصي", severity: "medium" });
  }
  for (const m of raw.matchAll(MONEY_RE)) {
    amounts.push(m[0]);
  }
  let negationDetected = NEGATION_SCOPE_RE.test(raw);
  let quotedScamDetected = false;
  let advisoryHijackDetected = false;
  const hasAdvisoryCue = SECURITY_ADVISORY_RE.test(raw);
  const metaWarning = META_WARNING_RE.test(raw) && suspiciousUrls.length === 0;
  const quotedRanges = [...raw.matchAll(QUOTED_SPAN_RE)].map((m) => [m.index, m.index + m[0].length]);
  const hasWarningCtx = hasAdvisoryCue || metaWarning;

  for (const [id, reason, spanLabel, weight, re] of SCAM_RULES) {
    let matches = [...raw.matchAll(re)];
    if (matches.length > 0 && hasWarningCtx && id !== "attached_form_phishing") {
      matches = matches.filter((m) => {
        if (isInQuotedWarning(raw, m.index, m.index + m[0].length, quotedRanges, hasWarningCtx)) {
          quotedScamDetected = true;
          return false;
        }
        return true;
      });
    }
    if (matches.length > 0 && (id === "otp_theft_request" || id === "sensitive_data_request" || id === "urgency_threat")) {
      matches = matches.filter((m) => {
        if (isNegatedInClause(raw, m.index)) {
          negationDetected = true;
          return false;
        }
        if (hasAdvisoryCue && suspiciousUrls.length === 0 && (id === "sensitive_data_request" || id === "urgency_threat")) {
          const localBefore = afterLastPivot(raw.slice(Math.max(0, m.index - 45), m.index));
          if (NEGATION_SCOPE_RE.test(localBefore) || /(?:عند\s*وجود|في\s*حال|احذر\s*من|لتفادي|حفاظ)/i.test(localBefore)) {
            return false;
          }
        }
        return true;
      });
    }
    if (matches.length > 0 && metaWarning && (id === "fake_prize_trigger" || id === "urgency_threat")) {
      negationDetected = true;
      matches = [];
    }
    if (matches.length > 0) {
      matchedRules.push(id);
      reasons.push(reason);
      risk += weight;
      for (const m of matches) {
        spans.push({ text: m[0], start: m.index, end: m.index + m[0].length, type: id, label_ar: spanLabel, severity: id === "otp_theft_request" ? "critical" : "high" });
      }
    }
  }
  if (matchedRules.includes("attached_form_phishing") || suspiciousUrls.length > 0) {
    for (const m of raw.matchAll(SOFT_CONSEQUENCE_RE)) {
      spans.push({ text: m[0], start: m.index, end: m.index + m[0].length, type: "soft_pressure", label_ar: "ضغط هادئ بتأثر الخدمات", severity: "medium" });
    }
  }
  const hasLiveAttackCta = suspiciousUrls.length > 0 || matchedRules.some((r) => r === "otp_theft_request" || r === "sensitive_data_request" || r === "attached_form_phishing");
  let isSecurityAdvisory = false;
  if (hasWarningCtx && hasLiveAttackCta) {
    advisoryHijackDetected = true;
    reasons.push("نمط خداع مزدوج (Advisory Hijack): تبدأ الرسالة بتحذير أمني لكسب الثقة، ثم تطلب تنفيذ إجراء أو مراجعة بيانات عبر نموذج أو رابط غير موثّق");
  } else if (((hasAdvisoryCue && (negationDetected || quotedScamDetected)) || metaWarning) && suspiciousUrls.length === 0 && matchedRules.length === 0 && phones.length === 0) {
    isSecurityAdvisory = true;
    risk = 0;
  }
  if (suspiciousUrls.length > 0) {
    risk += 0.32;
    const firstInfo = urlAnalysis.find((u) => u.is_suspicious);
    reasons.push(
      firstInfo?.spoofed_brand
        ? `رابط مشبوه (${firstInfo.url}) — ${firstInfo.risk_reason_ar}`
        : `يحتوي على رابط مشبوه أو مختصر (${suspiciousUrls[0]})`
    );
  }
  if (phones.length > 0 && matchedRules.length > 0) {
    risk += 0.16;
    reasons.push(`يطلب التواصل أو التحويل عبر رقم موبايل شخصي (${phones[0]})`);
  }
  if (amounts.length > 0 && (suspiciousUrls.length > 0 || matchedRules.includes("fake_prize_trigger") || matchedRules.includes("fake_job_easy_money"))) {
    risk += 0.15;
  }

  let otpCode = null;
  let isLegitOtp = false;
  const hasExplicitOtpDelivery = /(?:(?:هو|هي|is|:)\s*\d{4,8}\b|\b\d{4,8}\s*(?:وصالح|صالح|valid))/i.test(raw);
  if (OTP_CUE_RE.test(raw) && !quotedScamDetected && !(isSecurityAdvisory && !hasExplicitOtpDelivery) && suspiciousUrls.length === 0 && !matchedRules.includes("sensitive_data_request") && !matchedRules.includes("otp_theft_request")) {
    const noPhones = raw.replace(EG_PHONE_RE, "").replace(MONEY_RE, "").replace(/(?<!\d)(?:19|16|15)\d{3}(?!\d)/g, "");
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
    has_sensitive_req: (matchedRules.includes("sensitive_data_request") || matchedRules.includes("otp_theft_request")) ? 1 : 0,
    has_prize_trigger: matchedRules.includes("fake_prize_trigger") ? 1 : 0,
    has_urgency_threat: matchedRules.includes("urgency_threat") ? 1 : 0,
    has_wallet_mistake: matchedRules.includes("wallet_mistake_scam") ? 1 : 0,
    is_legit_otp_pattern: isLegitOtp ? 1 : 0,
    regex_risk_score: risk,
  };

  return { norm, urls, suspiciousUrls, urlAnalysis, phones, amounts, otpCode, isLegitOtp, isSecurityAdvisory, negationDetected, quotedScamDetected, advisoryHijackDetected, matchedRules, reasons, spans, risk, numericFeatures };
}

// ============================================================================
// LAB 1: TEXT INSPECTOR, SEPARATED ORG NER & DOMAIN/SENDER IMPERSONATION
// ============================================================================
function runLab1(body, sender, normText, suspiciousUrls = []) {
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
  const seenNames = new Set();
  for (const org of OFFICIAL_ORGS) {
    if (org.skipIfPresent && seenNames.has(org.skipIfPresent)) continue;
    if (org.aliases.some((a) => lowNorm.includes(a))) {
      seenNames.add(org.name);
      matchedOrgs.push(org);
      entities.push({ text: org.name, label: "ORG", subtype: org.type });
    }
  }

  let impersonation = false;
  let impersonatedEntity = null;
  let impersonationType = "NONE";
  let risk = 0;
  const reasons = [];
  const officialVoice = OFFICIAL_VOICE_RE.test(lowNorm);

  // 0. Brand extracted from the suspicious URL host itself (e.g. secure-cib.xyz -> CIB)
  for (const u of suspiciousUrls) {
    const h = extractHost(u);
    for (const org of OFFICIAL_ORGS) {
      if (seenNames.has(org.name)) continue;
      if ((org.domainTokens || []).some((tok) => h.includes(tok))) {
        seenNames.add(org.name);
        matchedOrgs.push(org);
        entities.push({ text: org.name, label: "ORG", subtype: org.type });
      }
    }
  }

  // 1. Domain-vs-Brand Verification (works even when Sender is UNKNOWN!)
  let spoofDone = false;
  if (matchedOrgs.length > 0 && suspiciousUrls.length > 0) {
   for (const org of matchedOrgs) {
    if (spoofDone) break;
    for (const u of suspiciousUrls) {
      const host = extractHost(u);
      const isOfficialHost = (org.officialDomains || []).some((d) => host === d || host.endsWith(`.${d}`));
      if (!isOfficialHost) {
        const spoofsBrand = (org.domainTokens || []).some((tok) => host.includes(tok));
        if (spoofsBrand || officialVoice) {
          impersonation = true;
          impersonatedEntity = org.name;
          impersonationType = "DOMAIN_BRAND_SPOOF";
          risk += spoofsBrand ? 0.72 : 0.52;
          const officialHint = org.officialDomains?.[0] || "النطاق الرسمي";
          reasons.push(
            spoofsBrand
              ? `انتحال جهة رسمية عبر دومين مزيف: الرسالة تستخدم اسم (${org.name}) مع رابط غير رسمي (${host}) لا يتبع النطاق الرسمي (${officialHint})`
              : `انتحال جهة رسمية: الرسالة تتحدث باسم (${org.name}) وتوجه لرابط خارجي غير موثّق (${host})`
          );
          spoofDone = true;
          break;
        }
      }
    }
   }
  }

  // 2. Sender-vs-Entity Verification
  if (!impersonation) {
    if (matchedOrgs.length > 0 && senderType === "PERSONAL_MOBILE" && officialVoice) {
      impersonation = true;
      impersonatedEntity = matchedOrgs[0].name;
      impersonationType = "SENDER_MISMATCH";
      risk += 0.65;
      reasons.push(`انتحال شخصية: المُرسِل رقم موبايل شخصي (${sender}) لكنه يتحدث بصفة جهة رسمية (${impersonatedEntity})`);
    } else if (matchedOrgs.length > 0 && senderType === "OFFICIAL_ALPHANUMERIC" && officialVoice) {
      if (!matchedOrgs.some((o) => o.senders.has(sClean.toLowerCase()))) {
        impersonation = true;
        impersonatedEntity = matchedOrgs[0].name;
        impersonationType = "SENDER_MISMATCH";
        risk += 0.45;
        reasons.push(`اسم المُرسِل (${sender}) لا يطابق الاسم الرسمي للجهة المذكورة (${impersonatedEntity})`);
      }
    } else if (senderType === "PERSONAL_MOBILE" && GENERIC_BANK_ROLE_RE.test(lowNorm)) {
      impersonation = true;
      impersonatedEntity = "جهة بنكية / دعم فني";
      impersonationType = "PERSONAL_SUPPORT_CLAIM";
      risk += 0.68;
      reasons.push(`انتحال صفة دعم بنكي: المُرسِل رقم موبايل شخصي (${sender}) يدّعي أنه من قسم مراجعة الحسابات أو الأمان البنكي`);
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

  return { wordCount: words.length, entities, senderType, impersonation, impersonatedEntity, impersonationType, risk, reasons, numericFeatures };
}

// ============================================================================
// LAB 3: TRAINED DUAL WORD (1,2) + CHAR (3,5) TF-IDF CLASSIFIER
// ============================================================================
function runLab3(normText, combinedNum) {
  const l3 = MODEL.lab3;
  const low = normText.toLowerCase();
  const tokens = low.match(WORD_RE) || [];

  const wCounts = new Map();
  for (let i = 0; i < tokens.length; i++) {
    const u = tokens[i];
    if (l3.words[u]) wCounts.set(u, (wCounts.get(u) || 0) + 1);
    if (i + 1 < tokens.length) {
      const bi = `${u} ${tokens[i + 1]}`;
      if (l3.words[bi]) wCounts.set(bi, (wCounts.get(bi) || 0) + 1);
    }
  }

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
    if (x * ct > 0.08 && isMeaningfulNgram(term)) {
      const displayPriority = (x * ct) * (term.includes(" ") ? 1.65 : 1.0);
      topContribs.push([term, displayPriority]);
    }
  }
  for (const [val, cf, ct] of cTfidf) {
    const x = val / cNorm;
    zFused += x * cf;
    zText += x * ct;
  }

  for (let i = 0; i < l3.num_features.length; i++) {
    const k = l3.num_features[i];
    const v = combinedNum[k] || 0;
    const scaled = ((v - l3.scaler_mean[i]) / (l3.scaler_scale[i] || 1)) * 0.45;
    zFused += scaled * l3.num_coefs[i];
  }

  topContribs.sort((a, b) => b[1] - a[1]);
  const rawFused = sigmoid(zFused);
  const rawText = sigmoid(zText);
  const calFused = calibrateProb(rawFused, 1.30);
  const probText = calibrateProb(rawText, 1.30);
  const probFused = (combinedNum.scam_rule_count || 0) >= 1 ? Math.max(calFused, Math.min(0.99, probText * 0.96)) : calFused;

  return {
    probFused,
    probText,
    topNgrams: probFused >= 0.35 ? topContribs.slice(0, 5).map((x) => x[0]) : [],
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

  let zBin = l4.bin_intercept;
  for (let d = 0; d < dim; d++) zBin += vec[d] * l4.bin_coef[d];
  const rawProb = sigmoid(zBin);
  const scamProb = calibrateProb(rawProb, 1.45);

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
    catAr: scamProb >= 0.45 ? (CAT_AR[catKey] || "احتيال ونصب عام") : "سياق لغوي طبيعي (آمن)",
    cosSim: Math.round(cosSim * 10000) / 10000,
  };
}

// ============================================================================
// MASTER 4-LAB CALIBRATED FUSION ENGINE
// ============================================================================
function analyzeMessage(body, sender = "") {
  const t0 = performance.now();
  const l2 = runLab2(body);
  const l1 = runLab1(body, sender, l2.norm, l2.suspiciousUrls);
  const combinedNum = { ...l2.numericFeatures, ...l1.numericFeatures };
  const l3 = runLab3(l2.norm, combinedNum);
  const l4 = runLab4(l2.norm);

  // Exact 100%-Sum Weighted Ensemble (15% + 25% + 40% + 20% = 100%) + Auditable Overrides
  const W1 = 0.15, W2 = 0.25, W3 = 0.40, W4 = 0.20;
  const cL1 = W1 * l1.risk;
  const cL2 = W2 * l2.risk;
  const cL3 = W3 * l3.probFused;
  const cL4 = W4 * l4.scamProb;
  const baseFused = cL1 + cL2 + cL3 + cL4;
  const baseScore = Math.round(Math.min(0.99, Math.max(0, baseFused)) * 100);

  let fused = baseFused;
  let overrideReason = null;

  if (l2.isSecurityAdvisory && !l1.impersonation && l2.suspiciousUrls.length === 0 && l2.matchedRules.length === 0) {
    if (fused > 0.12) {
      fused = Math.min(fused, 0.08);
      overrideReason = "تعديل النية والسياق (Negation/Intent): رُصد نفي صريح وتحذير توعوي بعدم مشاركة البيانات دون أي روابط أو طلب بيانات.";
    }
  } else if (l2.isLegitOtp && l1.senderType === "OFFICIAL_ALPHANUMERIC" && !l1.impersonation && l2.suspiciousUrls.length === 0 && l2.matchedRules.length === 0) {
    if (fused > 0.08) {
      fused = Math.min(fused, 0.08);
      overrideReason = "قاعدة حماية الـ OTP: كود تحقق رسمي بدون روابط مشبوهة أو طلب مشاركة.";
    }
  } else {
    if (l2.matchedRules.includes("otp_theft_request") && fused < 0.94) {
      fused = 0.94;
      overrideReason = "قاعدة حماية حرجة (Override): طلب إرسال أو مشاركة كود OTP السري يرفع الخطورة تلقائياً إلى 94% كحد أدنى.";
    } else if (l1.impersonation && (l2.suspiciousUrls.length > 0 || l2.matchedRules.includes("sensitive_data_request")) && fused < 0.92) {
      fused = 0.92;
      overrideReason = "قاعدة حماية حرجة (Override): ثبوت انتحال جهة رسمية مع رابط مشبوه أو طلب بيانات يرفع الخطورة إلى 92% كحد أدنى.";
    } else if ((l2.matchedRules.includes("impersonation_emergency_transfer") || l2.matchedRules.includes("wallet_mistake_scam")) && fused < 0.80) {
      fused = 0.80;
      overrideReason = "قاعدة حماية (Override): طلب تحويل أموال عاجل عبر انتحال شخص قريب أو حيلة التحويل بالخطأ يرفع الخطورة إلى 80% كحد أدنى.";
    } else if (l2.matchedRules.length >= 2 && fused < 0.88) {
      fused = 0.88;
      overrideReason = "قاعدة حماية (Override): تطابق مؤشرين أو أكثر من قواعد النصب الصريحة يرفع الخطورة إلى 88% كحد أدنى.";
    } else if (l2.advisoryHijackDetected && l2.matchedRules.includes("attached_form_phishing") && fused < 0.64) {
      fused = 0.64;
      overrideReason = "تحليل السياق والنية (Stage 5 — Advisory Hijack): تبدأ الرسالة بتحذير أمني ظاهري، لكنها تنتهي بطلب مراجعة بيانات عبر نموذج تحقق مرفق غير محدد المصدر.";
    } else if (l2.matchedRules.includes("attached_form_phishing") && fused < 0.56) {
      fused = 0.56;
      overrideReason = "تحليل السياق والنية (Stage 5 — Calm Phishing CTA): رُصد طلب مراجعة أو تحديث بيانات الحساب عبر صفحة/نموذج تحقق مرفق غير موثّق — يُصنّف كمشتبه به لحين التحقق من المصدر.";
    } else if (l3.probFused >= 0.90 && l4.scamProb >= 0.88 && !l2.isSecurityAdvisory && !l2.negationDetected && fused < 0.78) {
      fused = 0.78;
      overrideReason = "قاعدة إجماع التعلم الآلي (ML Consensus): توافق قوي جداً بين TF-IDF (≥90%) و Word2Vec (≥88%) على أن النص احتيالي.";
    } else if (l4.scamProb >= 0.72 && (l1.impersonation || l2.matchedRules.length >= 1) && fused < 0.78) {
      fused = 0.78;
      overrideReason = "قاعدة تعزيز دلالي: تطابق التحليل الدلالي (Lab 4) مع مؤشرات القواعد أو الانتحال.";
    } else if (l1.risk === 0 && l2.risk === 0 && l2.suspiciousUrls.length === 0 && l3.probFused < 0.20 && fused > 0.15) {
      fused = Math.min(fused, 0.12);
      overrideReason = "حماية ضد الإنذار الكاذب: إجماع طبقات NER و Regex و TF-IDF على سلامة النص يمنع طبقة واحدة من رفع الخطورة.";
    }
  }

  const riskScore = Math.round(Math.min(0.99, Math.max(0, fused)) * 100);
  const overrideDelta = riskScore - baseScore;
  const riskLevelAr =
    riskScore >= 85 ? "خطورة مرتفعة جداً"
      : riskScore >= 75 ? "خطورة مرتفعة"
      : riskScore >= 40 ? "خطورة متوسطة"
      : "خطورة منخفضة";

  const activeScores = [l3.probFused, l4.scamProb, l2.risk];
  if (l1.entities.length > 0 || l1.impersonation) activeScores.push(l1.risk);
  const spread = Math.max(...activeScores) - Math.min(...activeScores);
  const decisionMargin = Math.abs(fused - 0.5) * 2;
  const confidenceScore = Math.round(Math.min(0.98, Math.max(0.52, 0.55 + 0.35 * decisionMargin + 0.12 * (1 - spread))) * 100);

  let disagreementNote = null;
  if (riskScore < 40 && l4.scamProb >= 0.65 && l3.probFused < 0.25 && l2.risk < 0.15) {
    disagreementNote = `ملاحظة شفافية: الطبقة الدلالية (Lab 4 = ${Math.round(l4.scamProb * 100)}%) أشارت لتشابه جزئي في المفردات، بينما أكدت طبقات الكيانات والقواعد و TF-IDF خلو الرسالة من أي رابط أو طلب بيانات — فتم ترجيح إجماع الطبقات.`;
  } else if (riskScore >= 75 && l1.risk === 0 && l1.entities.length > 0 && l1.senderType === "UNKNOWN") {
    disagreementNote = "ملاحظة شفافية: ذُكرت جهة رسمية داخل النص دون توفر هوية مُرسِل للتحقق، بينما أثبتت بقية الطبقات وجود مؤشرات احتيال قوية.";
  } else if (spread >= 0.65 && riskScore >= 40 && riskScore < 75) {
    disagreementNote = "ملاحظة شفافية: يوجد تباين بين نتائج الطبقات الأربعة؛ يُنصح بمراجعة هوية المُرسِل وعدم الضغط على أي روابط.";
  }

  const layerImpacts = {
    lab_1_ner: { score_pct: Math.round(l1.risk * 1000) / 10, weight_pct: 15, risk_points: Math.round(cL1 * 1000) / 10 },
    lab_2_regex: { score_pct: Math.round(l2.risk * 1000) / 10, weight_pct: 25, risk_points: Math.round(cL2 * 1000) / 10 },
    lab_3_tfidf: { score_pct: Math.round(l3.probFused * 1000) / 10, weight_pct: 40, risk_points: Math.round(cL3 * 1000) / 10 },
    lab_4_w2v: { score_pct: Math.round(l4.scamProb * 1000) / 10, weight_pct: 20, risk_points: Math.round(cL4 * 1000) / 10 },
  };
  const decisionMath = {
    weights_sum_pct: 100,
    base_weighted_score: baseScore,
    override_delta: overrideDelta,
    final_risk_score: riskScore,
    override_reason_ar: overrideReason,
    detected_intent: l2.advisoryHijackDetected ? "ADVISORY_HIJACK" : l2.matchedRules.includes("attached_form_phishing") ? "CALM_PHISHING_CTA" : l2.isLegitOtp ? "OTP_VERIFICATION" : l2.isSecurityAdvisory ? "SECURITY_ADVISORY" : riskScore >= 40 ? "SCAM_REQUEST" : "NORMAL_INFO",
    negation_detected: l2.negationDetected,
    quoted_scam_detected: l2.quotedScamDetected,
    advisory_hijack_detected: l2.advisoryHijackDetected,
  };
  const layerContributions = {
    lab_1_ner_pct: Math.round(cL1 * 1000) / 10,
    lab_2_regex_pct: Math.round(cL2 * 1000) / 10,
    lab_3_tfidf_pct: Math.round(cL3 * 1000) / 10,
    lab_4_w2v_pct: Math.round(cL4 * 1000) / 10,
  };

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
    recommendation = l2.isSecurityAdvisory
      ? "رسالة توعوية/تحذير أمني سليم يحذّرك من مشاركة البيانات ولا يطلب منك إرسال أي معلومات أو الضغط على روابط."
      : (l1.senderType === "UNKNOWN" && l1.entities.length > 0)
        ? "محتوى الرسالة لا يحتوي على مؤشرات احتيال واضحة (ملاحظة: لم يتم إدخال هوية المُرسِل للتحقق من صدورها رسمياً عن الجهة المذكورة)."
        : "محتوى الرسالة لا يحتوي على مؤشرات احتيال واضحة.";
    disableLinks = false;
  }

  const reasons = [];
  if (status === "SCAM" || status === "SUSPICIOUS") {
    reasons.push(...l1.reasons, ...l2.reasons);
    if (l3.probFused >= 0.70 && l3.topNgrams.length > 0) {
      const pretty = l3.topNgrams.slice(0, 3).map((ng) => ng.replace(/__url__/gi, "رابط مشبوه").replace(/__phone__/gi, "رقم هاتف"));
      reasons.push(`تحليل العبارات (TF-IDF N-Grams) رصد أنماط احتيال قوية مثل: (${pretty.join("، ")})`);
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
    else if (eTypes.has("WALLET") && !l2.matchedRules.includes("fake_prize_trigger")) catKey = "wallet_fraud";
    else if ((eTypes.has("BANK") || l1.impersonationType === "PERSONAL_SUPPORT_CLAIM") && (l2.matchedRules.includes("urgency_threat") || l2.matchedRules.includes("sensitive_data_request") || l2.matchedRules.includes("attached_form_phishing"))) catKey = "bank_impersonation";
    else if (eTypes.has("GOV_DELIVERY") && l2.suspiciousUrls.length > 0) catKey = "phishing_delivery";
    catAr = CAT_AR[catKey] || "احتيال ونصب عام";
  } else if (status === "OTP") {
    catKey = "safe_otp";
    catAr = "كود تفعيل / رمز تحقق (OTP)";
  } else if (l2.isSecurityAdvisory) {
    catKey = "safe_security_advisory";
    catAr = "تنبيه أمني وتوعية (آمن)";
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
    risk_level_ar: riskLevelAr,
    confidence_score: confidenceScore,
    decision_math: decisionMath,
    layer_impacts: layerImpacts,
    layer_contributions: layerContributions,
    disagreement_note_ar: disagreementNote,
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
      url_analysis: l2.urlAnalysis,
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
        impersonation_type: l1.impersonationType,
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
        engine: "Bayyin 4-Lab + Stage-5 Context Arabic NLP Edge Engine v3.7 (Cloudflare Workers)",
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
