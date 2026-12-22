"""What each page's video guide says and does. One entry per line: (Hindi, English, action).

The action runs while the line is spoken. `p` is the Player from record.py: p.show() circles
something, p.tap() presses it, p.type() writes, p.w(hi, en) picks the word for the language.
"""
from datetime import date, timedelta

SOWN = (date.today() - timedelta(days=16)).isoformat()
SEEN = (date.today() - timedelta(days=8)).isoformat()

TITLES = {
    "today": ("आज", "Today"), "weather": ("मौसम", "Weather"), "crops": ("मेरी फसलें", "My crops"),
    "guide": ("फसल गाइड", "Crop guide"), "recommendations": ("कौन सी फसल", "Which crop"),
    "inventory": ("मेरा भंडार", "My stock"), "assistant": ("किसान AI", "Kisaan AI"),
    "issues": ("समस्या बताएँ", "Report a problem"), "schemes": ("सरकारी योजनाएँ", "Government schemes"),
    "forum": ("किसान चौपाल", "Community Forum"), "profile": ("मेरी प्रोफ़ाइल", "My profile"),
    "settings": ("सेटिंग्स", "Settings"),
}


def crop_form(p):
    p.tap(p.role("radio", p.w("गेहूँ", "Wheat")))


def sow_date(p):
    p.tap(p.role("button", p.w("दूसरा दिन", "Other day")))
    p.fill(p.f.locator('[role=dialog] input[type=date]'), SOWN)


def crop_size(p):
    p.tap(p.role("button", p.w("1 एकड़", "1 acre"), exact=True))
    p.show(p.f.get_by_label(p.w("किस्म", "Variety")))


def stage_photo(p):
    d = p.f.locator('[role=dialog]')
    p.fill(d.locator("input[type=date]"), SEEN)
    p.show(d.get_by_text(p.w("फ़ोटो लें या चुनें", "Take or choose a photo")))
    d.locator("input[type=file]").set_input_files(p.photo("young-wheat.jpg"))
    p.show(d.locator("img"))


def report_details(p):
    p.type(p.f.locator("textarea").first, p.w("5 दिन से पत्तियों पर नारंगी धब्बे, आधे खेत में।", "Orange spots on the leaves for 5 days, in half the field."))


def report_photo(p):
    p.show(p.role("button", p.w("फ़ोटो जोड़ें", "Add photos")))
    p.f.locator("input[type=file]").set_input_files(p.photo("leaf-rust.jpg"))
    p.clear()
    p.pause(500)
    p.show(p.f.locator('img[alt="leaf-rust.jpg"]'))


def choose_crop(p):
    box = p.f.get_by_role("combobox", name=p.w("फसल", "Crop")).first
    p.type(box, p.w("गेहूँ", "Wheat"))
    p.f.get_by_role("option", name=p.w("गेहूँ", "Wheat")).first.click()


def stock_form(p):
    d = p.f.locator('[role=dialog]')
    p.type(d.locator("input[name=productName]"), p.w("गेहूँ", "Wheat"))
    p.type(d.locator("input[name=variety]"), "HD-2967")


def stock_numbers(p):
    d = p.f.locator('[role=dialog]')
    p.type(d.locator("input[name=quantity]"), "12")
    p.type(d.locator("input[name=price]"), "2400")


def ask(p, hi, en):
    p.type(p.f.locator("form textarea").first, p.w(hi, en))
    p.tap(p.role("button", p.w("भेजें", "Send"), exact=True))


def edit_farm(p):
    p.type(p.f.get_by_label(p.w("किसान आईडी", "Farmer ID")).first, "20123456789")


def edit_crops(p):
    box = p.f.get_by_role("combobox", name=p.w("आपकी फसलें", "Crops you grow"))
    p.type(box, "Wheat")
    box.press("Enter")


def text_size(p):
    p.tap(p.role("button", p.w("बड़े अक्षर", "Large text"), exact=True))
    p.pause(900)
    p.tap(p.role("button", p.w("सामान्य अक्षर", "Normal text"), exact=True))


def theme(p):
    p.tap(p.role("button", p.w("डार्क", "Dark"), exact=True))
    p.pause(900)
    p.tap(p.role("button", p.w("हल्की", "Light"), exact=True))


