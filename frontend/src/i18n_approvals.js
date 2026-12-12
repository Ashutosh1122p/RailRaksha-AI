const appr = {
  en: {
    approvals: "Approvals", ap_title: "Block approvals",
    ap_intro: "An officer makes the final decision on each proposed block. A block can be approved only if its safety validation passed and it does not clash with a block that is already approved. Every decision is saved with the officer's name and a time stamp, and is written to the audit log.",
    ap_officer: "Officer name", ap_officerPlaceholder: "e.g. Test Officer 1",
    ap_officerNote: "The name is typed in by the user and is not a verified identity. There is no login yet.",
    ap_needName: "Enter your officer name (at least 2 characters) to approve or reject.",
    ap_filter_ALL: "All", ap_filter_VALIDATED: "Awaiting decision", ap_filter_APPROVED: "Approved", ap_filter_REJECTED: "Rejected",
    ap_status_VALIDATED: "Awaiting decision", ap_status_APPROVED: "Approved", ap_status_REJECTED: "Rejected",
    ap_method_GREEDY_BASELINE: "Baseline run", ap_method_CP_SAT_OPTIMIZER: "Optimizer run", ap_method_UNKNOWN: "Unknown run",
    ap_validation: "Safety validation", ap_approve: "Approve", ap_reject: "Reject",
    ap_commentOptional: "Comment (optional)", ap_commentRequired: "Reason for rejection (required)",
    ap_confirm: "Confirm", ap_cancel: "Cancel", ap_saving: "Saving...",
    ap_doneApproved: "Block approved and recorded.", ap_doneRejected: "Block rejected and recorded.",
    ap_decidedBy: "Decided by", ap_none: "No blocks here. Run the optimizer first.",blocksLabel: "Approved blocks"
  },
  hi: {
    approvals: "अनुमोदन", ap_title: "ब्लॉक अनुमोदन",
    ap_intro: "हर प्रस्तावित ब्लॉक पर अंतिम फ़ैसला अधिकारी करता है। ब्लॉक तभी स्वीकृत हो सकता है जब उसकी सुरक्षा जाँच पास हो और वह पहले से स्वीकृत किसी ब्लॉक से न टकराए। हर फ़ैसला अधिकारी के नाम और समय के साथ सेव होता है और ऑडिट लॉग में दर्ज होता है।",
    ap_officer: "अधिकारी का नाम", ap_officerPlaceholder: "जैसे Test Officer 1",
    ap_officerNote: "नाम उपयोगकर्ता खुद लिखता है, यह सत्यापित पहचान नहीं है। अभी लॉगिन नहीं है।",
    ap_needName: "स्वीकृत या अस्वीकृत करने के लिए अधिकारी का नाम (कम से कम 2 अक्षर) लिखें।",
    ap_filter_ALL: "सभी", ap_filter_VALIDATED: "फ़ैसले की प्रतीक्षा में", ap_filter_APPROVED: "स्वीकृत", ap_filter_REJECTED: "अस्वीकृत",
    ap_status_VALIDATED: "फ़ैसले की प्रतीक्षा में", ap_status_APPROVED: "स्वीकृत", ap_status_REJECTED: "अस्वीकृत",
    ap_method_GREEDY_BASELINE: "बेसलाइन रन", ap_method_CP_SAT_OPTIMIZER: "ऑप्टिमाइज़र रन", ap_method_UNKNOWN: "अज्ञात रन",
    ap_validation: "सुरक्षा जाँच", ap_approve: "स्वीकृत करें", ap_reject: "अस्वीकार करें",
    ap_commentOptional: "टिप्पणी (वैकल्पिक)", ap_commentRequired: "अस्वीकार करने का कारण (ज़रूरी)",
    ap_confirm: "पुष्टि करें", ap_cancel: "रद्द करें", ap_saving: "सेव हो रहा है...",
    ap_doneApproved: "ब्लॉक स्वीकृत और दर्ज हुआ।", ap_doneRejected: "ब्लॉक अस्वीकृत और दर्ज हुआ।",
    ap_decidedBy: "फ़ैसला", ap_none: "यहाँ कोई ब्लॉक नहीं। पहले ऑप्टिमाइज़र चलाएँ।",blocksLabel: "स्वीकृत ब्लॉक"
    
  },
  bn: {
    approvals: "অনুমোদন", ap_title: "ব্লক অনুমোদন",
    ap_intro: "প্রতিটি প্রস্তাবিত ব্লকের চূড়ান্ত সিদ্ধান্ত নেন একজন অফিসার। নিরাপত্তা যাচাই পাস করলে এবং আগে থেকে অনুমোদিত কোনো ব্লকের সঙ্গে সংঘাত না থাকলে তবেই ব্লক অনুমোদন করা যায়। প্রতিটি সিদ্ধান্ত অফিসারের নাম ও সময়সহ সংরক্ষিত হয় এবং অডিট লগে লেখা হয়।",
    ap_officer: "অফিসারের নাম", ap_officerPlaceholder: "যেমন Test Officer 1",
    ap_officerNote: "নামটি ব্যবহারকারী নিজে লেখেন, এটি যাচাই করা পরিচয় নয়। এখনো লগইন নেই।",
    ap_needName: "অনুমোদন বা প্রত্যাখ্যানের জন্য অফিসারের নাম (অন্তত ২ অক্ষর) লিখুন।",
    ap_filter_ALL: "সব", ap_filter_VALIDATED: "সিদ্ধান্তের অপেক্ষায়", ap_filter_APPROVED: "অনুমোদিত", ap_filter_REJECTED: "প্রত্যাখ্যাত",
    ap_status_VALIDATED: "সিদ্ধান্তের অপেক্ষায়", ap_status_APPROVED: "অনুমোদিত", ap_status_REJECTED: "প্রত্যাখ্যাত",
    ap_method_GREEDY_BASELINE: "বেসলাইন রান", ap_method_CP_SAT_OPTIMIZER: "অপ্টিমাইজার রান", ap_method_UNKNOWN: "অজানা রান",
    ap_validation: "নিরাপত্তা যাচাই", ap_approve: "অনুমোদন করুন", ap_reject: "প্রত্যাখ্যান করুন",
    ap_commentOptional: "মন্তব্য (ঐচ্ছিক)", ap_commentRequired: "প্রত্যাখ্যানের কারণ (আবশ্যক)",
    ap_confirm: "নিশ্চিত করুন", ap_cancel: "বাতিল", ap_saving: "সংরক্ষণ হচ্ছে...",
    ap_doneApproved: "ব্লক অনুমোদিত ও নথিভুক্ত হয়েছে।", ap_doneRejected: "ব্লক প্রত্যাখ্যাত ও নথিভুক্ত হয়েছে।",
    ap_decidedBy: "সিদ্ধান্ত", ap_none: "এখানে কোনো ব্লক নেই। আগে অপ্টিমাইজার চালান।",blocksLabel: "অনুমোদিত ব্লক"
  },
  ta: {
    approvals: "ஒப்புதல்கள்", ap_title: "பிளாக் ஒப்புதல்",
    ap_intro: "ஒவ்வொரு முன்மொழியப்பட்ட பிளாக்கிற்கும் இறுதி முடிவை ஒரு அதிகாரி எடுக்கிறார். பாதுகாப்புச் சரிபார்ப்பு தேர்ச்சி பெற்று, ஏற்கனவே ஒப்புதல் பெற்ற பிளாக்குடன் மோதாமல் இருந்தால் மட்டுமே பிளாக்கை ஒப்புக்கொள்ள முடியும். ஒவ்வொரு முடிவும் அதிகாரியின் பெயர் மற்றும் நேரத்துடன் சேமிக்கப்பட்டு தணிக்கைப் பதிவில் எழுதப்படும்.",
    ap_officer: "அதிகாரியின் பெயர்", ap_officerPlaceholder: "எ.கா. Test Officer 1",
    ap_officerNote: "பெயரை பயனர் தானே உள்ளிடுகிறார்; இது சரிபார்க்கப்பட்ட அடையாளம் அல்ல. இன்னும் உள்நுழைவு இல்லை.",
    ap_needName: "ஒப்புக்கொள்ள அல்லது நிராகரிக்க அதிகாரியின் பெயரை (குறைந்தது 2 எழுத்துகள்) உள்ளிடுங்கள்.",
    ap_filter_ALL: "அனைத்தும்", ap_filter_VALIDATED: "முடிவுக்காக காத்திருக்கிறது", ap_filter_APPROVED: "ஒப்புதல் பெற்றது", ap_filter_REJECTED: "நிராகரிக்கப்பட்டது",
    ap_status_VALIDATED: "முடிவுக்காக காத்திருக்கிறது", ap_status_APPROVED: "ஒப்புதல் பெற்றது", ap_status_REJECTED: "நிராகரிக்கப்பட்டது",
    ap_method_GREEDY_BASELINE: "பேஸ்லைன் ரன்", ap_method_CP_SAT_OPTIMIZER: "ஆப்டிமைசர் ரன்", ap_method_UNKNOWN: "தெரியாத ரன்",
    ap_validation: "பாதுகாப்புச் சரிபார்ப்பு", ap_approve: "ஒப்புக்கொள்", ap_reject: "நிராகரி",
    ap_commentOptional: "கருத்து (விருப்பம்)", ap_commentRequired: "நிராகரிப்புக்கான காரணம் (கட்டாயம்)",
    ap_confirm: "உறுதிசெய்", ap_cancel: "ரத்து", ap_saving: "சேமிக்கப்படுகிறது...",
    ap_doneApproved: "பிளாக் ஒப்புக்கொள்ளப்பட்டு பதிவு செய்யப்பட்டது.", ap_doneRejected: "பிளாக் நிராகரிக்கப்பட்டு பதிவு செய்யப்பட்டது.",
    ap_decidedBy: "முடிவு", ap_none: "இங்கே பிளாக்குகள் இல்லை. முதலில் ஆப்டிமைசரை இயக்குங்கள்.",blocksLabel: "ஒப்புதல் பெற்ற பிளாக்குகள்"
  },
};

export default appr;