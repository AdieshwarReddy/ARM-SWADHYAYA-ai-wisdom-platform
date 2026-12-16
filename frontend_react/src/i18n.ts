import { BRAND } from "./config/branding";
import { Lang, MultilingualActionList, MultilingualText } from "./types";

export function loc(obj: MultilingualText | string | null | undefined, lang: Lang): string {
  if (!obj) return "";
  if (typeof obj === "string") return obj;
  return obj[lang] || obj.en || "";
}

export function locList(obj: MultilingualActionList | null | undefined, lang: Lang): string[] {
  if (!obj) return [];
  const list = obj[lang];
  return list && list.length > 0 ? list : obj.en || [];
}

export const UI_COPY: Record<Lang, Record<string, string>> = {
  en: {
    brandTitle: BRAND.name,
    brandSubScript: BRAND.sanskritName,
    tagline: BRAND.primaryTagline,
    privateBadge: "Private session",
    ephemeralLabel: "Anonymous RAM only",
    consentedLabel: "Local SQLite opted-in",
    heroOverline: "YOUR JOURNEY WITHIN",
    heroTitle: "Discover yourself through ancient wisdom.",
    heroSubtitle:
      "Share your situation. Discover an authentic story. Understand its wisdom. Apply it to your life.",
    beginBtn: "Ask a Question",
    exploreQuestionsTitle: "EXPLORE LIFE'S QUESTIONS",
    exploreMoreBtn: "Explore more themes",
    showLessBtn: "Show fewer themes",
    dailyLabel: "DAILY WISDOM",
    readMore: "Read more",
    exploreTeaching: "Explore teaching",
    footerValues: "Knowledge · Dharma · Self-discovery · Seva",
    newChat: "New Chat",
    navHome: "Home",
    navAsk: "Ask AI",
    navLibrary: "Scripture Library",
    navStories: "Story Explorer",
    navCharacters: "Character Explorer",
    navDaily: "Daily Wisdom",
    navLearning: "Learning & Quizzes",
    navJournal: "Personal Journal",
    navSaved: "Saved Wisdom",
    navResearch: "Research Mode",
    navSettings: "Settings",
    navAbout: "About & Sources",
    navAdmin: "System Health",
    navProfile: "Journal",
    recentConversations: "Recent conversations",
    clearHistory: "Clear",
    noRecent: "Anonymous mode — no persistent history",
    elderlyMode: "Elderly Large Text",
    askPromptPlaceholder: "Share what is on your mind today...",
    advancedSettings: "Advanced",
    attachFile: "Attach document or photo (.txt, .docx, .pdf, image)",
    capturePhoto: "Camera / Photo scan",
    voiceInputBtn: "Voice dictation",
    submitHint: "Enter to send · Shift+Enter for new line",
    listen: "Listen",
    stopAudio: "Stop",
    save: "Save",
    saved: "Saved",
    copy: "Copy",
    share: "Share",
    helpful: "Helpful",
    reportIssue: "Report Issue",
    boundaryNotice:
      `Educational & Reflective Companion: ${BRAND.name} never impersonates divine authority and does not replace medical, psychological, financial, or legal care.`,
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
    brandTitle: BRAND.name,
    brandSubScript: BRAND.teluguName,
    tagline: "ప్రాచీన విజ్ఞానం. ఆధునిక మేధస్సు.",
    privateBadge: "ప్రైవేట్ సెషన్",
    ephemeralLabel: "తాత్కాలిక RAM మాత్రమే",
    consentedLabel: "లోకల్ SQLite సేవ్",
    heroOverline: "మీ అంతర్గత ప్రయాణం",
    heroTitle: "ప్రాచీన విజ్ఞానం ద్వారా మిమ్మల్ని మీరు తెలుసుకోండి.",
    heroSubtitle:
      "మీ పరిస్థితిని పంచుకోండి. ప్రామాణిక కథను తెలుసుకోండి. దాని విజ్ఞానాన్ని జీవితంలో అన్వయించండి.",
    beginBtn: "ప్రశ్న అడగండి",
    exploreQuestionsTitle: "జీవిత ప్రశ్నలను అన్వేషించండి",
    exploreMoreBtn: "మరిన్ని అంశాలు చూడండి",
    showLessBtn: "తక్కువ చూపించు",
    dailyLabel: "నేటి విజ్ఞానం",
    readMore: "మరింత చదవండి",
    exploreTeaching: "బోధన చూడండి",
    footerValues: "జ్ఞానం · ధర్మం · ఆత్మాన్వేషణ · సేవ",
    newChat: "కొత్త చాట్",
    navHome: "హోమ్",
    navAsk: "AI ను అడగండి",
    navLibrary: "గ్రంథాలయం",
    navStories: "కథల అన్వేషణ",
    navCharacters: "పాత్రల పరిచయం",
    navDaily: "నేటి శ్లోకం",
    navLearning: "అభ్యాసం & క్విజ్",
    navJournal: "వ్యక్తిగత డైరీ",
    navSaved: "సేవ్ చేసినవి",
    navResearch: "పరిశోధనా మోడ్",
    navSettings: "సెట్టింగ్స్",
    navAbout: "గురించి & మూలాలు",
    navAdmin: "సిస్టమ్ స్థితి",
    navProfile: "డైరీ",
    recentConversations: "ఇటీవలి సంభాషణలు",
    clearHistory: "క్లియర్",
    noRecent: "అనామక మోడ్ — చరిత్ర సేవ్ చేయబడదు",
    elderlyMode: "పెద్ద అక్షరాలు",
    askPromptPlaceholder: "ఈ రోజు మీ మనసులో ఏముందో పంచుకోండి...",
    advancedSettings: "అదనపు సెట్టింగ్స్",
    attachFile: "డాక్యుమెంట్ లేదా ఫోటో అప్‌లోడ్ (.txt, .docx, .pdf, image)",
    capturePhoto: "కెమెరా / ఫోటో స్కాన్",
    voiceInputBtn: "మాట్లాడి నమోదు చేయండి",
    submitHint: "పంపడానికి Enter · కొత్త లైన్ కోసం Shift+Enter",
    listen: "వినండి",
    stopAudio: "ఆపు",
    save: "సేవ్",
    saved: "సేవ్ అయింది",
    copy: "కాపీ",
    share: "షేర్",
    helpful: "ఉపయోగకరం",
    reportIssue: "లోపం నివేదించు",
    boundaryNotice:
      `విద్యా మరియు ఆలోచనాత్మక సహాయకుడు మాత్రమే: ${BRAND.name} దైవ అధికారం కాదు; వైద్య, మానసిక, ఆర్థిక లేదా న్యాయ సలహాకు ప్రత్యామ్నాయం కాదు.`,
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
    brandTitle: BRAND.name,
    brandSubScript: BRAND.sanskritName,
    tagline: "प्राचीन ज्ञान। आधुनिक बुद्धिमत्ता।",
    privateBadge: "निजी सत्र",
    ephemeralLabel: "केवल अस्थायी RAM",
    consentedLabel: "सहमति से SQLite सहेजा",
    heroOverline: "आपकी आंतरिक यात्रा",
    heroTitle: "प्राचीन ज्ञान के माध्यम से स्वयं को पहचानें।",
    heroSubtitle:
      "अपनी स्थिति साझा करें। प्रामाणिक कथा जानें। उसके ज्ञान को अपने जीवन में अपनाएँ।",
    beginBtn: "प्रश्न पूछें",
    exploreQuestionsTitle: "जीवन के प्रश्नों को खोजें",
    exploreMoreBtn: "अधिक विषय देखें",
    showLessBtn: "कम दिखाएँ",
    dailyLabel: "दैनिक ज्ञान",
    readMore: "अधिक पढ़ें",
    exploreTeaching: "शिक्षा देखें",
    footerValues: "ज्ञान · धर्म · आत्म-बोध · सेवा",
    newChat: "नई बातचीत",
    navHome: "होम",
    navAsk: "AI से पूछें",
    navLibrary: "शास्त्र पुस्तकालय",
    navStories: "कथा अन्वेषक",
    navCharacters: "चरित्र परिचय",
    navDaily: "दैनिक ज्ञान",
    navLearning: "अभ्यास व प्रश्नोत्तरी",
    navJournal: "व्यक्तिगत जर्नल",
    navSaved: "सहेजा हुआ ज्ञान",
    navResearch: "अनुसंधान मोड",
    navSettings: "सेटिंग्स",
    navAbout: "परिचय व स्रोत",
    navAdmin: "सिस्टम स्वास्थ्य",
    navProfile: "जर्नल",
    recentConversations: "हाल की बातचीत",
    clearHistory: "साफ़ करें",
    noRecent: "गुमनाम सत्र — कोई स्थायी इतिहास नहीं",
    elderlyMode: "बड़े अक्षर",
    askPromptPlaceholder: "आज आपके मन में क्या चल रहा है, साझा करें...",
    advancedSettings: "उन्नत विकल्प",
    attachFile: "दस्तावेज़ या फ़ोटो संलग्न करें (.txt, .docx, .pdf, छवि)",
    capturePhoto: "कैमरा / फ़ोटो स्कैन",
    voiceInputBtn: "आवाज़ से लिखें",
    submitHint: "भेजने के लिए Enter · नई पंक्ति के लिए Shift+Enter",
    listen: "सुनें",
    stopAudio: "रोकें",
    save: "सहेजें",
    saved: "सहेजा गया",
    copy: "कॉपी",
    share: "साझा करें",
    helpful: "उपयोगी",
    reportIssue: "सुधार भेजें",
    boundaryNotice:
      `शैक्षिक और चिंतनशील साथी: ${BRAND.name} कोई दैवीय शक्ति नहीं है और न ही चिकित्सा, मानसिक स्वास्थ्य, कानूनी या वित्तीय सलाह का विकल्प है।`,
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

export function speakBrowserText(text: string, lang: Lang): boolean {
  if (typeof window === "undefined" || !("speechSynthesis" in window) || !text) return false;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = lang === "te" ? "te-IN" : lang === "hi" ? "hi-IN" : "en-IN";
  window.speechSynthesis.speak(utter);
  return true;
}

export function stopBrowserSpeech(): void {
  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}
