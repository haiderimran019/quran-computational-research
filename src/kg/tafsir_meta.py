"""Who wrote each tafsir, when, in which tradition and by which main method.

Tags were written from standard reference knowledge before any analysis and need a scholar's review.
Method is the *dominant* one; most works mix several.
  mathur = by transmitted reports      ray = by reasoned opinion       linguistic = grammar and words
  sufi = spiritual allusion            legal = rulings                 modern = modern reformist/literary
  gloss = short word explanations
Columns: text that identifies the book | id | author | death AH | tradition | method
"""
WORKS = """
مجاهد بن جبر|mujahid|Mujahid b. Jabr|104|sunni|mathur
زيد بن علي|zayd|Zayd b. Ali (attributed)|120|zaydi|gloss
مقاتل بن سليمان|muqatil|Muqatil b. Sulayman|150|sunni|mathur
سفيان الثوري|thawri|Sufyan al-Thawri|161|sunni|mathur
الصنعاني|sanani|Abd al-Razzaq al-Sanani|211|sunni|mathur
الهواري|hawwari|Hud al-Huwwari|280|ibadi|mathur
التستري|tustari|Sahl al-Tustari|283|sunni|sufi
الحبري|hibari|al-Hibari|286|shii|mathur
فرات الكوفي|furat|Furat al-Kufi|300|shii|mathur
النسائي|nasai|al-Nasai|303|sunni|mathur
الطبري (ت|tabari|al-Tabari|310|sunni|mathur
القمي (ت|qummi|Ali b. Ibrahim al-Qummi|329|shii|mathur
السجستاني|sijistani|Abu Bakr al-Sijistani|330|sunni|gloss
الماتريدي|maturidi|al-Maturidi|333|sunni|ray
الطبراني|tabarani|al-Tabarani (attributed)|360|sunni|mathur
السمرقندي|samarqandi|al-Samarqandi|375|sunni|mathur
ابن أبي زمنين|zamanin|Ibn Abi Zamanin|399|sunni|mathur
السلمي|sulami|al-Sulami|412|sunni|sufi
الثعلبي|thalabi|al-Thalabi|427|sunni|mathur
مكي بن أبي|makki|Makki b. Abi Talib|437|sunni|mathur
الماوردي|mawardi|al-Mawardi|450|sunni|ray
الطوسي|tusi|al-Tusi|460|shii|ray
القشيري|qushayri|al-Qushayri|465|sunni|sufi
الواحدي|wahidi|al-Wahidi (al-Wajiz)|468|sunni|gloss
البغوي|baghawi|al-Baghawi|516|sunni|mathur
الزمخشري|zamakhshari|al-Zamakhshari|538|mutazili|linguistic
ابن عطية|ibn_atiyya|Ibn Atiyya|546|sunni|ray
الطبرسي|tabarsi|al-Tabarsi|548|shii|ray
زاد المسير|ibn_jawzi|Ibn al-Jawzi|597|sunni|mathur
تذكرة الاريب|ibn_jawzi_gharib|Ibn al-Jawzi (Tadhkira)|597|sunni|gloss
الرازي (ت|razi|Fakhr al-Din al-Razi|606|sunni|ray
البقلي|baqli|Ruzbihan al-Baqli|606|sunni|sufi
التأويلات النجمية|kubra|Najm al-Din Kubra|618|sunni|sufi
ابن عربي|kashani|al-Kashani (printed as Ibn Arabi)|736|sunni|sufi
ابن عبد السلام|ibn_abdsalam|al-Izz b. Abd al-Salam|660|sunni|ray
الرسعني|rasani|al-Rasani|661|sunni|mathur
القرطبي|qurtubi|al-Qurtubi|671|sunni|legal
البيضاوي|baydawi|al-Baydawi|685|sunni|ray
النسفي|nasafi|al-Nasafi|710|sunni|ray
الجيلاني|jilani|al-Jilani (attributed)|713|sunni|sufi
الخازن|khazin|al-Khazin|725|sunni|mathur
النيسابوري|nisaburi|al-Nisaburi|728|sunni|ray
ابن جزي|ibn_juzayy|Ibn Juzayy|741|sunni|ray
البحر المحيط|abu_hayyan|Abu Hayyan|754|sunni|linguistic
النهر الماد|abu_hayyan_nahr|Abu Hayyan (al-Nahr)|754|sunni|linguistic
السمين|samin|al-Samin al-Halabi|756|sunni|linguistic
القرآن العظيم/ ابن كثير|ibn_kathir|Ibn Kathir|774|sunni|mathur
ابن عرفة|ibn_arafa|Ibn Arafa|803|sunni|ray
الفيروز|firuzabadi|al-Firuzabadi (Tanwir al-miqbas)|817|sunni|mathur
الأعقم|aqam|al-Aqam|850|zaydi|ray
المحلي و السيوطي|jalalayn|al-Mahalli and al-Suyuti|864|sunni|gloss
الثعالبي|thaalibi|al-Thaalibi|875|sunni|mathur
ابن عادل|ibn_adil|Ibn Adil|880|sunni|ray
البقاعي|biqai|al-Biqai|885|sunni|ray
الدر المنثور|suyuti|al-Suyuti|911|sunni|mathur
الكازروني|kazaruni|al-Kazaruni|923|sunni|ray
ابو السعود|abu_suud|Abu al-Suud|951|sunni|ray
صدر المتألهين|sadra|Mulla Sadra|1050|shii|ray
الفيض|fayd|al-Fayd al-Kashani|1090|shii|mathur
البحراني|bahrani|al-Bahrani|1107|shii|mathur
اسماعيل حقي|haqqi|Ismail Haqqi|1127|sunni|sufi
ابن عجيبة|ibn_ajiba|Ibn Ajiba|1224|sunni|sufi
الصاوي|sawi|al-Sawi|1241|sunni|ray
الشوكاني|shawkani|al-Shawkani|1250|sunni|ray
الالوسي|alusi|al-Alusi|1270|sunni|ray
الجنابذي|janabidhi|al-Janabidhi|1327|shii|sufi
تيسير التفسير/ اطفيش|atfayyish_taysir|Atfayyish (Taysir)|1332|ibadi|ray
هميان الزاد|atfayyish|Atfayyish (Himyan)|1332|ibadi|ray
القاسمي|qasimi|al-Qasimi|1332|sunni|modern
المنار|manar|Rashid Rida (al-Manar)|1354|sunni|modern
السعدي|saadi|al-Saadi|1376|sunni|modern
الشنقيطي|shinqiti|al-Shinqiti|1393|sunni|legal
ابن عاشور|ibn_ashur|Ibn Ashur|1393|sunni|linguistic
الطبطبائي|tabatabai|al-Tabatabai|1402|shii|modern
القطان|qattan|al-Qattan|1404|sunni|modern
المنتخب|muntakhab|Azhar committee (al-Muntakhab)|1381|sunni|modern
الشعراوي|sharawi|al-Sharawi|1419|sunni|modern
طنطاوي (ت 1431|wasit|Sayyid Tantawi (al-Wasit)|1431|sunni|modern
أسعد حومد|hawmad|Asad Hawmad|1432|sunni|modern
أبو بكر الجزائري|jazairi|Abu Bakr al-Jazairi|1439|sunni|modern
صفوة التفاسير|sabuni|al-Sabuni (Safwa)|1442|sunni|modern
آيات الأحكام|sabuni_ahkam|al-Sabuni (Ahkam)|1442|sunni|legal
مختصر تفسير ابن كثير|sabuni_ibnkathir|al-Sabuni (abridged Ibn Kathir)|1442|sunni|mathur
جواهر التفسير|khalili|al-Khalili|1447|ibadi|modern
"""


def works() -> list[dict]:
    out = []
    for line in WORKS.strip().splitlines():
        key, wid, author, death, tradition, method = line.split("|")
        death = int(death)
        out.append({"match": key, "work": wid, "author": author, "death_ah": death,
                    "death_ce": round(death * 0.970229 + 621.57), "century_ah": (death - 1) // 100 + 1,
                    "tradition": tradition, "method": method})
    return out
