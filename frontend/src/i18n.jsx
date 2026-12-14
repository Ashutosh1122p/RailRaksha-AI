/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useEffect, useState } from "react";
import extra from "./i18n_extra";
import help from "./i18n_help";
import plan from "./i18n_planner";
import opt from "./i18n_optimizer"
import appr from "./i18n_approvals"
import hist from "./i18n_history"
import authText from "./i18n_auth"
export const LANGS = { en: "English", hi: "हिन्दी", bn: "বাংলা", ta: "தமிழ்" };

const T = {
  en: {
    tagline: "Block and Mega-Block Planner", dashboard: "Dashboard", stations: "Stations", sections: "Sections", import: "Data Import", planner: "Block Planner",
    heroTitle: "Plan railway blocks smarter and safer", heroSub: "Fewer train disruptions, better maintenance windows.",
    backend: "Backend status", online: "Online", offline: "Not reachable", checking: "Checking...",
    stationsLabel: "Stations", sectionsLabel: "Sections", blocksLabel: "Planned blocks", conflictsLabel: "Conflicts", soon: "This page is coming next.",
    preview: "Preview CSV", uploading: "Uploading...", autoDetect: "Auto-detect dataset",
    dropHint: "Drag a CSV file here or click to choose", csvOnly: "Only .csv files", totalRows: "Total rows", validRows: "Valid rows", invalidRows: "Invalid rows", detected: "Matching datasets", noMatch: "No known dataset matched these columns", previewRows: "Preview", errorsTitle: "Validation errors", noErrors: "No errors found.", history: "Import history", noHistory: "No imports yet.", expected: "Expected columns per dataset",
    dataSource: "Data source", noSources: "No data source registered yet.", confirmImport: "Confirm and save", confirming: "Saving...", imported: "Imported", rejected: "Rejected",
    saveNote: "Saving to the database is available for stations and sections for now.",
    search: "Search code, name or city", allDivisions: "All divisions", showing: "Showing", noStations: "No stations found. Import a stations CSV first.", codeCol: "Code", nameCol: "Name", cityCol: "City", divisionCol: "Division",
    searchSections: "Search section or station", noSections: "No sections found. Import stations first, then sections.", sectionCol: "Section", fromCol: "From", toCol: "To", distanceCol: "Distance (km)", tracksCol: "Tracks", statusCol: "Status",
  },
  hi: {
    tagline: "ब्लॉक और मेगा-ब्लॉक प्लानर", dashboard: "डैशबोर्ड", stations: "स्टेशन", sections: "सेक्शन", import: "डेटा इम्पोर्ट", planner: "ब्लॉक प्लानर",
    heroTitle: "रेलवे ब्लॉक की योजना, स्मार्ट और सुरक्षित", heroSub: "ट्रेनों में कम रुकावट, बेहतर मेंटेनेंस समय।",
    backend: "बैकएंड स्थिति", online: "चालू", offline: "पहुँच से बाहर", checking: "जाँच हो रही है...",
    stationsLabel: "स्टेशन", sectionsLabel: "सेक्शन", blocksLabel: "नियोजित ब्लॉक", conflictsLabel: "टकराव", soon: "यह पेज जल्द आ रहा है।",
    preview: "CSV प्रीव्यू", uploading: "अपलोड हो रहा है...", autoDetect: "डेटासेट अपने आप पहचानें",
    dropHint: "CSV फ़ाइल यहाँ खींचें या चुनने के लिए क्लिक करें", csvOnly: "केवल .csv फ़ाइलें", totalRows: "कुल पंक्तियाँ", validRows: "मान्य पंक्तियाँ", invalidRows: "अमान्य पंक्तियाँ", detected: "मेल खाते डेटासेट", noMatch: "इन कॉलम से कोई ज्ञात डेटासेट नहीं मिला", previewRows: "प्रीव्यू", errorsTitle: "वैलिडेशन त्रुटियाँ", noErrors: "कोई त्रुटि नहीं मिली।", history: "इम्पोर्ट इतिहास", noHistory: "अभी तक कोई इम्पोर्ट नहीं।", expected: "हर डेटासेट के अपेक्षित कॉलम",
    dataSource: "डेटा स्रोत", noSources: "अभी कोई डेटा स्रोत दर्ज नहीं है।", confirmImport: "पुष्टि करें और सेव करें", confirming: "सेव हो रहा है...", imported: "इम्पोर्ट हुए", rejected: "अस्वीकृत",
    saveNote: "अभी डेटाबेस में सेव स्टेशनों और सेक्शनों के लिए उपलब्ध है।",
    search: "कोड, नाम या शहर खोजें", allDivisions: "सभी डिवीजन", showing: "दिखा रहे हैं", noStations: "कोई स्टेशन नहीं मिला। पहले स्टेशन की CSV इम्पोर्ट करें।", codeCol: "कोड", nameCol: "नाम", cityCol: "शहर", divisionCol: "डिवीजन",
    searchSections: "सेक्शन या स्टेशन खोजें", noSections: "कोई सेक्शन नहीं मिला। पहले स्टेशन, फिर सेक्शन इम्पोर्ट करें।", sectionCol: "सेक्शन", fromCol: "से", toCol: "तक", distanceCol: "दूरी (किमी)", tracksCol: "ट्रैक", statusCol: "स्थिति",
  },
  bn: {
    tagline: "ব্লক ও মেগা-ব্লক প্ল্যানার", dashboard: "ড্যাশবোর্ড", stations: "স্টেশন", sections: "সেকশন", import: "ডেটা ইম্পোর্ট", planner: "ব্লক প্ল্যানার",
    heroTitle: "রেলওয়ে ব্লকের পরিকল্পনা, আরও স্মার্ট ও নিরাপদ", heroSub: "ট্রেনের বিঘ্ন কম, রক্ষণাবেক্ষণের সময় আরও ভালো।",
    backend: "ব্যাকএন্ড অবস্থা", online: "চালু", offline: "পাওয়া যাচ্ছে না", checking: "যাচাই করা হচ্ছে...",
    stationsLabel: "স্টেশন", sectionsLabel: "সেকশন", blocksLabel: "পরিকল্পিত ব্লক", conflictsLabel: "সংঘাত", soon: "এই পেজ শীঘ্রই আসছে।",
    preview: "CSV প্রিভিউ", uploading: "আপলোড হচ্ছে...", autoDetect: "ডেটাসেট স্বয়ংক্রিয়ভাবে শনাক্ত করুন",
    dropHint: "CSV ফাইল এখানে টেনে আনুন বা বেছে নিতে ক্লিক করুন", csvOnly: "শুধু .csv ফাইল", totalRows: "মোট সারি", validRows: "বৈধ সারি", invalidRows: "অবৈধ সারি", detected: "মিলে যাওয়া ডেটাসেট", noMatch: "এই কলামগুলোর সঙ্গে কোনো পরিচিত ডেটাসেট মেলেনি", previewRows: "প্রিভিউ", errorsTitle: "যাচাইকরণ ত্রুটি", noErrors: "কোনো ত্রুটি পাওয়া যায়নি।", history: "ইম্পোর্টের ইতিহাস", noHistory: "এখনো কোনো ইম্পোর্ট নেই।", expected: "প্রতিটি ডেটাসেটের প্রত্যাশিত কলাম",
    dataSource: "ডেটা সোর্স", noSources: "এখনো কোনো ডেটা সোর্স নেই।", confirmImport: "নিশ্চিত করে সেভ করুন", confirming: "সেভ হচ্ছে...", imported: "ইম্পোর্ট হয়েছে", rejected: "প্রত্যাখ্যাত",
    saveNote: "আপাতত স্টেশন ও সেকশনের জন্য ডেটাবেসে সেভ করা যায়।",
    search: "কোড, নাম বা শহর খুঁজুন", allDivisions: "সব ডিভিশন", showing: "দেখানো হচ্ছে", noStations: "কোনো স্টেশন পাওয়া যায়নি। আগে স্টেশনের CSV ইম্পোর্ট করুন।", codeCol: "কোড", nameCol: "নাম", cityCol: "শহর", divisionCol: "ডিভিশন",
    searchSections: "সেকশন বা স্টেশন খুঁজুন", noSections: "কোনো সেকশন পাওয়া যায়নি। আগে স্টেশন, তারপর সেকশন ইম্পোর্ট করুন।", sectionCol: "সেকশন", fromCol: "থেকে", toCol: "পর্যন্ত", distanceCol: "দূরত্ব (কিমি)", tracksCol: "ট্র্যাক", statusCol: "অবস্থা",
  },
  ta: {
    tagline: "பிளாக் மற்றும் மெகா-பிளாக் திட்டமிடல்", dashboard: "டாஷ்போர்டு", stations: "நிலையங்கள்", sections: "பிரிவுகள்", import: "தரவு இறக்குமதி", planner: "பிளாக் திட்டமிடல்",
    heroTitle: "ரயில்வே பிளாக்குகளை புத்திசாலித்தனமாகவும் பாதுகாப்பாகவும் திட்டமிடுங்கள்", heroSub: "ரயில் தடைகள் குறைவு, சிறந்த பராமரிப்பு நேரம்.",
    backend: "பின்தள நிலை", online: "இயங்குகிறது", offline: "அணுக முடியவில்லை", checking: "சரிபார்க்கப்படுகிறது...",
    stationsLabel: "நிலையங்கள்", sectionsLabel: "பிரிவுகள்", blocksLabel: "திட்டமிட்ட பிளாக்குகள்", conflictsLabel: "முரண்பாடுகள்", soon: "இந்தப் பக்கம் விரைவில் வரும்.",
    preview: "CSV முன்னோட்டம்", uploading: "பதிவேற்றப்படுகிறது...", autoDetect: "தரவுத்தொகுப்பை தானாக கண்டறி",
    dropHint: "CSV கோப்பை இங்கே இழுக்கவும் அல்லது தேர்வு செய்ய கிளிக் செய்யவும்", csvOnly: ".csv கோப்புகள் மட்டும்", totalRows: "மொத்த வரிசைகள்", validRows: "சரியான வரிசைகள்", invalidRows: "தவறான வரிசைகள்", detected: "பொருந்தும் தரவுத்தொகுப்புகள்", noMatch: "இந்த நெடுவரிசைகளுக்கு அறியப்பட்ட தரவுத்தொகுப்பு பொருந்தவில்லை", previewRows: "முன்னோட்டம்", errorsTitle: "சரிபார்ப்பு பிழைகள்", noErrors: "பிழைகள் எதுவும் இல்லை.", history: "இறக்குமதி வரலாறு", noHistory: "இதுவரை இறக்குமதி இல்லை.", expected: "ஒவ்வொரு தரவுத்தொகுப்பிற்கும் தேவையான நெடுவரிசைகள்",
    dataSource: "தரவு மூலம்", noSources: "தரவு மூலம் எதுவும் பதிவு செய்யப்படவில்லை.", confirmImport: "உறுதிசெய்து சேமி", confirming: "சேமிக்கப்படுகிறது...", imported: "இறக்குமதி ஆனவை", rejected: "நிராகரிக்கப்பட்டவை",
    saveNote: "இப்போதைக்கு நிலையங்கள் மற்றும் பிரிவுகளுக்கு சேமிக்கலாம்.",
    search: "குறியீடு, பெயர் அல்லது நகரம் தேடுங்கள்", allDivisions: "அனைத்து கோட்டங்கள்", showing: "காட்டப்படுவது", noStations: "நிலையங்கள் இல்லை. முதலில் நிலையங்கள் CSV ஐ இறக்குமதி செய்யுங்கள்.", codeCol: "குறியீடு", nameCol: "பெயர்", cityCol: "நகரம்", divisionCol: "கோட்டம்",
    searchSections: "பிரிவு அல்லது நிலையம் தேடுங்கள்", noSections: "பிரிவுகள் இல்லை. முதலில் நிலையங்கள், பிறகு பிரிவுகளை இறக்குமதி செய்யுங்கள்.", sectionCol: "பிரிவு", fromCol: "இருந்து", toCol: "வரை", distanceCol: "தூரம் (கி.மீ)", tracksCol: "பாதைகள்", statusCol: "நிலை",
  },
};

const Ctx = createContext(null);

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => {
    try { return localStorage.getItem("lang") || "en"; } catch { return "en"; }
  });
  useEffect(() => {
    document.documentElement.lang = lang;
    try { localStorage.setItem("lang", lang); } catch { /* storage blocked */ }
  }, [lang]);
  const t = (k) => authText[lang]?.[k] ?? authText.en[k] ?? hist[lang]?.[k] ?? appr[lang]?.[k] ?? opt[lang]?.[k] ?? plan[lang]?.[k] ?? help[lang]?.[k] ?? extra[lang]?.[k] ?? T[lang]?.[k] ?? hist.en[k] ?? appr.en[k] ?? opt.en[k] ?? plan.en[k] ?? help.en[k] ?? extra.en[k] ?? T.en[k] ?? k;
             return <Ctx.Provider value={{ t, lang, setLang }}>{children}</Ctx.Provider>;
}

export const useI18n = () => useContext(Ctx);