PAGES = {
    "today": [
        ("नमस्ते! यह आज वाला पेज है। ऐप खोलते ही यही दिखता है, और खेती का हर काम यहीं से शुरू होता है।",
         "Hello! This is the Today page. It opens first, and every farm job starts from here.", None),
        ("सबसे ऊपर आपके ज़िले का मौसम है: तापमान, बारिश की संभावना और नमी।",
         "At the top is the weather in your district: temperature, chance of rain and humidity.",
         lambda p: p.show(p.role("button", p.w("पूरा मौसम", "Full forecast")))),
        ("उसी में आज की सलाह है, जैसे छिड़काव कब करें। पूरा मौसम देखने के लिए इसे दबाएँ।",
         "It also gives today's advice, such as when to spray. Press it to see the full forecast.",
         lambda p: p.show(p.text(p.w("पूरा मौसम", "Full forecast")))),
        ("पढ़ना मुश्किल हो तो स्पीकर का बटन दबाएँ। ऐप बोलकर सुनाएगा।",
         "If reading is hard, press the speaker button. The app reads it aloud.",
         lambda p: p.show(p.listen())),
        ("कोई भी सवाल हो तो यहाँ किसान AI से पूछें। लिखकर या बोलकर।",
         "For any question, ask Kisaan AI here. You can type or speak.",
         lambda p: p.show(p.role("button", p.w("किसान AI से कुछ भी पूछें", "Ask Kisaan AI anything")))),
        ("बुवाई से पहले देखें कि कौन सी फसल लगाएँ। बोने के बाद उसे मेरी फसलें में दर्ज करें।",
         "Before sowing, check which crop to grow. After sowing, record it in My crops.",
         lambda p: (p.show(p.role("button", p.w("कौन सी फसल लगाएँ", "Which crop to grow"))), p.pause(1500),
                    p.show(p.role("button", p.w("मेरी फसलें", "My crops"))))),
        ("कीट या रोग दिखे तो समस्या बताएँ। पैसे की मदद के लिए सरकारी योजनाएँ देखें।",
         "If you see pests or disease, report a problem. For money and support, see Government schemes.",
         lambda p: (p.show(p.role("button", p.w("समस्या बताएँ", "Report a problem"))), p.pause(1300),
                    p.show(p.role("button", p.w("सरकारी योजनाएँ", "Government schemes"))))),
        ("बीज, खाद और उपज का हिसाब मेरा भंडार में रखें। चौपाल में दूसरे किसानों से पूछें।",
         "Keep count of seed, fertiliser and produce in My stock. Ask other farmers in the Chaupal.",
         lambda p: (p.show(p.role("button", p.w("मेरा भंडार", "My stock"))), p.pause(1500),
                    p.show(p.role("button", p.w("किसान चौपाल", "Chaupal"))))),
        ("किसी से बात करनी हो तो यहाँ दबाएँ। किसान कॉल सेंटर का फ़ोन मुफ़्त है।",
         "To talk to someone, press here. The Kisan Call Centre is free.",
         lambda p: p.show(p.f.locator('a[href^="tel:"]').first)),
        ("नीचे के पाँच बटन से कहीं भी जाएँ।",
         "Use the five buttons at the bottom to go anywhere.", lambda p: p.show(p.f.locator("nav").last, scroll=False)),
        ("यह वीडियो दोबारा देखना हो तो ऊपर वीडियो का बटन दबाएँ। हर पेज का अपना वीडियो है।",
         "To watch this again, press the video button at the top. Every page has its own video.",
         lambda p: p.show(p.guide())),
    ],
    "weather": [
        ("इस पेज पर आपके खेत के लिए मौसम है। इसे देखकर बुवाई, सिंचाई, छिड़काव और कटाई का दिन चुनें।",
         "This page shows the weather for your farm. Use it to choose the day to sow, water, spray and harvest.", None),
        ("पहले अपना ज़िला चुनें। ऐप इसे याद रखेगा।", "First choose your district. The app will remember it.",
         lambda p: (p.tap(p.f.get_by_role("combobox").first), p.pause(900),
                    p.tap(p.role("option", p.w("रांची", "Ranchi"))))),
        ("यहाँ अभी का तापमान, नमी, हवा और बारिश है। सूर्योदय और सूर्यास्त का समय भी है।",
         "Here is the temperature, humidity, wind and rain right now, with sunrise and sunset times.",
         lambda p: p.show(p.card(p.w("महसूस", "Feels like")))),
        ("यह हिस्सा सबसे काम का है: आपके खेत के लिए इसका मतलब।",
         "This part is the most useful: what the weather means for your farm.",
         lambda p: p.show(p.card(p.w("आपके खेत के लिए इसका मतलब", "What this means for your farm")))),
        ("यह बताता है कि छिड़काव कब करें और कब रुकें। भारी बारिश, गर्मी या पाले की चेतावनी भी यहीं आती है।",
         "It tells you when to spray and when to wait. Warnings for heavy rain, heat or frost also appear here.", None),
        ("सुनें बटन दबाएँ तो पूरी सलाह बोलकर सुनाई देगी।", "Press Listen to hear all the advice read aloud.",
         lambda p: p.show(p.role("button", p.w("सुनें", "Listen"), exact=True).filter(has_text=p.w("सुनें", "Listen")).first)),
        ("अगले सात दिन यहाँ हैं। नीली संख्या बारिश की संभावना है। सूखे दिनों में कटाई और सुखाई करें।",
         "The next seven days are here. The blue number is the chance of rain. Harvest and dry your crop on dry days.",
         lambda p: p.show(p.f.locator(".MuiCard-root ul").first)),
        ("इस चित्र में नीले खंभे बारिश हैं। लाल रेखा दिन की गर्मी और नीली रेखा रात की ठंड है।",
         "In this chart the blue bars are rain. The red line is the day's heat and the blue line is the night's cold.",
         lambda p: p.show(p.f.locator("canvas").first)),
        ("यहाँ अगले अड़तालीस घंटे हैं। खाद डालने से पहले देखें कि बारिश तो नहीं आ रही।",
         "Here are the next forty-eight hours. Before applying fertiliser, check that no rain is coming.",
         lambda p: p.show(p.f.locator("canvas").nth(1))),
        ("रोज़ सुबह एक बार यह पेज देखें, फिर खेत का काम तय करें।",
         "Look at this page once every morning, then plan your field work.", lambda p: p.top()),
    ],
    "crops": [
        ("मेरी फसलें पेज आपकी फसल को बुवाई से कटाई तक सँभालता है। यह बताता है कि अगला काम कब है।",
         "My crops looks after your crop from sowing to harvest. It tells you when the next job is due.", None),
        ("शुरू करने के लिए नई फसल दर्ज करें दबाएँ।", "To begin, press Start tracking a crop.",
         lambda p: p.tap(p.role("button", p.w("नई फसल दर्ज करें", "Start tracking a crop")))),
        ("अपनी फसल की तस्वीर दबाएँ। हम गेहूँ चुनते हैं।", "Press the picture of your crop. We choose wheat.", crop_form),
        ("बताएँ कि बुवाई कब की: आज, कल, या दूसरा दिन चुनकर तारीख भरें।",
         "Say when you sowed: today, yesterday, or choose Other day and enter the date.", sow_date),
        ("खेत कितना बड़ा है, यह चुनें। ज़िला और किस्म भी भर सकते हैं।",
         "Choose how big the field is. You can also add the district and variety.", crop_size),
        ("अब सहेजें दबाएँ।", "Now press Save.", lambda p: p.tap(p.role("button", p.w("सहेजें", "Save"), exact=True))),
        ("फसल का कार्ड बन गया। यह संख्या बुवाई के बाद के दिन हैं।",
         "Your crop card is ready. This number is the days since sowing.",
         lambda p: p.show(p.f.get_by_role("progressbar").locator("xpath=../.."))),
        ("यहाँ अगला काम दिखता है। जब पौधे में यह चरण दिखे, यह चरण दर्ज करें दबाएँ।",
         "The next step shows here. When you see this stage in your plants, press Record this stage.",
         lambda p: p.tap(p.role("button", p.w("यह चरण दर्ज करें", "Record this stage")))),
        ("जिस दिन चरण दिखा वह तारीख चुनें, और अपने खेत की साफ़ फ़ोटो लें।",
         "Choose the date you saw the stage, and take a clear photo of your field.", stage_photo),
        ("सहेजें दबाएँ। ऐप समय और फ़ोटो जाँचता है।", "Press Save. The app checks the timing and the photo.",
         lambda p: (p.tap(p.f.locator("[role=dialog]").get_by_role("button", name=p.w("सहेजें", "Save"))), p.gone("[role=dialog]"))),
        ("चरण दर्ज हो गया। अब अगला काम पहली सिंचाई है, जो गेहूँ में सबसे ज़रूरी है।",
         "The stage is recorded. The next step is the first irrigation, the most important one for wheat.",
         lambda p: p.show(p.f.get_by_text(p.w("अगला काम", "Next step"), exact=True).first.locator("xpath=../.."))),
        ("नीचे कटाई तक के सारे चरण और उनकी तारीखें हैं। देर हो तो ऐप उपाय बताता है।",
         "Below are all the stages up to harvest, with dates. If one is late, the app tells you what to do.",
         lambda p: p.show(p.text(p.w("कल्ले निकलना", "Tillering")))),
        ("गलती हो जाए तो यह चरण हटाएँ से वापस लें।", "If you make a mistake, undo it with Remove this stage.",
         lambda p: p.show(p.role("button", p.w("यह चरण हटाएँ", "Remove this stage")))),
        ("अब तक के चरण दर्ज हों, तो कृषि अधिकारी को भेजें दबाएँ। अधिकारी आपकी फसल देखकर जवाब देंगे।",
         "Once the stages so far are recorded, press Send to agriculture officer. An officer will look at your crop and reply.",
         lambda p: p.tap(p.role("button", p.w("कृषि अधिकारी को भेजें", "Send to agriculture officer")))),
    ],
    "guide": [
        ("फसल गाइड में झारखंड की हर मुख्य फसल की जानकारी है। बीज ख़रीदने से पहले इसे देखें।",
         "The Crop guide covers the main crops of Jharkhand. Look at it before you buy seed.", None),
        ("ऊपर से मौसम चुनें: खरीफ़ यानी बरसात की फसल, और रबी यानी सर्दी की फसल।",
         "Choose the season at the top: Kharif is the rainy season crop, and Rabi is the winter crop.",
         lambda p: (p.show(p.role("button", p.w("खरीफ़", "Kharif"))), p.pause(1500), p.tap(p.role("button", p.w("रबी", "Rabi"))))),
        ("हर फसल का एक कार्ड है। यह गेहूँ का कार्ड है।", "Every crop has a card. This is the card for wheat.",
         lambda p: p.show(p.role("heading", p.w("गेहूँ", "Wheat"))) if p.role("heading", p.w("गेहूँ", "Wheat")).count()
         else p.show(p.text(p.w("गेहूँ", "Wheat")))),
        ("महीनों की इस पट्टी में दिखता है कि कब बोएँ और कब काटें। यह महीना भी दिखता है।",
         "This strip of months shows when to sow and when to harvest. It also marks the current month.",
         lambda p: p.show(p.months())),
        ("यहाँ देखें कि फसल कितने दिन खेत में रहेगी, कितना पानी चाहिए और कौन सी ज़मीन अच्छी है।",
         "See how many days the crop stays in the field, how much water it needs and which land suits it.",
         lambda p: p.show(p.f.get_by_text(p.w("खेत में", "in the field"), exact=True).first.locator("xpath=../../.."))),
        ("इन तस्वीरों में अंकुरण से कटाई तक के चरण हैं, और हर चरण के दिन लिखे हैं।",
         "These pictures show the stages from germination to harvest, with the days for each one.",
         lambda p: p.show(p.f.locator("ol").first)),
        ("पूरी जानकारी दबाएँ। इसमें मिट्टी, बीज की मात्रा, पौधों की दूरी और अच्छी किस्में हैं।",
         "Press Full details for the soil, the seed rate, the spacing and good varieties.",
         lambda p: (p.tap(p.role("button", p.w("पूरी जानकारी", "Full details"))), p.pause(600),
                    p.show(p.text(p.w("किस्में:", "Varieties:"))))),
        ("स्पीकर दबाकर पूरा कार्ड सुन भी सकते हैं।", "You can also press the speaker to hear the whole card.",
         lambda p: p.show(p.listen(1))),
        ("यही फसल बोनी हो या बो दी हो, तो यह फसल दर्ज करें दबाएँ। वह मेरी फसलें में जुड़ जाएगी।",
         "If you have sown this crop, press Track this crop to add it to My crops.",
         lambda p: p.show(p.role("button", p.w("यह फसल दर्ज करें", "Track this crop")))),
    ],
    "recommendations": [
        ("यह पेज बताता है कि आपके खेत में कौन सी फसल सबसे अच्छी रहेगी। बस पाँच सवालों के जवाब दबाएँ।",
         "This page tells you which crop will suit your field best. Just tap the answers to five questions.", None),
        ("पहला सवाल मौसम का है: खरीफ़ या रबी।", "The first question is the season: Kharif or Rabi.",
         lambda p: p.tap(p.role("radio", p.w("रबी", "Rabi")))),
        ("दूसरा, ज़मीन कैसी है: ऊँची टांड़, मध्यम, या नीची दोन।",
         "Second, the type of land: high upland, medium, or low land.",
         lambda p: p.tap(p.role("radio", p.w("मध्यम ज़मीन", "Medium land")))),
        ("तीसरा, पानी कितना है: सिर्फ़ बारिश, एक-दो सिंचाई, या पक्की सिंचाई।",
         "Third, how much water you have: only rain, one or two irrigations, or assured irrigation.",
         lambda p: p.tap(p.role("radio", p.w("1–2 सिंचाई", "1–2 irrigations")))),
        ("चौथा, मिट्टी का pH। यह मृदा स्वास्थ्य कार्ड पर लिखा होता है। नहीं पता तो पता नहीं दबाएँ।",
         "Fourth, the soil pH, which is on your Soil Health Card. If you are not sure, tap Don't know.",
         lambda p: p.tap(p.role("radio", p.w("पता नहीं", "Don't know")))),
        ("आख़िर में बताएँ कि क्या ज़रूरी है: घर का अनाज, नकद कमाई, या मिट्टी सुधारना।",
         "Last, say what matters most: food for the family, cash income, or better soil.",
         lambda p: p.tap(p.role("radio", p.w("नकद आमदनी", "Cash income")))),
        ("सबसे अच्छी फसलें नीचे आ जाती हैं। पहले नंबर वाली सबसे अच्छी है।",
         "The best crops appear below. Number one is the best match.",
         lambda p: p.show(p.f.locator("h6", has_text="1. ").first)),
        ("हर फसल के साथ बुवाई का महीना, कटाई तक के दिन और उसे चुनने का कारण लिखा है।",
         "Each crop shows the sowing month, the days to harvest and the reasons it was chosen.",
         lambda p: p.show(p.f.locator("h6", has_text="1. ").first.locator("xpath=ancestor::*[contains(@class,'MuiCard-root')]"))),
        ("पीला निशान दिखे तो सावधानी रखें, जैसे ज़्यादा पानी की ज़रूरत।",
         "A yellow mark means take care, for example that the crop needs more water.",
         lambda p: p.show(p.f.locator(".MuiChip-colorWarning").first)),
        ("फसल पसंद आए और बो दें, तो यह फसल दर्ज करें दबाएँ।",
         "When you like a crop and have sown it, press Track this crop.",
         lambda p: p.show(p.role("button", p.w("यह फसल दर्ज करें", "Track this crop")))),
    ],
    "inventory": [
        ("मेरा भंडार आपके बीज, खाद, दवा, औज़ार और उपज का हिसाब रखता है।",
         "My stock keeps count of your seed, fertiliser, pesticide, tools and produce.", None),
        ("यहाँ सारे सामान की सूची है, और हर एक की मात्रा और दाम।",
         "Here is the list of everything you have, with the quantity and price of each.",
         lambda p: p.show(p.card(p.w("यूरिया", "Urea")))),
        ("ऊपर कुल भंडार का मूल्य दिखता है।", "The total value of your stock is shown at the top.",
         lambda p: p.show(p.text(p.w("भंडार का मूल्य", "Stock value")))),
        ("नया सामान लिखने के लिए सामान जोड़ें दबाएँ।", "To record something new, press Add item.",
         lambda p: p.tap(p.role("button", p.w("सामान जोड़ें", "Add item")))),
        ("पहले प्रकार चुनें, जैसे उपज, बीज या खाद। फिर नाम और किस्म लिखें।",
         "First choose the type, such as produce, seed or fertiliser. Then write the name and variety.", stock_form),
        ("मात्रा और दाम भरें। इकाई क्विंटल, किलो या लीटर चुन सकते हैं।",
         "Enter the quantity and price. You can choose the unit: quintal, kilo or litre.", stock_numbers),
        ("उपज के लिए कटाई की तारीख, ग्रेड और पैकिंग भी लिख सकते हैं।",
         "For produce you can also add the harvest date, the grade and the packaging.",
         lambda p: p.show(p.f.locator("[role=dialog] input[name=harvestDate]").locator("xpath=.."))),
        ("सहेजें दबाएँ। सामान सूची में जुड़ गया।", "Press Save. The item is added to the list.",
         lambda p: (p.tap(p.role("button", p.w("सहेजें", "Save"), exact=True)), p.gone("[role=dialog]"))),
        ("कुछ बेचें या इस्तेमाल करें, तो पेंसिल दबाकर मात्रा बदलें। लाल बटन से सामान हटता है।",
         "When you sell or use something, press the pencil to change the quantity. The red button deletes the item.",
         lambda p: (p.show(p.role("button", p.w("बदलें", "Edit"), exact=True)), p.pause(1900),
                    p.show(p.role("button", p.w("हटाएँ", "Delete"), exact=True)))),
        ("इन बटनों से सिर्फ़ एक तरह का सामान देखें, जैसे खाद।",
         "Use these buttons to see only one kind of item, such as fertiliser.",
         lambda p: p.tap(p.role("button", p.w("खाद", "Fertiliser"), exact=True))),
        ("बुवाई से पहले देख लें कि बीज और खाद पूरी है या नहीं।",
         "Before sowing, check here that you have enough seed and fertiliser.", None),
    ],
    "assistant": [
        ("किसान AI आपके खेती के सवालों का जवाब देता है, हिंदी में और अंग्रेज़ी में।",
         "Kisaan AI answers your farming questions, in Hindi and in English.", None),
        ("पहले ऊपर अपना ज़िला चुनें, ताकि जवाब आपके इलाके के हों।",
         "First choose your district at the top, so that answers fit your area.",
         lambda p: p.show(p.f.get_by_role("combobox").first, scroll=False)),
        ("तैयार सवालों में से कोई एक दबा सकते हैं।", "You can tap one of these ready questions.",
         lambda p: p.show(p.role("button", p.w("झारखंड में गेहूँ", "When should I sow wheat")))),
        ("या यहाँ अपना सवाल लिखें और भेजें दबाएँ।", "Or write your own question here and press Send.",
         lambda p: ask(p, "मेरे गेहूँ में पहला पानी कब दूँ?", "When should I give my wheat its first water?")),
        ("लिखना मुश्किल हो तो माइक दबाकर बोलें।", "If typing is hard, press the microphone and speak.",
         lambda p: p.show(p.role("button", p.w("बोलकर पूछें", "Speak your question")), scroll=False)),
        ("जवाब आ गया। नीचे स्रोत लिखे हैं, यानी यह जानकारी कहाँ से आई।",
         "Here is the answer. The sources below it show where the information came from.",
         lambda p: p.show(p.f.get_by_text(p.w("स्रोत", "Sources"), exact=True).first.locator("xpath=.."))),
        ("जवाब सुनने के लिए स्पीकर दबाएँ। आगे के सवाल भी एक बार दबाकर पूछ सकते हैं।",
         "Press the speaker to hear the answer. You can also tap a follow-up question.",
         lambda p: (p.show(p.role("button", p.w("सुनें", "Read aloud"), exact=True)), p.pause(1500),
                    p.show(p.text(p.w("आप यह भी पूछ सकते हैं", "You could also ask")).locator("xpath=..")))),
        ("किसान AI काम भी आसान करता है। जैसे कहें: भंडार में यूरिया जोड़ दो।",
         "Kisaan AI can also save you work. For example, ask it to add urea to your stock.",
         lambda p: ask(p, "भंडार में 45 किलो यूरिया जोड़ दो, 6 रुपये किलो", "Add 45 kg urea to my stock at 6 rupees a kg")),
        ("वह फ़ॉर्म भरकर देता है। जाँच लें, फिर पक्का करें दबाएँ। आपके दबाए बिना कुछ सेव नहीं होता।",
         "It fills in the form for you. Check it, then press Confirm. Nothing is saved until you do.",
         lambda p: (p.show(p.f.get_by_role("group", name=p.w("भंडार में जोड़ें?", "Add to my stock?"))), p.pause(2300),
                    p.tap(p.role("button", p.w("पक्का करें", "Confirm"), exact=True)))),
        ("घड़ी वाले बटन में पिछली बातचीत है, और उसके बगल में नई बातचीत का बटन।",
         "The clock button has your past chats, and the button beside it starts a new chat.",
         lambda p: (p.show(p.role("button", p.w("पिछली बातचीत", "Past chats")), scroll=False), p.pause(1600),
                    p.show(p.role("button", p.w("नई बातचीत", "New chat")), scroll=False))),
        ("AI से गलती हो सकती है। दवा की मात्रा हमेशा डिब्बे के लेबल पर जाँचें।",
         "AI can make mistakes. Always check the pesticide dose on the label.",
         lambda p: p.show(p.text(p.w("किसान AI से गलती हो सकती है", "Kisaan AI can make mistakes")), scroll=False)),
    ],
    "issues": [
        ("फसल में कीट, रोग या कोई नुकसान दिखे, तो इस पेज से कृषि अधिकारी को बताएँ।",
         "If you see pests, disease or damage in your crop, use this page to tell an agriculture officer.", None),
        ("पहले फसल का नाम चुनें।", "First choose the crop.", choose_crop),
        ("अब समस्या की तस्वीर दबाएँ। हम फसल रोग चुनते हैं।", "Now press the picture of the problem. We choose crop diseases.",
         lambda p: p.tap(p.role("radio", p.w("फसल रोग", "Crop diseases")))),
        ("बताएँ कि समस्या कितनी गंभीर है।", "Say how serious the problem is.",
         lambda p: p.tap(p.role("radio", p.w("ज़्यादा", "High")))),
        ("लिखें कि क्या हो रहा है, कब से, और कितने खेत में। चाहें तो बोलकर लिखें।",
         "Write what is happening, since when, and in how much of the field. You can also speak it.", report_details),
        ("चार तक फ़ोटो जोड़ें। पास से, दिन की रोशनी में, साफ़ फ़ोटो लें।",
         "Add up to four photos. Take them close up, in daylight, and clear.", report_photo),
        ("अब शिकायत भेजें दबाएँ।", "Now press Send report.",
         lambda p: p.tap(p.role("button", p.w("शिकायत भेजें", "Send report"), exact=True))),
        ("मेरी शिकायतें में हर शिकायत की हालत दिखती है। अधिकारी का जवाब भी यहीं आता है।",
         "My reports shows the status of each report. The officer's reply comes here too.",
         lambda p: p.show(p.f.get_by_text(p.w("अधिकारी:", "Officer:")).first)),
        ("नीचे गाइड है कि कुछ गड़बड़ हो तो क्या करें। कीट दबाकर देखते हैं।",
         "Below is a guide on what to do when something goes wrong. Let us press Pests.",
         lambda p: p.tap(p.f.locator("button.MuiCardActionArea-root", has_text=p.w("कीट", "Pests")).first)),
        ("यहाँ तुरंत करने वाले काम एक-एक करके लिखे हैं। हर एक को सुन भी सकते हैं।",
         "Here are the things to do right away, one by one. You can listen to each of them.",
         lambda p: p.show(p.f.locator("[role=dialog]").get_by_text(p.w("अभी क्या करें", "What to do now")).locator("xpath=following-sibling::*[1]/*[1]"))),
        ("यहीं से किसान AI से पूछ सकते हैं, या अधिकारी को शिकायत भेज सकते हैं।",
         "From here you can ask Kisaan AI, or report it to an officer.",
         lambda p: p.show(p.f.locator("[role=dialog]").get_by_role("button", name=p.w("अधिकारी को शिकायत भेजें", "Report this to an officer")))),
        ("ज़रूरी फ़ोन नंबर सबसे नीचे हैं। नंबर दबाते ही फ़ोन लगता है।",
         "Helpline numbers are at the bottom. Press a number to call it.",
         lambda p: (p.f.locator("[role=dialog]").get_by_role("button", name=p.w("बंद करें", "Close")).click(), p.gone("[role=dialog]"),
                    p.show(p.f.locator('a[href^="tel:"]').first.locator("xpath=../..")))),
    ],
    "schemes": [
        ("इस पेज पर झारखंड के किसानों के लिए सरकारी योजनाएँ हैं। आवेदन करना मुफ़्त है।",
         "This page lists government schemes for farmers in Jharkhand. Applying is free.", None),
        ("ऊपर के बटन से चुनें: सभी, झारखंड की, या केंद्र सरकार की योजनाएँ।",
         "Use the buttons at the top to choose all schemes, Jharkhand schemes or central schemes.",
         lambda p: (p.tap(p.role("button", p.w("झारखंड", "Jharkhand"), exact=True)), p.pause(1200),
                    p.tap(p.role("button", p.w("सभी", "All"), exact=True)))),
        ("हर कार्ड पर बड़े अक्षरों में लिखा है कि क्या मिलेगा, और कौन आवेदन कर सकता है।",
         "Each card says in big letters what you get, and who can apply.",
         lambda p: p.show(p.f.locator("#scheme-pmkisan .MuiCard-root"))),
        ("विवरण दबाएँ। इसमें ज़रूरी कागज़ और आवेदन का तरीका है।",
         "Press Details to see the documents you need and how to apply.",
         lambda p: (p.tap(p.f.locator("#scheme-pmkisan").get_by_role("button", name=p.w("विवरण", "Details"))), p.pause(500),
                    p.show(p.f.locator("#scheme-pmkisan").get_by_text(p.w("आवेदन कैसे करें", "How to apply"), exact=True).locator("xpath=following-sibling::*[1]")))),
        ("आधिकारिक पोर्टल दबाने पर सरकारी वेबसाइट खुलती है।",
         "Official portal opens the government website.",
         lambda p: p.show(p.f.locator("#scheme-pmkisan").get_by_role("link", name=p.w("आधिकारिक पोर्टल", "Official portal")))),
        ("कुछ समझ न आए तो किसान AI से पूछें दबाएँ।", "If something is not clear, press Ask Kisaan AI.",
         lambda p: p.show(p.f.locator("#scheme-pmkisan").get_by_role("button", name=p.w("किसान AI से पूछें", "Ask Kisaan AI")))),
        ("खेती शुरू करने से पहले ये तीन देखें। पहला, किसान पहचान पत्र।",
         "Before the season, look at these three. First, the Farmer ID.",
         lambda p: p.show(p.f.locator("#scheme-farmer_id .MuiCard-root"))),
        ("दूसरा, मुफ़्त मिट्टी जाँच, जिससे सही खाद का पता चलता है।",
         "Second, the free soil test, which tells you the right fertiliser.",
         lambda p: p.show(p.f.locator("#scheme-shc .MuiCard-root"))),
        ("तीसरा, फसल राहत योजना। नुकसान होने पर मदद के लिए हर मौसम पंजीकरण करें।",
         "Third, crop relief. Register every season so that you can get help if the crop is lost.",
         lambda p: p.show(p.f.locator("#scheme-jrfry .MuiCard-root"))),
        ("रक़म और तारीख बदलती रहती है, इसलिए प्रखंड कार्यालय से पक्का करें। हेल्पलाइन नीचे हैं।",
         "Amounts and dates change, so confirm at your block office. Helplines are at the bottom.",
         lambda p: p.show(p.f.locator('a[href^="tel:"]').first.locator("xpath=../.."))),
    ],
    "forum": [
        ("किसान चौपाल में दूसरे किसानों से बात करें। सवाल पूछें और अपना अनुभव बताएँ।",
         "In the Community Forum you can talk to other farmers. Ask questions and share what worked.", None),
        ("यहाँ अपना सवाल लिखें। बोलकर लिखने के लिए माइक का बटन है।",
         "Write your question here. There is a microphone button if you want to speak it.",
         lambda p: p.type(p.f.locator("form textarea").first, p.w("गेहूँ में पहला पानी किसने दे दिया?", "Who has given wheat its first water?"))),
        ("पोस्ट करें दबाएँ। अब सब किसान इसे देख सकते हैं।", "Press Post. Now every farmer can see it.",
         lambda p: p.tap(p.role("button", p.w("पोस्ट करें", "Post"), exact=True))),
        ("किसी की बात अच्छी लगे तो अँगूठा दबाएँ।", "If you like what someone wrote, press the thumb.",
         lambda p: p.tap(p.post().get_by_role("button", name=p.w("पसंद", "Like")))),
        ("जवाब देने के लिए तीर दबाएँ, लिखें और जवाब दें दबाएँ।",
         "To answer, press the arrow, write your reply and press Reply.",
         lambda p: (p.tap(p.post().get_by_role("button", name=p.w("जवाब दें", "Reply"))), p.pause(400),
                    p.type(p.f.get_by_role("textbox", name=p.w("जवाब दें", "Reply")), p.w("धन्यवाद, मैं भी करूँगा।", "Thank you, I will try it too.")),
                    p.tap(p.f.locator("form button[type=submit]").nth(1)))),
        ("पढ़ने की जगह सुनना हो तो स्पीकर दबाएँ।", "To listen instead of reading, press the speaker.",
         lambda p: p.show(p.post().get_by_role("button", name=p.w("सुनें", "Listen")))),
        ("अपनी पोस्ट के तीन बिंदु दबाकर उसे बदल या हटा सकते हैं।",
         "Press the three dots on your own post to edit or delete it.",
         lambda p: (p.tap(p.role("button", p.w("और विकल्प", "More options"))), p.pause(1500), p.key("Escape"))),
        ("नीचे के बटन से सबसे पसंद या सबसे नई पोस्ट पहले देखें।",
         "Use the buttons at the bottom to see the most liked or the most recent posts first.",
         lambda p: p.tap(p.role("button", p.w("सबसे पसंद", "Most liked")))),
        ("सम्मान से बात करें, और अपना फ़ोन या आधार नंबर कभी न लिखें।",
         "Be respectful, and never write your phone or Aadhaar number.", lambda p: p.top()),
    ],
    "profile": [
        ("यह आपकी प्रोफ़ाइल है। ऊपर दाएँ गोल बटन दबाकर यहाँ आ सकते हैं।",
         "This is your profile. You can open it from the round button at the top right.", None),
        ("यह पट्टी बताती है कि प्रोफ़ाइल कितनी पूरी है, और क्या बाकी है।",
         "This bar shows how complete your profile is, and what is missing.",
         lambda p: p.show(p.f.get_by_role("progressbar").locator("xpath=.."))),
        ("प्रोफ़ाइल बदलें दबाएँ।", "Press Edit profile.",
         lambda p: p.tap(p.role("button", p.w("प्रोफ़ाइल बदलें", "Edit profile")))),
        ("नाम और मोबाइल नंबर यहाँ हैं। नंबर सिर्फ़ इसलिए है कि कृषि अधिकारी आपको फ़ोन कर सकें।",
         "Your name and mobile number are here. The number is only so that an agriculture officer can call you.",
         lambda p: p.show(p.f.locator("input[type=tel]").locator("xpath=../.."))),
        ("अपना किसान आईडी लिखें। नहीं है तो नीचे देखें कि कैसे बनवाएँ।",
         "Write your Farmer ID. If you do not have one, see below how to get it.", edit_farm),
        ("जो फसलें उगाते हैं उन्हें चुनें, ताकि सलाह उन्हीं पर हो।",
         "Choose the crops you grow, so that advice can focus on them.", edit_crops),
        ("ऊपर जाकर बदलाव सहेजें दबाएँ।", "Go to the top and press Save changes.",
         lambda p: (p.tap(p.role("button", p.w("बदलाव सहेजें", "Save changes"))), p.pause(800))),
        ("यहाँ आपका काम एक नज़र में है: भंडार, शिकायतें और AI से पूछे सवाल। दबाकर वह पेज खोलें।",
         "Your activity is here at a glance: stock, reports and questions to the AI. Press one to open that page.",
         lambda p: p.show(p.text(p.w("आपकी गतिविधि", "Your activity")).locator("xpath=.."))),
        ("भाषा और पासवर्ड बदलने के लिए सेटिंग्स दबाएँ।", "To change the language or password, press Settings.",
         lambda p: p.show(p.role("button", p.w("सेटिंग्स", "Settings"), exact=True))),
    ],
    "settings": [
        ("सेटिंग्स में ऐप को अपने हिसाब से बनाएँ।", "In Settings you can make the app suit you.", None),
        ("सबसे ऊपर पासवर्ड बदल सकते हैं। नया पासवर्ड कम से कम दस अक्षर का रखें।",
         "At the top you can change your password. Use at least ten characters.",
         lambda p: p.show(p.f.locator("#security input").nth(1).locator("xpath=.."))),
        ("यहाँ ऐप की भाषा चुनें: हिन्दी या अंग्रेज़ी।", "Choose the app language here: Hindi or English.",
         lambda p: p.show(p.f.get_by_role("group", name=p.w("ऐप की भाषा", "App language")))),
        ("डार्क थीम रात में आँखों को आराम देती है।", "The dark theme is easier on the eyes at night.", theme),
        ("अक्षर छोटे लगें तो यहाँ से बड़े करें।", "If the letters look small, make them bigger here.", text_size),
        ("शुरुआती स्क्रीन चुनें, यानी ऐप खुलते ही कौन सा पेज दिखे।",
         "Choose the start screen, the page you see when the app opens.",
         lambda p: p.show(p.f.locator("#preferences").get_by_role("combobox").first)),
        ("अपना ज़िला ज़रूर चुनें। मौसम और किसान AI की सलाह इसी से मिलती है।",
         "Be sure to choose your district. The weather and Kisaan AI's advice depend on it.",
         lambda p: p.show(p.f.locator("#preferences").get_by_role("combobox").nth(1))),
        ("किसी और के फ़ोन पर हों, तो काम ख़त्म होते ही लॉग आउट करें।",
         "If you are using someone else's phone, sign out when you finish.",
         lambda p: p.show(p.role("button", p.w("इस डिवाइस से लॉग आउट करें", "Sign out of this device")))),
        ("यहाँ पढ़ें कि ऐप आपकी कौन सी जानकारी रखता है और उसे कौन देख सकता है।",
         "Read here what information the app keeps and who can see it.",
         lambda p: p.show(p.f.locator("#privacy h2"))),
        ("मेरा खाता हटाएँ से खाता हमेशा के लिए मिट जाता है। इसे सोच-समझकर दबाएँ।",
         "Delete my account removes your account for ever. Think carefully before you press it.",
         lambda p: p.show(p.role("button", p.w("मेरा खाता हटाएँ", "Delete my account")))),
    ],
}
