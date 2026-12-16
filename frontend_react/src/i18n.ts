import { Lang, MultilingualText } from "./types";

export function loc(obj: MultilingualText | string | null | undefined, lang: Lang): string {
  if (!obj) return "";
  if (typeof obj === "string") return obj;
  return obj[lang] || obj.en || "";
}

export const UI_COPY: Record<Lang, Record<string, string>> = {
  en: {
    brandTitle: "ADHI TATTVA",
    tagline: "Ancient Wisdom. Modern Intelligence.",
    privateBadge: "Private by design",
    heroOverline: "YOUR JOURNEY WITHIN",
    heroTitle: "Discover wisdom. Discover yourself.",
    heroSubtitle: "Find calm guidance for life's challenges through verified Indian scriptures and authentic stories.",
    beginBtn: "Begin your journey",
    howHelp: "How can we help you today?",
    cardProblemTitle: "Share a problem",
    cardProblemDesc: "Describe anxiety, career confusion, anger, or an ethical dilemma.",
    cardSpeakTitle: "Speak to AI",
    cardSpeakDesc: "Use voice recording or browser speech narration in EN / TE / HI.",
    cardScanTitle: "Scan handwriting",
    cardScanDesc: "Upload handwritten notes or .txt/.docx/.pdf files for review.",
    cardFindTitle: "Find wisdom",
    cardFindDesc: "Explore Bhagavad Gita, Ramayana, Mahabharata & Mahakavyas.",
    dailyLabel: "DAILY WISDOM",
    exploreTeaching: "Explore teaching",
    footerValues: "Knowledge • Dharma • Technology • Compassion • Integrity • Seva",
    navHome: "Home",
    navAsk: "Ask AI",
    navLibrary: "Library",
    navStories: "Stories",
    navDaily: "Daily Wisdom",
    navLearning: "Learning",
    navJournal: "Journal",
    navAdmin: "System",
    navProfile: "Profile",
    elderlyMode: "Elderly Large Text",
    askPromptPlaceholder: "Share your thoughts... (e.g., I work hard, everyone around me gets offers, and I fear failing)",
    listen: "Listen",
    save: "Save",
    copy: "Copy",
    share: "Share",
    helpful: "Helpful",
    reportIssue: "Report Issue",
    boundaryNotice:
      "Educational & Reflective Companion: ADHI TATTVA never impersonates divine authority and does not replace medical, psychological, financial, or legal care.",
    crisisTitle: "Immediate Safety & Support First",
    crisisBody:
      "If you are in immediate distress or thinking about harming yourself, please pause and reach a trusted human or crisis helpline right now: India Tele-MANAS 14416 • Kiran 1800-599-0019 • Emergency 112.",
    medicalNote:
      "Note: For clinical mental health, medical, financial, or legal needs, please consult a qualified professional alongside reflective reading.",
    unknownRefNotice:
      "That exact verse reference is not inside our current verified 51-verse corpus. Rather than inventing verses, browse the Scripture Library or search by life situation.",
    noMatchNotice:
      "No verified story matched strongly enough. Try describing the emotion or situation in a sentence or browse Stories.",
  },
  te: {
    brandTitle: "ADHI TATTVA • తత్త్వం",
    tagline: "ప్రాచీన విజ్ఞానం. ఆధునిక మేధస్సు.",
    privateBadge: "గోప్యతకు ప్రాధాన్యత",
    heroOverline: "మీ అంతర్గత ప్రయాణం",
    heroTitle: "విజ్ఞానాన్ని తెలుసుకోండి. మిమ్మల్ని మీరు అర్థం చేసుకోండి.",
    heroSubtitle: "జీవిత సవాళ్లకు ప్రామాణిక భారతీయ గ్రంథాలు మరియు కథల ద్వారా ప్రశాంత మార్గదర్శనం పొందండి.",
    beginBtn: "ప్రయాణం ప్రారంభించండి",
    howHelp: "ఈ రోజు మేము మీకు ఎలా సహాయపడగలము?",
    cardProblemTitle: "మీ సమస్యను పంచుకోండి",
    cardProblemDesc: "భయం, ఆందోళన, కోపం లేదా కెరీర్ సందేహాలను వివరించండి.",
    cardSpeakTitle: "మాట్లాడి అడగండి",
    cardSpeakDesc: "వాయిస్ రికార్డింగ్ మరియు తెలుగు / హిందీ / ఇంగ్లీష్ ఆడియో వినండి.",
    cardScanTitle: "చేతిరాత స్కానర్",
    cardScanDesc: "కాగితంపై రాసిన ప్రశ్న ఫోటో లేదా .txt/.docx/.pdf అప్‌లోడ్ చేయండి.",
    cardFindTitle: "గ్రంథ అన్వేషణ",
    cardFindDesc: "భగవద్గీత, రామాయణం, మహాభారతం & పంచమహాకావ్యాలు చదవండి.",
    dailyLabel: "నేటి విజ్ఞానం",
    exploreTeaching: "బోధన చూడండి",
    footerValues: "జ్ఞానం • ధర్మం • సాంకేతికత • కరుణ • నిజాయితీ • సేవ",
    navHome: "హోమ్",
    navAsk: "అడగండి",
    navLibrary: "గ్రంథాలయం",
    navStories: "కథలు",
    navDaily: "నేటి శ్లోకం",
    navLearning: "అభ్యాసం",
    navJournal: "డైరీ",
    navAdmin: "సిస్టమ్",
    navProfile: "ప్రొఫైల్",
    elderlyMode: "పెద్ద అక్షరాలు",
    askPromptPlaceholder: "మీ ఆలోచనను రాయండి... (ఉదా: కష్టపడినా ఫలితం రావడం లేదని భయంగా ఉంది)",
    listen: "వినండి",
    save: "సేవ్",
    copy: "కాపీ",
    share: "షేర్",
    helpful: "ఉపయోగకరం",
    reportIssue: "లోపం నివేదించు",
    boundaryNotice:
      "విద్యా మరియు ఆలోచనాత్మక సహాయకుడు మాత్రమే: ఇది దైవ అధికారం కాదు; వైద్య, మానసిక, ఆర్థిక లేదా న్యాయ సలహాకు ప్రత్యామ్నాయం కాదు.",
    crisisTitle: "తక్షణ భద్రత & సహాయం",
    crisisBody:
      "మీరు తీవ్ర బాధలో లేదా స్వీయ-హాని ఆలోచనలలో ఉంటే వెంటనే సహాయం తీసుకోండి: Tele-MANAS 14416 • Kiran 1800-599-0019 • 112.",
    medicalNote:
      "గమనిక: వైద్య, మానసిక ఆరోగ్య, ఆర్థిక లేదా న్యాయ విషయాలలో అర్హులైన నిపుణులను సంప్రదించండి.",
    unknownRefNotice:
      "మీరు అడిగిన శ్లోక సూచన ప్రస్తుత ధృవీకరించబడిన 51 శ్లోకాల సంగ్రహంలో లేదు. దయచేసి గ్రంథాలయం చూడండి లేదా మీ పరిస్థితిని వివరించండి.",
    noMatchNotice:
      "సరిపోయే ప్రామాణిక కథ కనుగొనబడలేదు. దయచేసి మరో విధంగా వివరించండి లేదా కథలు చూడండి.",
  },
  hi: {
    brandTitle: "ADHI TATTVA • तत्त्व",
    tagline: "प्राचीन ज्ञान, आधुनिक बुद्धिमत्ता।",
    privateBadge: "गोपनीयता-प्रथम",
    heroOverline: "आपकी आंतरिक यात्रा",
    heroTitle: "ज्ञान को जानें। स्वयं को पहचानें।",
    heroSubtitle: "प्रामाणिक भारतीय शास्त्रों और कथाओं के माध्यम से जीवन की उलझनों के लिए शांत मार्गदर्शन पाएँ।",
    beginBtn: "अपनी यात्रा शुरू करें",
    howHelp: "आज हम आपकी किस प्रकार सहायता कर सकते हैं?",
    cardProblemTitle: "समस्या साझा करें",
    cardProblemDesc: "असफलता का डर, तनाव, क्रोध या करियर की दुविधा लिखें।",
    cardSpeakTitle: "बोलकर पूछें",
    cardSpeakDesc: "आवाज़ से प्रश्न भेजें या हिन्दी / तेलुगु / अंग्रेज़ी में उत्तर सुनें।",
    cardScanTitle: "हस्तलिखित स्कैनर",
    cardScanDesc: "कागज़ की फोटो या .txt/.docx/.pdf दस्तावेज़ अपलोड करें।",
    cardFindTitle: "शास्त्र खोजें",
    cardFindDesc: "भगवद्गीता, रामायण, महाभारत और पंचमहाकाव्य पढ़ें।",
    dailyLabel: "दैनिक ज्ञान",
    exploreTeaching: "शिक्षा देखें",
    footerValues: "ज्ञान • धर्म • तकनीक • करुणा • सत्यनिष्ठा • सेवा",
    navHome: "होम",
    navAsk: "पूछें",
    navLibrary: "पुस्तकालय",
    navStories: "कथाएँ",
    navDaily: "दैनिक श्लोक",
    navLearning: "अभ्यास",
    navJournal: "जर्नल",
    navAdmin: "सिस्टम",
    navProfile: "प्रोफ़ाइल",
    elderlyMode: "बड़े अक्षर",
    askPromptPlaceholder: "अपने विचार लिखें... (जैसे: मेहनत के बाद भी असफलता का डर लगता है)",
    listen: "सुनें",
    save: "सहेजें",
    copy: "कॉपी",
    share: "साझा करें",
    helpful: "उपयोगी",
    reportIssue: "सुधार भेजें",
    boundaryNotice:
      "शैक्षिक और चिंतनशील साथी: यह कोई दैवीय शक्ति नहीं है और न ही चिकित्सा, मानसिक स्वास्थ्य, कानूनी या वित्तीय सलाह का विकल्प है।",
    crisisTitle: "तत्काल सुरक्षा सहायता",
    crisisBody:
      "यदि आप गंभीर संकट में हैं या स्वयं को नुकसान पहुँचाने के बारे में सोच रहे हैं, तो तुरंत संपर्क करें: Tele-MANAS 14416 • Kiran 1800-599-0019 • 112.",
    medicalNote:
      "नोट: चिकित्सकीय, मानसिक, वित्तीय या कानूनी परिस्थितियों के लिए कृपया योग्य विशेषज्ञ से परामर्श लें।",
    unknownRefNotice:
      "यह श्लोक संदर्भ वर्तमान सत्यापित 51-श्लोक संग्रह में उपलब्ध नहीं है। कृपया पुस्तकालय देखें या अपनी परिस्थिति लिखें।",
    noMatchNotice:
      "कोई उपयुक्त प्रामाणिक कथा नहीं मिली। कृपया परिस्थिति को दूसरे शब्दों में लिखें।",
  },
};

export function speakBrowserText(text: string, lang: Lang): void {
  if (typeof window === "undefined" || !("speechSynthesis" in window) || !text) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = lang === "te" ? "te-IN" : lang === "hi" ? "hi-IN" : "en-IN";
  window.speechSynthesis.speak(utter);
}

export function stopBrowserSpeech(): void {
  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}
