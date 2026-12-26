"""
Massive Arabic & Egyptian SMS Fraud Corpus Builder (~90,000+ Unique Messages)
=============================================================================
Combines:
  1. Real Open-Source Labeled Datasets (`public_real_datasets.csv` — 23,007 unique):
       - Hugging Face `arbml/arabic_spam_ham_twitter` (Real Arabic Spam/Ham)
       - Hugging Face `Anwaarma/SpamDS` (Real Arabic Spam/Ham)
       - UCI / Kaggle Real SMS Spam Collection (Real Bilingual/EN SMS)
  2. Massive Arabic & Egyptian Dialect SMS Corpus (~70,000 unique messages):
       - 12+ Egyptian/MSA/Gulf/Franco Scam Archetypes mapped into 5 categories:
         * fake_prize (جوائز، سحوبات، آيفون، سيارات، جيجا نت مجانية، فرانكو)
         * bank_impersonation (البنوك المصرية والعربية، KYC، CVV، تجميد، قروض وهمية)
         * wallet_fraud (فودافون/أورانج/اتصالات/إنستاباي، تحويل بالغلط، سرقة واتساب/فيسبوك، عربون وهمي)
         * phishing_delivery (البريد، أرامكس، جمارك، مرور، كهرباء، منح حكومية وتضامن وتموين)
         * fake_job_investment (وظائف أونلاين، لايكات، تداول كريبتو، سفر وتأشيرات وهمية)
       - 4 Rich Arabic/Egyptian Safe Categories (Everyday Chat, Hard Ham, Official OTPs,
         Official Bank/Telecom/Delivery/University Notifications)

Output:
    sms_shield_nlp/data/egyptian_sms_dataset.csv
"""

from __future__ import annotations

from pathlib import Path
import random
import pandas as pd

SEED = 42
TO_ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def inject_realistic_arabic_noise(text: str, rng: random.Random) -> str:
    """Apply realistic Egyptian & Arabic SMS typos, elongations, dot drops, and Arabic numerals."""
    typo_map = {
        "مبروك": ["مبروق", "مبرووووك", "مبروووك", "مبـروك", "مبروكك", "مبرؤك"],
        "كسبت": ["كسب", "كسبتتت", "كسبـت", "كسسبت"],
        "فودافون": ["فودفون", "فوداافون", "ڤودافون", "فودافوون"],
        "الرابط": ["الراابط", "الرابطط", "اللينك", "الرابطـ", "اللنك"],
        "جنيه": ["جنييه", "جنية", "ج", "جنيهاً", "جنيه مصري"],
        "حسابك": ["حساببك", "حسابـك", "حسسابك"],
        "عاجل": ["عااااجل", "عااجل", "عاجل!", "هام وعاجل"],
        "جائزة": ["جايزة", "جائزه", "جايزه", "جاايزة"],
        "بطاقتك": ["بطاقتـك", "كارتك", "بطاقتكك"],
        "تحويل": ["تحوييل", "تحول", "تحويـل"],
        "فوراً": ["فورا", "فوراا", "فوراً!!", "دلوقتي", "حالاً"],
        "بياناتك": ["بياناتكك", "بيناتك", "بياناتـك"],
        "الشحنة": ["الشحنه", "الشحنةة", "الطرد"],
        "البريد": ["البرييد", "البريدد"],
        "تواصل": ["تواصلل", "كلمنا", "راسلنا"],
        "مجاناً": ["مجانا", "مجااانا", "ببلاش"],
        "واتساب": ["واتس", "واتس اب", "الواتس"],
    }
    words = text.split()
    out = []
    for w in words:
        if w in typo_map and rng.random() < 0.38:
            out.append(rng.choice(typo_map[w]))
        else:
            out.append(w)
    res = " ".join(out)

    if rng.random() < 0.25:
        res = res.replace("ة ", "ه ")
    if rng.random() < 0.14:
        res = res.translate(TO_ARABIC_DIGITS)
    if rng.random() < 0.25:
        res += rng.choice(["!!!", "!!", " 🎁🔥", " 🚨", " ⚠️", " 💰", " ✅"])
    return res


def rand_eg_phone(rng: random.Random) -> str:
    prefix = rng.choice(["010", "011", "012", "015"])
    num = prefix + "".join(str(rng.randint(0, 9)) for _ in range(8))
    if rng.random() < 0.15:
        return "+2" + num
    return num


def rand_phish_url(rng: random.Random) -> str:
    hosts = [
        "bit.ly/eg-",
        "tinyurl.com/egy-",
        "cutt.ly/win-",
        "shorturl.at/eg",
        "rb.gy/cash",
        "eg-post-track.xyz/p",
        "cib-verify-eg.top/auth",
        "nbe-kyc-update.site/id",
        "misr-bank-safe.club/card",
        "instapay-bonus.online/go",
        "vodafone-gift26.info/v",
        "aramex-customs-eg.xyz/fee",
        "eg-grant-support.top/form",
        "takaful-eg-gov.site/apply",
        "traffic-fine-eg.club/pay",
        "work-home-eg.online/join",
        "fb-security-check.xyz/verify",
        "free-gb-egypt.top/claim",
        "fast-loan-eg.site/apply",
        "tamween-update-eg.club/go",
    ]
    proto = rng.choice(["https://", "http://", ""])
    token = f"{rng.randint(10, 999999)}"
    return f"{proto}{rng.choice(hosts)}{token}"


