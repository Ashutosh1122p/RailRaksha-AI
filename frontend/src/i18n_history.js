const hist = {
  en: {
    historyNav: "History", hs_title: "Run history and audit log",
    hs_intro: "Everything the system did, in one place: optimizer runs, officer decisions and CSV imports. Optimizer runs and approvals are written to the audit log. CSV imports are tracked in their own batch table.",
    hs_tab_activity: "Activity", hs_tab_runs: "Optimizer runs", hs_tab_imports: "Imports",
    hs_utc: "Times are in UTC.", hs_time: "Time", hs_actor: "By", hs_action: "Action", hs_entity: "Record", hs_details: "Details",
    hs_filter_ALL: "All", hs_filter_OPTIMIZATION_RUN: "Optimizer runs", hs_filter_BLOCK_APPROVED: "Approvals", hs_filter_BLOCK_REJECTED: "Rejections",
    hs_run: "Run", hs_solver: "Solver status", hs_none: "Nothing recorded yet.",
    tb_testOnly: "All data here is synthetic test data, not real railway data.", tb_mixed: "Data sources of different types are in use. Treat only data from an authorized source as real."
  },
  hi: {
    historyNav: "इतिहास", hs_title: "रन इतिहास और ऑडिट लॉग",
    hs_intro: "सिस्टम ने जो कुछ किया, एक जगह: ऑप्टिमाइज़र रन, अधिकारी के फ़ैसले और CSV इम्पोर्ट। ऑप्टिमाइज़र रन और अनुमोदन ऑडिट लॉग में लिखे जाते हैं। CSV इम्पोर्ट अपनी अलग बैच तालिका में दर्ज होते हैं।",
    hs_tab_activity: "गतिविधि", hs_tab_runs: "ऑप्टिमाइज़र रन", hs_tab_imports: "इम्पोर्ट",
    hs_utc: "समय UTC में हैं।", hs_time: "समय", hs_actor: "किसने", hs_action: "कार्रवाई", hs_entity: "रिकॉर्ड", hs_details: "विवरण",
    hs_filter_ALL: "सभी", hs_filter_OPTIMIZATION_RUN: "ऑप्टिमाइज़र रन", hs_filter_BLOCK_APPROVED: "स्वीकृतियाँ", hs_filter_BLOCK_REJECTED: "अस्वीकृतियाँ",
    hs_run: "रन", hs_solver: "सॉल्वर स्थिति", hs_none: "अभी कुछ दर्ज नहीं है।",
    tb_testOnly: "यहाँ का सारा डेटा बनावटी टेस्ट डेटा है, असली रेलवे डेटा नहीं।", tb_mixed: "अलग-अलग प्रकार के डेटा स्रोत उपयोग में हैं। केवल अधिकृत स्रोत के डेटा को असली मानें।"
  },
  bn: {
    historyNav: "ইতিহাস", hs_title: "রান ইতিহাস ও অডিট লগ",
    hs_intro: "সিস্টেম যা করেছে সব এক জায়গায়: অপ্টিমাইজার রান, অফিসারের সিদ্ধান্ত ও CSV ইম্পোর্ট। অপ্টিমাইজার রান ও অনুমোদন অডিট লগে লেখা হয়। CSV ইম্পোর্ট নিজস্ব ব্যাচ টেবিলে নথিভুক্ত হয়।",
    hs_tab_activity: "কার্যকলাপ", hs_tab_runs: "অপ্টিমাইজার রান", hs_tab_imports: "ইম্পোর্ট",
    hs_utc: "সময় UTC-তে দেখানো হয়েছে।", hs_time: "সময়", hs_actor: "কে", hs_action: "কাজ", hs_entity: "রেকর্ড", hs_details: "বিবরণ",
    hs_filter_ALL: "সব", hs_filter_OPTIMIZATION_RUN: "অপ্টিমাইজার রান", hs_filter_BLOCK_APPROVED: "অনুমোদন", hs_filter_BLOCK_REJECTED: "প্রত্যাখ্যান",
    hs_run: "রান", hs_solver: "সলভারের অবস্থা", hs_none: "এখনো কিছু নথিভুক্ত হয়নি।",
    tb_testOnly: "এখানকার সব ডেটা কৃত্রিম টেস্ট ডেটা, আসল রেলওয়ে ডেটা নয়।", tb_mixed: "বিভিন্ন ধরনের ডেটা সোর্স ব্যবহার হচ্ছে। শুধু অনুমোদিত সোর্সের ডেটাকে আসল ধরুন।"
  },
  ta: {
    historyNav: "வரலாறு", hs_title: "ரன் வரலாறு மற்றும் தணிக்கைப் பதிவு",
    hs_intro: "அமைப்பு செய்த அனைத்தும் ஒரே இடத்தில்: ஆப்டிமைசர் ரன்கள், அதிகாரி முடிவுகள் மற்றும் CSV இறக்குமதிகள். ஆப்டிமைசர் ரன்களும் ஒப்புதல்களும் தணிக்கைப் பதிவில் எழுதப்படும். CSV இறக்குமதிகள் தங்கள் தனி பேட்ச் அட்டவணையில் பதிவாகும்.",
    hs_tab_activity: "செயல்பாடு", hs_tab_runs: "ஆப்டிமைசர் ரன்கள்", hs_tab_imports: "இறக்குமதிகள்",
    hs_utc: "நேரங்கள் UTC இல் உள்ளன.", hs_time: "நேரம்", hs_actor: "யார்", hs_action: "செயல்", hs_entity: "பதிவு", hs_details: "விவரங்கள்",
    hs_filter_ALL: "அனைத்தும்", hs_filter_OPTIMIZATION_RUN: "ஆப்டிமைசர் ரன்கள்", hs_filter_BLOCK_APPROVED: "ஒப்புதல்கள்", hs_filter_BLOCK_REJECTED: "நிராகரிப்புகள்",
    hs_run: "ரன்", hs_solver: "சால்வர் நிலை", hs_none: "இதுவரை எதுவும் பதிவாகவில்லை.",
    tb_testOnly: "இங்குள்ள எல்லா தரவும் செயற்கை சோதனை தரவு, உண்மையான ரயில்வே தரவு அல்ல.", tb_mixed: "வெவ்வேறு வகை தரவு மூலங்கள் பயன்பாட்டில் உள்ளன. அங்கீகரிக்கப்பட்ட மூலத்தின் தரவை மட்டுமே உண்மையானதாகக் கருதுங்கள்."
  },
};

export default hist;