# Replies of the customer service bot (order status, complaints, business hours...).
import re

ORDERS = {"1001": "قيد التجهيز", "1002": "خرج للتوصيل ويصلك اليوم", "1003": "تم التسليم"}

WELCOME = ("أهلًا بك في خدمة الزبائن! بقدر أساعدك في:\n"
           "• حالة الطلب: اكتب رقم طلبك (مثال: 1002)\n• الشكاوى\n• ساعات الدوام\n• الإرجاع والتبديل\n• التوصيل والدفع")
FALLBACK = "ما فهمت طلبك. اكتب /start لعرض الخدمات، أو اكتب رقم طلبك."

RULES = [
    (r"شكوى|شكوه|اشتكي|مشكله|سيء|سيئه|خربان|مكسور|complain", "نعتذر عن ذلك. اكتب تفاصيل المشكلة مع رقم الطلب في رسالة واحدة تبدأ بكلمة: تفاصيل"),
    (r"^تفاصيل", "وصلتنا شكواك، وسيتواصل معك موظف خدمة الزبائن خلال 24 ساعة."),
    (r"ارجاع|ارجع|استرجاع|تبديل|استبدال|refund|return", "يمكن الإرجاع أو التبديل خلال 14 يومًا من الاستلام، بحالة المنتج الأصلية ومع الفاتورة."),
    (r"دوام|ساعات|تفتح|مفتوح|hours|open", "دوامنا من السبت إلى الخميس، من 9 صباحًا حتى 6 مساءً. الجمعة عطلة."),
    (r"دفع|فيزا|كاش|بطاقه|payment|pay", "الدفع عند الاستلام أو ببطاقة فيزا/ماستركارد."),
    (r"طلبي|الطلب|شحنه|تتبع|order|track", "اكتب رقم الطلب المكوّن من 4 أرقام، مثل: 1002"),
    (r"توصيل|توصل|شحن|delivery|shipping", "التوصيل خلال 2 إلى 4 أيام عمل، وكلفته 20 شيكل."),
    (r"شكرا|يسلمو|يعطيك|thank", "أهلًا وسهلًا، بالخدمة دائمًا!"),
    (r"السلامه|باي|\bbye\b", "مع السلامة!"),
    (r"مرحبا|اهلا|السلام|صباح|مساء|\bhi\b|\bhello\b", WELCOME),
]


def normalize(text):
    text = text.strip().lower().translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    text = re.sub(r"[\u064B-\u0652\u0640]", "", text)
    return re.sub(r"[أإآ]", "ا", text).replace("ة", "ه")


def respond(message):
    text = normalize(message)
    if not text.startswith("تفاصيل"):
        number = re.search(r"\b\d{4}\b", text)
        if number:
            status = ORDERS.get(number.group())
            return f"طلبك رقم {number.group()}: {status}." if status else f"لا يوجد طلب بالرقم {number.group()}. تأكد من الرقم."
    else:
        return RULES[1][1]
    for pattern, reply in RULES:
        if re.search(pattern, text):
            return reply
    return FALLBACK