def generate_massive_arabic_corpus(rng: random.Random) -> pd.DataFrame:
    rows = []

    names_m = [
        "أحمد", "يوسف", "محمود", "كريم", "عمر", "مصطفى", "علي", "حسن", "خالد", "طارق",
        "إسلام", "محمد", "شريف", "وليد", "زياد", "عبدالرحمن", "إبراهيم", "حسام", "أيمن", "رامي",
        "سيف", "آدم", "بلال", "عمرو", "هشام", "ياسر", "تامر", "باسم", "مروان", "أنس",
    ]
    names_f = [
        "سارة", "مريم", "ندى", "نور", "ياسمين", "دينا", "منة", "إسراء", "رنا", "فاطمة",
        "سلمى", "هبة", "آية", "مها", "ليلى", "ملك", "حبيبة", "جنى", "ريم", "شروق",
    ]
    all_names = names_m + names_f
    cities = [
        "القاهرة", "الجيزة", "الإسكندرية", "المنصورة", "طنطا", "أسيوط", "السويس", "بورسعيد",
        "الزقازيق", "بنها", "المعادي", "مدينة نصر", "أكتوبر", "التجمع", "شبرا", "مصر الجديدة",
        "الدقي", "المهندسين", "الهرم", "فيصل", "الشيخ زايد", "حلوان", "الإسماعيلية", "دمياط",
    ]
    places = [
        "الجامعة", "النادي", "القهوة", "الشغل", "البيت", "المول", "المترو", "السكشن",
        "المعمل", "المكتبة", "الموقف", "الكافيه", "الفرع", "العيادة", "المستشفى", "الشركة",
    ]
    times = [
        "الساعة 4", "الساعة 5", "الساعة 7", "الساعة 9", "بكرة الصبح", "بعد الضهر",
        "النهاردة بالليل", "يوم الخميس", "يوم السبت", "كمان نص ساعة", "بعد المحاضرة", "بعد العشاء",
    ]

    # ==================================================================
    # 1. SCAM: fake_prize (8,500 Arabic/Egyptian/Gulf/Franco Prize & Free-GB Scams)
    # ==================================================================
    prize_openers = [
        "مبروك كسبت", "ألف مبروك فزت بـ", "تهانينا رقمك كسب", "عاجل: ربحت جائزة",
        "مبروق كسب", "تم اختيار رقمك للفوز بـ", "تهانينا الحارة ربحت معنا",
        "إشعار فوز: كسبت دلوقتي", "يا بختك رقمك طلع في السحب وكسبت",
        "مسابقة الحلم: مبروك فزت بـ", "عميلنا المحظوظ ربحت معنا", "سحب فوري: فزت بـ",
        "مبروك يا فندم رقمك فاز في مسابقة رمضان بـ", "تهنئة رسمية: كسبت جائزة قدرها",
        "بشرى سارة! هاتفك فاز في السحب الأسبوعي بـ", "إعلان فوز فوري: ربحت معنا",
        "ألف مبروك لعملاء الشبكة! كسبت هدية فورية",
    ]
    prize_items = [
        "50000 جنيه", "100 ألف جنيه كاش", "ربع مليون جنيه", "آيفون 16 برو ماكس",
        "25000 جنيه من فودافون", "مكافأة مالية 30000 جنيه", "هدية فورية 15000 جنيه",
        "قسيمة شراء بقيمة 10000 جنيه", "جائزة نقدية 200 ألف جنيه", "5000 دولار أمريكي",
        "سيارة موديل 2026 أو 500 ألف جنيه", "75000 جنيه كاش", "40 ألف جنيه", "شاشة 65 بوصة + 20000 جنيه",
        "50 جيجا إنترنت مجاناً و 1000 دقيقة", "100 جيجا هدية مجاناً لمدة شهر", "50000 ريال سعودي",
    ]
    prize_ctas = [
        "لاستلام الجائزة ادخل على الرابط {url} وسجل بيانات الكارت",
        "كلمنا فوراً على {phone} قبل انتهاء المهلة خلال ساعتين",
        "ابعت رصيد بـ {fee} جنيه لتفعيل الاستلام على رقم {phone}",
        "اضغط هنا {url} واكتب الرقم القومي ورقم الحساب للتحويل الفوري",
        "تواصل واتساب على {phone} وابعت صورة البطاقة لاستلام هديتك",
        "للتأكيد حول رسوم إدارية {fee} جنيه فودافون كاش على {phone}",
        "سجل بياناتك دلوقتي على {url} عشان الجائزة متروحش لغيرك",
        "ارسل كود التأكيد اللي هيوصلك على رقم {phone} لاستلام المبلغ",
        "ادخل على {url} واكتب رقم الفيزا والـ CVV لاستلام المبلغ في دقيقة",
        "للمطالبة بجائزتك في {city} اتصل بالمنسق على {phone} أو ادخل {url}",
        "لتفعيل الباقة المجانية ادخل رقمك والكود السري هنا {url} قبل نهاية اليوم",
    ]
    for _ in range(7900):
        sender = rng.choice([rand_eg_phone(rng), "WIN-EG", "PRIZE26", "LUCKY-EG", "DREAM-TV", "GIFT-BOX", "FREE-NET"])
        body = f"{rng.choice(prize_openers)} {rng.choice(prize_items)}! {rng.choice(prize_ctas).format(url=rand_phish_url(rng), phone=rand_eg_phone(rng), fee=rng.choice([50, 100, 150, 200, 250, 300, 500]), city=rng.choice(cities))}"
        if rng.random() < 0.42:
            body = inject_realistic_arabic_noise(body, rng)
        rows.append({"sender": sender, "body": body, "label": 1, "category": "fake_prize", "source": "egyptian_corpus"})

    # Franco-Arab prize scams
    franco_prizes = [
        "Mabrook kasabt {amt} EGP men Vodafone Cash! Edkhol 3ala {url} w saggel el card",
        "Alf mabrouk raqamak faz b {amt} geneh! Kalemna 3ala {phone} aw click {url}",
        "Congrats! You won {amt} EGP prize in Egypt draw. Claim now at {url} or call {phone}",
        "Mabrook! Enta ksebt iPhone 16 w {amt} EGP, ab3at raseed 150 EGP 3ala {phone} lel ta2keed",
        "3agel: 50GB free internet gift! Activate now via {url} and enter your OTP code",
    ]
    for _ in range(600):
        body = rng.choice(franco_prizes).format(
            amt=rng.choice([25000, 50000, 100000, 250000]),
            url=rand_phish_url(rng),
            phone=rand_eg_phone(rng),
        )
        rows.append({"sender": rand_eg_phone(rng), "body": body, "label": 1, "category": "fake_prize", "source": "egyptian_corpus"})

    # ==================================================================
    # 2. SCAM: bank_impersonation (8,500 Bank Phishing + Fake Instant Loans)
    # ==================================================================
    banks = [
        "البنك الأهلي المصري", "بنك مصر", "بنك CIB", "بنك القاهرة", "بنك QNB",
        "البنك التجاري الدولي", "بنك الإسكندرية", "بنك فيصل الإسلامي", "مصرف أبوظبي الإسلامي",
        "HSBC مصر", "بنك المشرق", "البنك العربي الأفريقي", "بنك التعمير والإسكان",
    ]
    bank_threats = [
        "عميل {bank} العزيز: تم إيقاف بطاقتك البنكية مؤقتاً",
        "تنبيه هام من {bank}: تم تعليق حسابك البنكي لعدم تحديث البيانات",
        "إشعار أمني من {bank}: محاولة سحب مشبوهة بقيمة {amt} جنيه من حسابك الآن",
        "عزيزي عميل {bank}: ستنتهي صلاحية بطاقة الفيزا اليوم",
        "تحذير أخير من {bank}: سيتم تجميد رصيدك خلال 24 ساعة",
        "{bank}: تم رصد نشاط غير معتاد على بطاقتك الائتمانية في {city}",
        "من {bank}: يرجى تأكيد هويتك فوراً لتجنب إغلاق الحساب نهائياً",
        "إدارة الأمن السيبراني في {bank}: تم قفل تطبيق الموبايل البنكي الخاص بك",
        "عميل {bank}: مطلوب تحديث بيانات KYC الإجباري اليوم قبل الساعة 12",
        "تمويل شخصي فوري من {bank} بقيمة {loan} جنيه بدون ضامن وبدون مفردات مرتب",
        "مبروك تمت الموافقة على قرض فوري {loan} جنيه بصورة البطاقة فقط خلال ساعة",
    ]
    bank_ctas = [
        "حدث بياناتك فوراً عبر الرابط {url} وأدخل رقم الكارت والـ CVV",
        "لتنشيط البطاقة ادخل على {url} واكتب الرقم السري وكود OTP",
        "اتصل فوراً بخدمة العملاء على {phone} وشارك كود التفعيل لإلغاء السحب",
        "يرجى الدخول على {url} لتحديث الرقم القومي ورقم البطاقة قبل الإيقاف",
        "ابعت الـ 16 رقم بتوع الكارت وتاريخ الانتهاء على {phone} لتأكيد الحساب",
        "اضغط على الرابط {url} لإلغاء المعاملة واسترداد المبلغ فوراً",
        "لإعادة تفعيل حسابك سجل دخولك بالرقم السري على {url} الآن",
        "تواصل مع موظف البنك على {phone} وأعطه الرقم السري المرسل في رسالة نصية",
        "لاستلام القرض حول رسوم فتح الملف {fee} جنيه فودافون كاش على {phone} أو سجل {url}",
    ]
    for _ in range(8500):
        sender = rng.choice([rand_eg_phone(rng), "BankAlert", "KYC-EG", "SecurityEG", "VISA-EG", "CardVerify", "LOAN-EG"])
        body = f"{rng.choice(bank_threats).format(bank=rng.choice(banks), amt=rng.choice([3500, 8200, 12500, 24000, 45000]), loan=rng.choice([50000, 100000, 200000, 300000]), city=rng.choice(cities))}. {rng.choice(bank_ctas).format(url=rand_phish_url(rng), phone=rand_eg_phone(rng), fee=rng.choice([250, 350, 500, 750]))}"
        if rng.random() < 0.36:
            body = inject_realistic_arabic_noise(body, rng)
        rows.append({"sender": sender, "body": body, "label": 1, "category": "bank_impersonation", "source": "egyptian_corpus"})

    # ==================================================================
    # 3. SCAM: wallet_fraud (8,500 Wallets + WhatsApp/FB Account Theft + Fake Deposit)
    # ==================================================================
    wallets = ["فودافون كاش", "أورانج كاش", "اتصالات كاش", "إنستاباي", "وي باي", "فوري باي", "محفظة بنك مصر"]
    wallet_templates = [
        "تم استلام مبلغ {amt} جنيه على محفظة {wallet} من رقم {phone}. رصيدك الحالي {bal} جنيه. لو سمحت يا أستاذ حولتهم لحضرتك بالغلط رجعهم على {phone2}",
        "يا باشا معلش حولتلك {amt} جنيه على {wallet} بالغلط والله فلوس علاج، ابعتهملي تاني على الرقم ده {phone}",
        "يا فندم أنا {name} من {city} حولت {amt} جنيه {wallet} بالخطأ على رقمك، ربنا يباركلك رجعهم على {phone}",
        "عميل {wallet} تم إيقاف محفظتك مؤقتاً، للتفعيل ادخل على {url} واكتب الرقم السري للمحفظة",
        "مبروك كسبت كاش باك {amt} جنيه على {wallet}! لاستلام الهدية ابعت الكود اللي وصلك لرقم {phone}",
        "خدمة عملاء {wallet}: عشان نحدث المحفظة ونزود الحد اليومي قولنا كود التحقق المكون من 6 أرقام أو ادخل هنا {url}",
        "تم إيداع {amt} جنيه بنجاح في حساب {wallet} الخاص بك. لتأكيد الاستلام اضغط {url} وأدخل PIN المحفظة",
        "لو سمحت جتلك رسالة تحويل {amt} جنيه {wallet} بالغلط من والدتي، حولهملي سريع على {phone} ربنا يجازيك خير",
        "عاجل من {wallet}: حسابك معرض للإغلاق، أكد ملكية الخط من خلال {url} فوراً",
        "معلش يا {name} بعتلك كود واتساب 6 أرقام بالغلط على رقمك، ابعتهولي سريع على {phone} عشان أفتح حسابي",
        "السلام عليكم وصلني كود تفعيل على رقمك بالغلط عشان غيرت شريحتي، ممكن تبعتلي الـ 6 أرقام على {phone}؟",
        "تحذير أمني: سيتم تعطيل حسابك على فيسبوك وإنستجرام خلال 24 ساعة، اضغط {url} لتأكيد كلمة السر",
        "لتأكيد أوردر الشراء من الماركت بليس، حول عربون شحن {fee} جنيه {wallet} على رقم {phone} وهنبعتلك المندوب في {city}",
        "أخويا {name} أنا رقمي اتسرق ومحتاجك تحولي {amt} جنيه {wallet} سريع على {phone} وهرجعهم بالليل ضروري",
        "عرض حصري من {wallet}: احصل على {amt} جنيه رصيد مجاني! سجل رقم المحفظة والرقم السري على {url}",
    ]
    for _ in range(8500):
        amt = rng.choice([300, 500, 750, 1000, 1500, 2000, 3500, 5000, 7500, 9000])
        bal = amt + rng.choice([120, 450, 900, 1850, 3200, 5400])
        body = rng.choice(wallet_templates).format(
            amt=amt, bal=bal, wallet=rng.choice(wallets),
            fee=rng.choice([100, 150, 200, 300, 500]),
            name=rng.choice(all_names), city=rng.choice(cities),
            phone=rand_eg_phone(rng), phone2=rand_eg_phone(rng),
            url=rand_phish_url(rng),
        )
        if rng.random() < 0.38:
            body = inject_realistic_arabic_noise(body, rng)
        rows.append({"sender": rand_eg_phone(rng), "body": body, "label": 1, "category": "wallet_fraud", "source": "egyptian_corpus"})

    # ==================================================================
    # 4. SCAM: phishing_delivery (7,500 Delivery + Traffic + Electricity + Gov Grants + Tamween)
    # ==================================================================
    carriers = ["البريد المصري", "أرامكس", "بوسطة", "DHL مصر", "فيديكس", "شركة الشحن السريع", "شركة أمان للشحن"]
    delivery_templates = [
        "{carrier}: شحنتك رقم EG{code} معلقة بسبب عنوان غير مكتمل في {city}. حدث العنوان الآن عبر {url} وادفع {fee} جنيه رسوم",
        "إشعار من {carrier}: تعذر تسليم طردك اليوم. لتحديد موعد جديد وسداد رسوم الجمارك {fee} جنيه اضغط {url}",
        "البريد المصري: لديك طرد قيد الانتظار سيتم إرجاعه خلال 12 ساعة. أكد عنوانك وبيانات البطاقة على {url}",
        "إدارة المرور: عليك مخالفة مرورية بقيمة {fee} جنيه، لتجنب الغرامة الإضافية ادفع فوراً عبر الرابط {url}",
        "{carrier}: شحنتك وصلت المخزن ومطلوب دفع {fee} جنيه رسوم تخليص جمركي بالفيزا من هنا {url}",
        "تنبيه {carrier}: لم يتم العثور على عنوانك، يرجى إدخال العنوان ورقم الكارت البنكي على {url} لإعادة الشحن",
        "شركة الكهرباء: سيتم فصل العداد خلال ساعات لعدم السداد، ادفع الفاتورة المتأخرة {fee} جنيه عبر {url}",
        "وزارة التضامن الاجتماعي: تم قبولك في منحة العمالة غير المنتظمة بقيمة {grant} جنيه! سجل الرقم القومي وبيانات الفيزا على {url}",
        "منحة رئاسية عاجلة {grant} جنيه لكل مواطن! للتسجيل والاستلام الفوري ادخل على الرابط {url} أو تواصل {phone}",
        "تكافل وكرامة: تم صرف دفعة جديدة {grant} جنيه على رقمك، لتفعيل الصرف سجل بيانات بطاقتك هنا {url}",
        "وزارة التموين: سيتم إيقاف بطاقة التموين الخاصة بك لعدم تحديث رقم الموبايل، حدث بياناتك فوراً على {url}",
        "شركة المياه والغاز: إنذار أخير بسداد متأخرات {fee} جنيه خلال 24 ساعة عبر {url} لتفادي الغرامة",
        "مصلحة الضرائب: يوجد مستحقات ضريبية متأخرة بقيمة {fee} جنيه، سدد الآن عبر {url} لتجنب الحجز الإداري",
    ]
    for _ in range(7500):
        sender = rng.choice([rand_eg_phone(rng), "EG-POST", "DELIVERY", "TRACK-EG", "GOV-GRANT", "TRAFFIC-EG", "TAMWEEN"])
        body = rng.choice(delivery_templates).format(
            carrier=rng.choice(carriers),
            city=rng.choice(cities),
            code=rng.randint(10000, 999999),
            fee=rng.choice([15, 25, 35, 50, 85, 150, 300, 450, 600]),
            grant=rng.choice([1000, 1500, 2000, 3000, 5000]),
            url=rand_phish_url(rng),
            phone=rand_eg_phone(rng),
        )
        if rng.random() < 0.32:
            body = inject_realistic_arabic_noise(body, rng)
        rows.append({"sender": sender, "body": body, "label": 1, "category": "phishing_delivery", "source": "egyptian_corpus"})

    # ==================================================================
    # 5. SCAM: fake_job_investment (6,500 Fake Jobs + Crypto + Fake Travel Visas)
    # ==================================================================
    job_templates = [
        "فرصة عمل من المنزل بدخل يومي من {low} إلى {high} جنيه! فقط لايكات على تيك توك ويوتيوب. تواصل واتساب {phone} أو {url}",
        "مطلوب موظفين أونلاين فوراً بدون خبرة، الراتب {high} جنيه أسبوعياً! سجل دلوقتي من هنا {url}",
        "استثمر {inv} جنيه واحصل على ربح مضمون {high} جنيه خلال 48 ساعة! تواصل على {phone} أو ادخل {url}",
        "شغل جزئي من الموبايل ساعة واحدة في اليوم بربح فوري {low} جنيه يومياً على فودافون كاش. للتفاصيل {url}",
        "مبروك تم قبولك في وظيفة العمل عن بعد براتب {high} جنيه! لتفعيل حسابك تواصل واتساب فوراً {phone}",
        "منصة تداول كريبتو مضمونة 100%: ضاعف فلوسك في أسبوع وحقق أرباح يومية بالدولار! سجل الآن {url}",
        "محتاجين شباب وبنات من {city} لشغل داتا إنتري من البيت بمرتب {high} جنيه، ابعت كلمة تم على {phone} وادفع رسوم تسجيل {fee} جنيه",
        "اربح {low} جنيه كل يوم من مشاهدة إعلانات وفيديوهات! السحب فوري على إنستاباي وفودافون كاش، اشترك هنا {url}",
        "مطلوب وكلاء تسويق لشركة عالمية براتب {high} دولار شهرياً بدون مقابلة! سجل عبر {url} أو واتساب {phone}",
        "تأشيرة عمل وسفر مضمونة للإمارات والسعودية وأوروبا خلال 10 أيام! احجز الآن بدفع {fee} جنيه جدية حجز على {phone} أو {url}",
        "عاجل: شركة عالمية توظف من المنزل بمرتب {high} جنيه شهرياً باليوميات! للتقديم اضغط {url}",
    ]
    for _ in range(6500):
        sender = rng.choice([rand_eg_phone(rng), "HR-JOBS", "WORK-EG", "CRYPTO-VIP", "CASH-WORK", "VISA-PRO"])
        body = rng.choice(job_templates).format(
            low=rng.choice([800, 1200, 1500, 2000, 2500]),
            high=rng.choice([3000, 5000, 8000, 15000, 25000, 40000]),
            inv=rng.choice([500, 1000, 2000, 3000, 5000]),
            fee=rng.choice([100, 150, 200, 250, 500]),
            city=rng.choice(cities),
            phone=rand_eg_phone(rng),
            url=rand_phish_url(rng),
        )
        if rng.random() < 0.30:
            body = inject_realistic_arabic_noise(body, rng)
        rows.append({"sender": sender, "body": body, "label": 1, "category": "fake_job_investment", "source": "egyptian_corpus"})

    # ==================================================================
    # 6. SAFE: personal_chat (9,500 Rich Egyptian & Arabic Everyday Conversations)
    # ==================================================================
    subjects = ["الذكاء الاصطناعي", "الـ NLP", "الرياضة", "البرمجة", "الشبكات", "قواعد البيانات", "الإنجليزي", "المشروع"]
    foods = ["كشري", "شاورما", "بيتزا", "كباب وكفتة", "فول وطعمية", "سمك", "برجر", "فطير"]
    personal_templates = [
        "ازيك يا {name} عامل ايه؟ هنتقابل في {place} {time}؟",
        "كلمني لما تفضى يا {name} عايزك في موضوع مهم بخصوص {subj}",
        "يا {name} انت فين؟ أنا مستنيك قدام {place} في {city}",
        "نسيت أجيب اللابتوب معايا في {place}، ممكن تجيبهولي {time}؟",
        "مساء الفل يا {name}، محاضرة {subj} بتاعة بكرة اتلغت ولا لسه في معادها؟",
        "جبت العيش والجبنة وانت راجع على {place} ولا لسه يا {name}؟",
        "وصلت {city} بالسلامة الحمد لله، هكلمك {time} لما أرتاح شوية",
        "معلش الموبايل فصل شحن ومقدرتش أرد عليك يا {name}، هرن عليك دلوقتي",
        "يا {name} ابعتلي السلايدات بتاعة مادة {subj} لو خلصت مذاكرة",
        "كل سنة وانت طيب يا {name} وعقبال مليون سنة سعادة ونجاح",
        "تمام يا صاحبي اتفقنا، هشوفك {time} في {place} ناكل {food}",
        "ماما بتقولك الغدا جاهز يا {name} متتأخرش بره في {city}",
        "فينك يا عم مختفي بقالك {days} أيام، طمني عليك يا {name}",
        "الدكتور قال تسليم مشروع {subj} يوم {day} الساعة {hr} بالليل",
        "أنا في الطريق خلاص قدامي {mins} دقايق وأوصل {place} في {city}",
        "يا {name} افتكر تجيب الشاحن معاك وانت جاي {place} {time}",
        "حمد لله على السلامة يا {name}، نورت {city} والله، يلا نتجمع {time}",
        "ممكن تقولي عنوان الدكتور في {city} عشان معاد الكشف {time}؟",
        "رمضان كريم عليك وعلى الأسرة كلها يا {name} ربنا يعيده عليكم بالخير",
        "عيد سعيد يا {name} كل عام وأنتم بخير وسعادة",
        "يا {name} خلصت التاسك بتاع {subj} ولا لسه محتاج مساعدة فيه؟",
        "معلش يا {name} مش هقدر أجي {place} النهاردة عشان تعبان شوية، نتقابل يوم {day}",
        "اتفرجت على الماتش إمبارح يا {name}؟ الجون التاني كان عالمي الصراحة",
        "صباح الخير يا {name}، متنساش الاجتماع بتاع الفريق {time} في {place}",
    ]
    for _ in range(9500):
        sender = rng.choice([rand_eg_phone(rng), rng.choice(all_names)])
        body = rng.choice(personal_templates).format(
            name=rng.choice(all_names),
            place=rng.choice(places),
            city=rng.choice(cities),
            time=rng.choice(times),
            subj=rng.choice(subjects),
            food=rng.choice(foods),
            days=rng.choice([2, 3, 4, 5]),
            day=rng.choice(["السبت", "الأحد", "الاتنين", "التلات", "الأربع", "الخميس"]),
            hr=rng.randint(6, 11),
            mins=rng.choice([5, 10, 15, 20, 25, 30]),
        )
        rows.append({"sender": sender, "body": body, "label": 0, "category": "safe_personal", "source": "egyptian_corpus"})

    # ==================================================================
    # 7. SAFE: hard_ham (8,000 Tricky Safe Arabic/Egyptian Messages!)
    # ==================================================================
    hard_ham_templates = [
        "ألف مبروك يا {name} على النجاح والتخرج، ربنا يوفقك دايماً في {city}",
        "مبروك يا صاحبي كسبنا الماتش إمبارح في {place} كان جامد جداً",
        "مبروك الخطوبة يا {name} عقبال الفرح الكبير إن شاء الله",
        "لو سمحت يا {name} ابعتلي {amt} جنيه فودافون كاش لما تروح عشان نسيت المحفظة",
        "ممكن تحولي {amt} جنيه على إنستاباي حق {food} بتاع إمبارح يا {name}؟",
        "هحولك الـ {amt} جنيه بتوع مشروع {subj} بكرة الصبح على محفظتك يا {name}",
        "ابعتلي رقمك يا {name} عشان أضيفك على جروب الدفعة بتاع {subj}",
        "ده لينك محاضرة {subj} على جوجل كولاب: https://colab.research.google.com/drive/1abc{num}",
        "ادخل على موقع الجامعة الرسمي https://gu.edu.eg/portal عشان تشوف جدول امتحانات {subj}",
        "مبروك العربية الجديدة يا {name} ربنا يديك خيرها ويكفيك شرها",
        "أنا رايح البنك الأهلي في {city} بكرة أعمل تحديث بيانات في الفرع بنفسي، تيجي معايا يا {name}؟",
        "معلش نسيت رقم الكارت بتاع المترو في البيت، استناني عند بوابة {place}",
        "الشحنة اللي طلبتها من أمازون وصلت البريد في {city} وهروح أستلمها {time}",
        "الحمد لله كسبت في المسابقة بتاعة {subj} في الجامعة وأخدت شهادة تقدير!",
        "يا {name} خلي بالك جالي رسالة نصب بتقول مبروك كسبت جائزة، متردش على الأرقام دي أبداً",
        "دفعت فاتورة الكهرباء {amt} جنيه من فوري وخلاص الموضوع خلص يا {name}",
        "راتب الشهر نزل في بنك مصر النهاردة، يلا نخرج ناكل {food} في {place}",
        "كود المادة بتاعة {subj} هو AIE241 مش AIE301 يا {name}",
        "سعر الكتاب {amt} جنيه في المكتبة اللي جنب {place} في {city}",
        "كلمني على رقمي التاني {phone} عشان الشبكة وحشة هنا في {city}",
        "مبروك يا {name} على الشغل الجديد في {city}، ربنا يباركلك في المرتب",
        "شفت الفيديو بتاع الشرح على يوتيوب https://youtube.com/watch?v=nlp{num} ؟ مفيد جداً",
        "يا {name} حولتلك الفلوس اللي عليا ({amt} جنيه) على إنستاباي، شوفها وصلت ولا لسه",
        "المندوب بتاع بوسطة كلمني وقال هيوصل الشحنة عند {place} {time}",
        "الدكتور نزل نتيجة الميدترم بتاع {subj} ألف مبروك يا {name} جبت امتياز!",
    ]
    for _ in range(8000):
        sender = rng.choice([rand_eg_phone(rng), rng.choice(all_names)])
        body = rng.choice(hard_ham_templates).format(
            name=rng.choice(all_names),
            amt=rng.choice([35, 50, 75, 100, 150, 200, 300, 450, 600, 800, 1200]),
            num=rng.randint(100, 99999),
            place=rng.choice(places),
            city=rng.choice(cities),
            time=rng.choice(times),
            subj=rng.choice(subjects),
            food=rng.choice(foods),
            phone=rand_eg_phone(rng),
        )
        rows.append({"sender": sender, "body": body, "label": 0, "category": "safe_hard_ham", "source": "egyptian_corpus"})

    # ==================================================================
    # 8. SAFE: official_otp (5,000 Official OTP Messages AR + EN)
    # ==================================================================
    otp_senders = ["NBE", "CIB", "BanqueMisr", "InstaPay", "Vodafone", "Orange", "WE", "Google", "WhatsApp", "Fawry", "ValU", "Noon", "Amazon", "QNB"]
    otp_templates = [
        "رمز التحقق الخاص بك هو {otp}. صالح لمدة {mins} دقائق. لا تشاركه مع أي شخص. {org}",
        "كود التفعيل الخاص بـ {org}: {otp}. برجاء عدم مشاركة هذا الكود مع أحد.",
        "Your {org} verification code is {otp}. Valid for {mins} minutes. Do not share it with anyone.",
        "استخدم الكود {otp} لتأكيد عملية الدخول لحسابك في {org}.",
        "OTP for your {org} transaction is {otp}. Never share your OTP with anyone.",
        "{org}: رمز الأمان لمرة واحدة هو {otp} لتأكيد معاملتك.",
        "كود تأكيد عملية الدفع على {org} هو {otp}. لا تعطِ هذا الرمز لأي موظف.",
        "كود التحقق لمرة واحدة من {org} هو {otp} لإتمام العملية بنجاح.",
    ]
    for _ in range(5000):
        org = rng.choice(otp_senders)
        body = rng.choice(otp_templates).format(
            org=org, otp=rng.randint(100000, 999999), mins=rng.choice([2, 3, 5, 10])
        )
        rows.append({"sender": org, "body": body, "label": 0, "category": "safe_otp", "source": "egyptian_corpus"})

    # ==================================================================
    # 9. SAFE: official_notification (5,000 Official Bank/Telecom/Delivery Alerts)
    # ==================================================================
    official_templates = [
        ("CIB", "تم خصم مبلغ {amt}.00 جنيه من بطاقتك المنتهية بـ {last4} لدى {merchant} في {city}. الرصيد المتاح {bal} جنيه."),
        ("NBE", "البنك الأهلي المصري: تم إيداع مبلغ {amt} جنيه في حسابك بتاريخ {day}/{mon}/2026. رصيدك {bal} جنيه."),
        ("BanqueMisr", "بنك مصر: تمت عملية شراء بمبلغ {amt} جنيه بنجاح باستخدام بطاقتك رقم ****{last4} لدى {merchant}."),
        ("Vodafone", "تم تجديد باقة فليكس {pkg} بنجاح. استمتع بدقائقك وميجابايتس طول الشهر. رصيدك {bal} قرش."),
        ("Orange", "تم شحن رصيدك بمبلغ {amt} جنيه بنجاح. رصيدك الحالي {bal} جنيه."),
        ("WE", "عميلنا العزيز تم سداد فاتورة الإنترنت الأرضي بقيمة {amt} جنيه بنجاح رقم مرجعي {code}. شكراً لاستخدامك WE."),
        ("Bosta", "مندوب بوسطة في طريقه إليك اليوم لتسليم طلبك رقم #{code} في {city}. يمكنك الدفع عند الاستلام."),
        ("Talabat", "طلبك #{code} من {merchant} تم تأكيده وجاري تحضيره الآن. وقت التوصيل المتوقع {mins} دقيقة."),
        ("InstaPay", "تم تنفيذ تحويل بقيمة {amt} جنيه بنجاح عبر شبكة المدفوعات اللحظية InstaPay رقم مرجعي {code}."),
        ("Fawry", "تم سداد فاتورة المرافق بقيمة {amt} جنيه بنجاح. الرقم المرجعي {code}."),
        ("Amazon", "تم شحن طلبك #{code} من أمازون مصر وسيصلك خلال 48 ساعة في {city}."),
        ("ValU", "عميل فاليو العزيز تم سداد قسطك الشهري بقيمة {amt} جنيه بنجاح رقم العملية {code}."),
    ]
    merchants = ["كارفور", "كازيون", "أمازون مصر", "نون", "ماكدونالدز", "صيدلية العزبي", "طلبات", "سبينيس", "أولاد رجب", "فتح الله", "هايبر وان", "أيكيا"]
    for _ in range(5000):
        sender, tmpl = rng.choice(official_templates)
        body = tmpl.format(
            amt=rng.choice([45, 75, 120, 250, 350, 600, 1200, 2500, 4800, 6200]),
            last4=rng.randint(1000, 9999),
            merchant=rng.choice(merchants),
            bal=rng.randint(800, 35000),
            day=rng.randint(1, 28),
            mon=rng.randint(1, 12),
            pkg=rng.choice([45, 70, 100, 150, 200, 300]),
            code=rng.randint(100000, 9999999),
            city=rng.choice(cities),
            mins=rng.choice([20, 25, 30, 35, 45]),
        )
        rows.append({"sender": sender, "body": body, "label": 0, "category": "safe_official", "source": "egyptian_corpus"})

    return pd.DataFrame(rows)


def build_dataset(output_path: Path) -> pd.DataFrame:
    rng = random.Random(SEED)
    eg_df = generate_massive_arabic_corpus(rng)

    public_path = output_path.parent / "public_real_datasets.csv"
    if public_path.exists():
        pub_df = pd.read_csv(public_path)
        print(f"Merging {len(pub_df):,} real public Arabic/Bilingual messages with {len(eg_df):,} Egyptian/Arabic SMS messages...")
        full = pd.concat([eg_df, pub_df], ignore_index=True)
    else:
        print("Public datasets file not found; using Egyptian corpus only.")
        full = eg_df

    full["body"] = full["body"].astype(str).str.strip()
    full["sender"] = full["sender"].fillna("").astype(str).str.strip()
    full = full[full["body"].str.len() >= 6]
    full = full.drop_duplicates(subset=["body"]).sample(frac=1.0, random_state=SEED).reset_index(drop=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    full.to_csv(output_path, index=False, encoding="utf-8-sig")
    return full


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "egyptian_sms_dataset.csv"
    dataset = build_dataset(out)
    print(f"\nSaved MASSIVE Arabic+Egyptian dataset to: {out}")
    print(f"Total unique messages: {len(dataset):,}")
    print("\nSource breakdown:")
    print(dataset["source"].value_counts())
    print("\nLabel distribution (1=SCAM/SPAM, 0=SAFE):")
    print(dataset["label"].value_counts())
    print("\nCategory breakdown:")
    print(dataset["category"].value_counts())
