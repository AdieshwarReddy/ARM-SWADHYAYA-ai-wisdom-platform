"""Builds a deterministic, 156-example reviewed EN/TE/HI dataset with paraphrase groups and hard negatives."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# 14 story groups x ~3-4 distinct paraphrases across EN, TE, HI -> 156 reviewed queries
# Each group has a distinct paraphrase_group_id so train/val/test never leaks paraphrases.
_GROUPS: list[dict] = [
    {
        "group_id": "grp_gita_interview_fear_a",
        "themes": ["fear_of_failure", "career_confusion"],
        "pos_story": "story_arjuna_despair_kurukshetra",
        "pos_verses": ["bg_02_047", "bg_02_048", "bg_02_007"],
        "hard_neg_stories": ["story_hanuman_anirveda_lanka", "story_kiratarjuniya_deliberate_action"],
        "hard_neg_verses": ["vr_05_012_010", "km_kira_02_030"],
        "en": [
            "I am terrified of failing my job interview next week while my peers are getting placed.",
            "How can I prepare calmly for competitive exams without panicking over the final rank?",
            "I feel paralyzed before my viva because I keep imagining worst-case failure.",
        ],
        "te": [
            "వచ్చే వారం ఇంటర్వ్యూలో ఫెయిల్ అవుతానేమో అని చాలా భయంగా ఉంది, అందరికీ ఉద్యోగాలు వస్తున్నాయి.",
            "ఫలితాలపై భయం లేకుండా ప్రశాంతంగా పరీక్షలకు ఎలా సిద్ధం కావాలి?",
            "వైవా ముందు ఓడిపోతాననే ఆందోళనతో ఏమీ చదవలేకపోతున్నాను.",
        ],
        "hi": [
            "अगले हफ्ते के इंटरव्यू में असफल होने के डर से मैं बहुत घबराया हुआ हूँ।",
            "परिणाम की चिंता किए बिना शांत मन से परीक्षा की तैयारी कैसे करूँ?",
            "असफलता के भय से मैं अपने प्रोजेक्ट प्रेजेंटेशन से पहले काँप रहा हूँ।",
        ],
    },
    {
        "group_id": "grp_gita_career_dilemma_b",
        "themes": ["decision_making", "ethical_dilemma", "career_confusion"],
        "pos_story": "story_arjuna_despair_kurukshetra",
        "pos_verses": ["bg_02_007", "bg_18_063"],
        "hard_neg_stories": ["story_yaksha_prashna_yudhishthira", "story_kiratarjuniya_deliberate_action"],
        "hard_neg_verses": ["mb_03_313_117", "km_kira_02_030"],
        "en": [
            "I am confused between two job offers and cannot decide which path honors my responsibilities.",
            "What did Krishna say about thinking carefully before making a difficult duty choice?",
            "When I feel bewildered about what my right duty is, how do I ask for guidance like Arjuna?",
        ],
        "te": [
            "రెండు కెరీర్ అవకాశాల మధ్య ఏది ఎంచుకోవాలో అర్థం కాక అయోమయంలో ఉన్నాను.",
            "కష్టమైన కర్తవ్య నిర్ణయం తీసుకునే ముందు వివేకంతో ఆలోచించడం గురించి కృష్ణుడు ఏమి చెప్పాడు?",
            "అర్జునుని లాగా కర్తవ్య సందేహం వచ్చినప్పుడు సరైన మార్గదర్శనం ఎలా పొందాలి?",
        ],
        "hi": [
            "दो करियर विकल्पों के बीच मैं बहुत उलझन में हूँ कि मेरा सही कर्तव्य क्या है।",
            "कठिन निर्णय से पहले भली-भाँति विचार करने के बारे में श्रीकृष्ण ने क्या उपदेश दिया?",
            "अर्जुन की तरह जब कर्तव्य की दुविधा हो, तो स्पष्ट निर्णय कैसे लें?",
        ],
    },
    {
        "group_id": "grp_hanuman_setbacks_a",
        "themes": ["fear_of_failure", "loss_of_confidence", "academic_pressure"],
        "pos_story": "story_hanuman_anirveda_lanka",
        "pos_verses": ["vr_05_012_010"],
        "hard_neg_stories": ["story_lakshmana_encourages_rama_pampa", "story_arjuna_despair_kurukshetra"],
        "hard_neg_verses": ["vr_04_001_121", "bg_02_047"],
        "en": [
            "I failed four technical rounds despite studying hard and I am tempted to give up.",
            "How did Hanuman overcome despair when he searched all of Lanka and still did not find Sita?",
            "Nothing seems to work after months of applying; how do I keep perseverance alive?",
        ],
        "te": [
            "ఎంత కష్టపడినా నాలుగు ఇంటర్వ్యూలలో విఫలమయ్యాను, ఇక ఆపేయాలనిపిస్తోంది.",
            "లంక అంతా వెతికినా సీతమ్మ కనిపించనప్పుడు హనుమంతుడు నిరాశను ఎలా జయించాడు?",
            "నెలల తరబడి ప్రయత్నించినా ఫలితం లేనప్పుడు పట్టుదలను ఎలా నిలబెట్టుకోవాలి?",
        ],
        "hi": [
            "कड़ी मेहनत के बाद भी चार इंटरव्यू में असफल रहा हूँ, अब हार मानने का मन है।",
            "लंका में हर जगह खोजने पर भी सीता न मिलने पर हनुमान ने निराशा पर कैसे विजय पाई?",
            "लगातार असफलताओं के बीच धैर्य और प्रयास कैसे जारी रखें?",
        ],
    },
    {
        "group_id": "grp_hanuman_anirveda_b",
        "themes": ["lack_of_discipline", "fear_of_failure"],
        "pos_story": "story_hanuman_anirveda_lanka",
        "pos_verses": ["vr_05_012_010"],
        "hard_neg_stories": ["story_arjuna_restless_mind_abhyasa"],
        "hard_neg_verses": ["bg_06_035"],
        "en": [
            "Why does Valmiki call anirveda or absence of despondency the root of all success?",
            "I hit a dead end in my research project and lost hope; what Ramayana lesson applies?",
            "Tell me about Hanuman changing his search direction to the Ashoka grove instead of quitting.",
        ],
        "te": [
            "అనిర్వేదం అంటే నిరాశకు లొంగకపోవడమే విజయానికి మూలమని సుందరకాండలో ఎందుకు చెప్పారు?",
            "ప్రాజెక్ట్‌లో ఆటంకం రాగానే ఆశ కోల్పోయాను, రామాయణంలో ఏ మార్గదర్శనం ఉంది?",
            "వెనక్కి తగ్గకుండా అశోకవనం వైపు కొత్తగా ప్రయత్నించిన హనుమంతుని ఘట్టం చెప్పండి.",
        ],
        "hi": [
            "सुंदरकांड में अनिर्वेद अर्थात निराश न होने को सफलता की जड़ क्यों कहा गया है?",
            "रिसर्च प्रोजेक्ट में रुकावट आने पर मैं हताश हो गया हूँ, रामायण से क्या सीख मिलती है?",
            "हनुमान ने हार मानने के बजाय अशोक वाटिका में नई खोज कैसे की?",
        ],
    },
    {
        "group_id": "grp_lakshmana_utsaha_a",
        "themes": ["loss_of_confidence", "grief", "lack_of_purpose"],
        "pos_story": "story_lakshmana_encourages_rama_pampa",
        "pos_verses": ["vr_04_001_121", "bg_06_005"],
        "hard_neg_stories": ["story_hanuman_anirveda_lanka", "story_rama_console_bharata_chitrakuta"],
        "hard_neg_verses": ["vr_05_012_010", "vr_02_105_016"],
        "en": [
            "I feel emotionally drained and my self-confidence has vanished after prolonged struggle.",
            "How did Lakshmana restore Rama's courage near Lake Pampa when Rama felt overwhelmed?",
            "When a friend feels hopeless and exhausted, what wisdom reminds them of inner energy?",
        ],
        "te": [
            "సుదీర్ఘ పోరాటం తర్వాత మానసికంగా అలసిపోయి నా ఆత్మవిశ్వాసం పూర్తిగా తగ్గిపోయింది.",
            "పంపా సరోవరం వద్ద రాముడు విషాదంలో ఉన్నప్పుడు లక్ష్మణుడు ఎలా ఉత్సాహాన్ని నింపాడు?",
            "మిత్రుడు నిరాశతో కుంగిపోయినప్పుడు అంతర్గత ఉత్సాహాన్ని ఎలా గుర్తుచేయాలి?",
        ],
        "hi": [
            "लंबे संघर्ष के बाद मैं भावनात्मक रूप से टूट गया हूँ और आत्मविश्वास कम हो गया है।",
            "पंपा सरोवर पर जब श्रीराम व्यथित थे, तब लक्ष्मण ने उनका उत्साह कैसे जगाया?",
            "हताश और थके हुए मित्र को आंतरिक ऊर्जा की याद दिलाने वाली कौन-सी सीख है?",
        ],
    },
    {
        "group_id": "grp_gita_restless_mind_a",
        "themes": ["anxiety_overthinking", "lack_of_discipline", "procrastination"],
        "pos_story": "story_arjuna_restless_mind_abhyasa",
        "pos_verses": ["bg_06_035", "bg_06_005"],
        "hard_neg_stories": ["story_yaksha_prashna_yudhishthira", "story_arjuna_despair_kurukshetra"],
        "hard_neg_verses": ["mb_03_297_001", "bg_02_047"],
        "en": [
            "My mind wanders constantly when I try to study and I keep procrastinating on my assignments.",
            "How do abhyasa and vairagya help calm an overthinking, restless mind?",
            "I beat myself up every night because I cannot stick to a daily study routine.",
        ],
        "te": [
            "చదువుకునేటప్పుడు మనస్సు నిలకడగా ఉండటం లేదు, పనులను వాయిదా వేస్తున్నాను.",
            "అతి ఆలోచనలతో చంచలంగా ఉన్న మనస్సును అభ్యాసం మరియు వైరాగ్యంతో ఎలా స్థిరపరచాలి?",
            "రోజూ క్రమశిక్షణగా ఉండలేకపోతున్నానని నన్ను నేనే నిందించుకుంటున్నాను.",
        ],
        "hi": [
            "पढ़ते समय मेरा मन बार-बार भटकता है और मैं काम टालता रहता हूँ।",
            "अत्यधिक सोचने वाले चंचल मन को अभ्यास और वैराग्य से कैसे शांत करें?",
            "दैनिक अनुशासन न रख पाने के कारण मैं स्वयं को कोसता रहता हूँ।",
        ],
    },
    {
        "group_id": "grp_gita_self_friend_b",
        "themes": ["loss_of_confidence", "loneliness", "anxiety_overthinking"],
        "pos_story": "story_arjuna_restless_mind_abhyasa",
        "pos_verses": ["bg_06_005", "bg_06_035"],
        "hard_neg_stories": ["story_lakshmana_encourages_rama_pampa"],
        "hard_neg_verses": ["vr_04_001_121"],
        "en": [
            "How can I stop harsh self-criticism and make my own mind a supportive friend?",
            "What does Bhagavad Gita Chapter 6 say about lifting yourself up rather than sinking?",
            "I feel isolated and trapped in negative self-talk; how do I regain steady habits?",
        ],
        "te": [
            "నన్ను నేనే తక్కువ చేసుకోవడం ఆపి, మనస్సును మిత్రునిగా ఎలా మార్చుకోవాలి?",
            "మనిషి తనను తాను పైకి ఎత్తుకోవాలని భగవద్గీత 6వ అధ్యాయంలో ఏముంది?",
            "ఒంటరిగా, ప్రతికూల ఆలోచనలతో బాధపడుతున్నప్పుడు స్థిరమైన అలవాటును ఎలా నిర్మించుకోవాలి?",
        ],
        "hi": [
            "स्वयं की कठोर आलोचना रोककर अपने मन को मित्र कैसे बनाएँ?",
            "स्वयं का उद्धार करने के बारे में भगवद्गीता के छठे अध्याय में क्या कहा गया है?",
            "नकारात्मक आत्म-संवाद और अकेलेपन से निकलकर अच्छी आदत कैसे डालें?",
        ],
    },
    {
        "group_id": "grp_gita_anger_a",
        "themes": ["anger", "relationship_difficulties", "family_problems"],
        "pos_story": "story_krodha_chain_gita",
        "pos_verses": ["bg_02_062", "bg_02_063"],
        "hard_neg_stories": ["story_bhishma_shanti_anushasana", "story_shishupala_patience_boundaries"],
        "hard_neg_verses": ["mb_13_116_037", "km_shis_01_001"],
        "en": [
            "I explode in anger during family disagreements and regret my harsh words afterward.",
            "How does unchecked anger cloud memory and ruin sound judgment?",
            "Why do unmet expectations turn into resentment and fights with loved ones?",
        ],
        "te": [
            "కుటుంబంలో వాదనలు జరిగినప్పుడు కోపంతో కఠినంగా మాట్లాడి తర్వాత బాధపడుతున్నాను.",
            "కోపం మన స్మృతిని, బుద్ధిని ఎలా మసకబారుస్తుందో గీతలో ఎలా వివరించారు?",
            "అతి ఆశలు మరియు అంచనాలు సంబంధాలలో కోపానికి ఎలా దారితీస్తాయి?",
        ],
        "hi": [
            "परिवार के झगड़ों में मैं गुस्से से फट पड़ता हूँ और बाद में बहुत पछताता हूँ।",
            "अनियंत्रित क्रोध किस तरह स्मृति को भ्रमित करके विवेक को नष्ट करता है?",
            "अपेक्षाएँ पूरी न होने पर रिश्तों में चिढ़ और क्रोध क्यों बढ़ जाता है?",
        ],
    },
    {
        "group_id": "grp_rama_grief_a",
        "themes": ["grief", "attachment", "family_problems"],
        "pos_story": "story_rama_console_bharata_chitrakuta",
        "pos_verses": ["vr_02_105_016"],
        "hard_neg_stories": ["story_lakshmana_encourages_rama_pampa", "story_bhishma_shanti_anushasana"],
        "hard_neg_verses": ["vr_04_001_121", "mb_13_116_037"],
        "en": [
            "After a painful bereavement in my family, I cannot accept how suddenly life changed.",
            "How did Rama console Bharata at Chitrakuta regarding impermanence and separation?",
            "Everything I built feels temporary and fragile after a major financial and personal loss.",
        ],
        "te": [
            "కుటుంబంలో జరిగిన ఆత్మీయుల మరణాన్ని, అకస్మాత్తు మార్పును తట్టుకోలేకపోతున్నాను.",
            "చిత్రకూటంలో భరతుడికి రాముడు అనిత్యత్వం మరియు వియోగం గురించి ఏమి చెప్పాడు?",
            "పెద్ద ఆర్థిక మరియు వ్యక్తిగత నష్టం తర్వాత జీవితం చాలా అస్థిరంగా అనిపిస్తోంది.",
        ],
        "hi": [
            "परिवार में प्रियजन के निधन और अचानक आए बदलाव को मैं स्वीकार नहीं कर पा रहा हूँ।",
            "चित्रकूट में श्रीराम ने भरत को जीवन की नश्वरता और वियोग के बारे में क्या समझाया?",
            "बड़े आर्थिक और व्यक्तिगत नुकसान के बाद सब कुछ क्षणभंगुर लग रहा है।",
        ],
    },
    {
        "group_id": "grp_maricha_ego_a",
        "themes": ["ego", "leadership_challenges", "ethical_dilemma"],
        "pos_story": "story_maricha_counsel_ravana",
        "pos_verses": ["vr_03_037_002"],
        "hard_neg_stories": ["story_vidura_niti_dhritarashtra", "story_shishupala_patience_boundaries"],
        "hard_neg_verses": ["mb_05_037_015", "km_shis_01_001"],
        "en": [
            "My teammates only flatter me, and I get defensive whenever someone gives blunt feedback.",
            "What did Maricha warn Ravana about flattering speakers versus honest wholesome counsel?",
            "How can ego blind a leader from hearing uncomfortable truths?",
        ],
        "te": [
            "సహచరులు పొగడ్తలే చెబుతున్నారు, ఎవరైనా నిజాయితీగా లోపాలు చెబితే అహంకారంతో వినలేకపోతున్నాను.",
            "ప్రియంగా మాట్లాడేవారి కంటే హితమైన కఠిన సత్యం చెప్పేవారు అరుదని మారీచుడు రావణుడికి ఏం చెప్పాడు?",
            "నాయకుడి అహంకారం మంచి సలహాను ఎలా అడ్డుకుంటుంది?",
        ],
        "hi": [
            "साथी केवल मेरी चापलूसी करते हैं और कोई सच्ची आलोचना करे तो मैं अहंकार में आ जाता हूँ।",
            "मारीच ने रावण को मीठा बोलने वालों और हितकारी कटु सत्य कहने वालों के बारे में क्या चेतावनी दी?",
            "अहंकार किसी नेतृत्वकर्ता को असहज सत्य सुनने से कैसे रोकता है?",
        ],
    },
    {
        "group_id": "grp_yaksha_worry_a",
        "themes": ["anxiety_overthinking", "ethical_dilemma", "decision_making"],
        "pos_story": "story_yaksha_prashna_yudhishthira",
        "pos_verses": ["mb_03_297_001", "mb_03_313_117"],
        "hard_neg_stories": ["story_arjuna_restless_mind_abhyasa", "story_vidura_niti_dhritarashtra"],
        "hard_neg_verses": ["bg_06_035", "mb_05_037_015"],
        "en": [
            "Why did Yudhishthira say worries are more numerous than blades of grass and the mind faster than wind?",
            "When intellectual debates contradict each other, how did Yudhishthira define finding Dharma?",
            "My family is facing a crisis and rushing made things worse; how do I stay patient like Yudhishthira?",
        ],
        "te": [
            "గాలి కంటే వేగమైనది మనస్సు, గడ్డి కంటే ఎక్కువైనది చింత అని యుధిష్ఠిరుడు యక్షప్రశ్నలో ఎందుకు చెప్పాడు?",
            "తార్కిక వాదనలు వేర్వేరుగా ఉన్నప్పుడు ధర్మ మార్గాన్ని ఎలా గుర్తించాలని యక్షప్రశ్న చెబుతుంది?",
            "కుటుంబ సంకటంలో తొందరపాటుతో పరిస్థితి దిగజారింది, యుధిష్ఠిరునిలా సహనం ఎలా చూపాలి?",
        ],
        "hi": [
            "यक्ष प्रश्न में युधिष्ठिर ने मन को वायु से तेज और चिंता को तिनकों से अधिक क्यों बताया?",
            "जब तर्क-वितर्क परस्पर उलझाएँ, तब धर्म के मार्ग को पहचानने का क्या सूत्र यक्ष प्रश्न में है?",
            "पारिवारिक संकट में जल्दबाज़ी से नुकसान हुआ; युधिष्ठिर जैसा धैर्य कैसे रखें?",
        ],
    },
    {
        "group_id": "grp_vidura_truth_a",
        "themes": ["leadership_challenges", "family_problems", "attachment"],
        "pos_story": "story_vidura_niti_dhritarashtra",
        "pos_verses": ["mb_05_037_015"],
        "hard_neg_stories": ["story_maricha_counsel_ravana", "story_vibhishana_sharanagati_rama"],
        "hard_neg_verses": ["vr_03_037_002", "vr_06_018_003"],
        "en": [
            "How did Vidura counsel sleepless Dhritarashtra when blind parental attachment blocked justice?",
            "I know what is fair in a family dispute, yet attachment stops me from correcting wrong behavior.",
            "What lesson from Vidura Niti warns leaders against indulging flattery over honest duty?",
        ],
        "te": [
            "నిద్రలేమితో ఉన్న ధృతరాష్ట్రుడికి పుత్రవ్యామోహం వదిలి సత్యం వినాలని విదురుడు ఎలా బోధించాడు?",
            "కుటుంబ వివాదంలో న్యాయం తెలిసినా మమకారం వల్ల తప్పును సరిదిద్దలేకపోతున్నాను.",
            "విదుర నీతిలో పొగడ్తల కంటే కర్తవ్యం మరియు సత్యానికి విలువ ఇవ్వడం గురించి ఏముంది?",
        ],
        "hi": [
            "चिंता से जागते धृतराष्ट्र को मोह त्यागकर सत्य सुनने के लिए विदुर ने क्या उपदेश दिया?",
            "पारिवारिक विवाद में न्याय जानते हुए भी मोह के कारण मैं गलत को रोक नहीं पा रहा हूँ।",
            "विदुर नीति नेतृत्व में चापलूसी से बचकर निष्पक्ष कर्तव्य निभाने की क्या सीख देती है?",
        ],
    },
    {
        "group_id": "grp_bhishma_ahimsa_a",
        "themes": ["anger", "grief", "karma_dharma", "leadership_challenges"],
        "pos_story": "story_bhishma_shanti_anushasana",
        "pos_verses": ["mb_13_116_037"],
        "hard_neg_stories": ["story_krodha_chain_gita", "story_vibhishana_sharanagati_rama"],
        "hard_neg_verses": ["bg_02_063", "vr_06_018_003"],
        "en": [
            "After a bitter conflict, I feel guilty and want to rebuild compassion and non-harm.",
            "What did Bhishma teach Yudhishthira in Anushasana Parva about ahimsa as the highest dharma?",
            "How can I transform post-conflict remorse into gentle speech and service?",
        ],
        "te": [
            "తీవ్రమైన విభేదాల తర్వాత అపరాధ భావంతో ఉన్నాను, మళ్ళీ కరుణ మరియు అహింసతో ఎలా జీవించాలి?",
            "అనుశాసన పర్వంలో భీష్ముడు యుధిష్ఠిరుడికి అహింస పరమ ధర్మమని ఏమని బోధించాడు?",
            "గత తప్పుల పశ్చాత్తాపాన్ని మృదువైన మాటలుగా మరియు సేవగా ఎలా మార్చుకోవాలి?",
        ],
        "hi": [
            "तीखे संघर्ष के बाद मैं ग्लानि में हूँ और फिर से करुणा व अहिंसा के मार्ग पर लौटना चाहता हूँ।",
            "अनुशासन पर्व में भीष्म ने युधिष्ठिर को अहिंसा को परम धर्म बताते हुए क्या सिखाया?",
            "पछतावे को कोमल वाणी और सेवा भाव में कैसे बदला जा सकता है?",
        ],
    },
    {
        "group_id": "grp_kiratarjuniya_prudence_a",
        "themes": ["decision_making", "career_confusion", "lack_of_discipline"],
        "pos_story": "story_kiratarjuniya_deliberate_action",
        "pos_verses": ["km_kira_02_030", "km_ragh_01_001"],
        "hard_neg_stories": ["story_arjuna_despair_kurukshetra", "story_shishupala_patience_boundaries"],
        "hard_neg_verses": ["bg_02_007", "km_shis_01_001"],
        "en": [
            "What does Bharavi's Kiratarjuniya teach about why acting rashly invites calamity?",
            "I want to quit my degree impulsively out of frustration; should I slow down and reflect?",
            "Which classical Sanskrit mahakavya verse says fortune favors those who act after careful deliberation?",
        ],
        "te": [
            "తొందరపాటుతో ఆలోచించకుండా పని చేయడం ఆపదలకు దారితీస్తుందని కిరాతార్జునీయం ఎలా చెబుతుంది?",
            "విసుగుతో చదువు లేదా ఉద్యోగాన్ని వెంటనే వదిలేయాలనిపిస్తోంది, కాస్త ఆగి ఆలోచించాలా?",
            "వివేకంతో ఆలోచించి పనిచేసే వారినే విజయం వరిస్తుందని చెప్పే సంస్కృత మహాకావ్య శ్లోకం ఏది?",
        ],
        "hi": [
            "भारवि का किरातार्जुनीयम् बिना विचारे जल्दबाज़ी में काम न करने के बारे में क्या सिखाता है?",
            "झुंझलाहट में मैं तुरंत अपनी नौकरी या पढ़ाई छोड़ने की सोच रहा हूँ; क्या रुककर विचार करूँ?",
            "किस संस्कृत महाकाव्य में कहा गया है कि सोच-विचार कर कर्म करने वाले को सफलता स्वयं चुनती है?",
        ],
    },
    {
        "group_id": "grp_vibhishana_sharanagati_a",
        "themes": ["leadership_challenges", "relationship_difficulties", "ethical_dilemma"],
        "pos_story": "story_vibhishana_sharanagati_rama",
        "pos_verses": ["vr_06_018_003"],
        "hard_neg_stories": ["story_vidura_niti_dhritarashtra", "story_shishupala_patience_boundaries"],
        "hard_neg_verses": ["mb_05_037_015", "km_shis_01_001"],
        "en": [
            "My team distrusts a newcomer from a rival group, yet they seem sincere—how did Rama handle Vibhishana?",
            "What is the ethical lesson in Yuddha Kanda about never abandoning someone who comes in friendship?",
            "How do good leaders balance security caution with openness and trust?",
        ],
        "te": [
            "ప్రత్యర్థి వర్గం నుండి వచ్చిన కొత్త వ్యక్తిని జట్టు అనుమానిస్తోంది, విభీషణుడి విషయంలో రాముడు ఏం చేశాడు?",
            "స్నేహభావంతో శరణు కోరి వచ్చిన వారిని ఎప్పటికీ విడిచిపెట్టకూడదని యుద్ధకాండలో ఏముంది?",
            "నాయకత్వంలో జాగ్రత్త మరియు విశ్వాసాన్ని ఎలా సమన్వయం చేయాలి?",
        ],
        "hi": [
            "मेरी टीम विरोधी समूह से आए नए साथी पर संदेह कर रही है; श्रीराम ने विभीषण के समय क्या निर्णय लिया?",
            "युद्धकांड में मित्रभाव से शरण में आए व्यक्ति को न त्यागने की क्या नैतिक शिक्षा है?",
            "नेतृत्व में सतर्कता और उदार विश्वास के बीच संतुलन कैसे रखें?",
        ],
    },
    {
        "group_id": "grp_shishupala_boundaries_a",
        "themes": ["ego", "anger", "leadership_challenges"],
        "pos_story": "story_shishupala_patience_boundaries",
        "pos_verses": ["km_shis_01_001"],
        "hard_neg_stories": ["story_krodha_chain_gita", "story_maricha_counsel_ravana"],
        "hard_neg_verses": ["bg_02_063", "vr_03_037_002"],
        "en": [
            "Someone keeps insulting me in meetings; how do I stay patient yet set firm ethical boundaries?",
            "What does Magha's Shishupala Vadha illustrate about measured restraint versus unchecked arrogance?",
            "How do I respond to bullying without exploding in anger or becoming passive?",
        ],
        "te": [
            "సమావేశాలలో ఒకరు పదే పదే అవమానిస్తున్నారు, సహనం పాటిస్తూనే స్పష్టమైన హద్దులు ఎలా పెట్టాలి?",
            "మాఘుని శిశుపాల వధ కావ్యం సహనం మరియు స్పష్టమైన ధర్మ పరిమితి గురించి ఏం చూపిస్తుంది?",
            "కోపంతో పేలిపోకుండా, బలహీనపడకుండా అహంకారపూరిత ప్రవర్తనను ఎలా ఎదుర్కోవాలి?",
        ],
        "hi": [
            "मीटिंग में कोई बार-बार अपमान करता है; धैर्य रखते हुए स्पष्ट सीमा कैसे तय करूँ?",
            "माघ का शिशुपाल वध संयम और अन्याय की स्पष्ट सीमा के बारे में क्या दर्शाता है?",
            "बिना क्रोध में भड़के या कमजोर पड़े अनुचित व्यवहार का सामना कैसे करें?",
        ],
    },
    {
        "group_id": "grp_nala_damayanti_integrity_a",
        "themes": ["relationship_difficulties", "loss_of_confidence", "financial_difficulties", "ethical_dilemma"],
        "pos_story": "story_nala_damayanti_integrity",
        "pos_verses": ["km_nais_01_001"],
        "hard_neg_stories": ["story_rama_console_bharata_chitrakuta", "story_lakshmana_encourages_rama_pampa"],
        "hard_neg_verses": ["vr_02_105_016", "vr_04_001_121"],
        "en": [
            "During severe financial hardship, how did Nala and Damayanti in Naishadha Charita preserve integrity and trust?",
            "Everyone chooses flashy status over character; what classical kavya story honors quiet integrity?",
            "How do I keep a relationship resilient when external fortunes suddenly fall?",
        ],
        "te": [
            "ఆర్థిక కష్టాల సమయంలో నైషధ చరిత్రలోని నలదమయంతులు విశ్వాసాన్ని, నిజాయితీని ఎలా కాపాడుకున్నారు?",
            "ఆడంబరాల కంటే సత్ప్రవర్తనకు విలువ ఇచ్చిన శాస్త్రీయ మహాకావ్య కథ ఏది?",
            "పరిస్థితులు బాగోలేనప్పుడు సంబంధాలలో నమ్మకాన్ని ఎలా నిలబెట్టుకోవాలి?",
        ],
        "hi": [
            "कठिन आर्थिक संकट में नैषधचरित के नल और दमयंती ने चरित्र और विश्वास कैसे बचाए रखा?",
            "बाहरी दिखावे के बजाय सत्यनिष्ठा को चुनने वाली कौन-सी महाकाव्य कथा है?",
            "कठिन दौर में रिश्तों की मज़बूती और भरोसा कैसे कायम रखें?",
        ],
    },
    {
        "group_id": "grp_gita_humble_inquiry_speech",
        "themes": ["academic_pressure", "relationship_difficulties", "family_problems", "ego", "anger"],
        "pos_story": "story_arjuna_humble_inquiry_speech",
        "pos_verses": ["bg_04_034", "bg_17_015", "bg_15_015"],
        "hard_neg_stories": ["story_krodha_chain_gita", "story_vidura_niti_dhritarashtra"],
        "hard_neg_verses": ["bg_02_062", "mb_05_037_015"],
        "en": [
            "How can I overcome ego to ask genuine questions from teachers and speak calmly without hurting family?",
            "What does Bhagavad Gita Chapter 17 teach about truthful, gentle, and non-agitating speech in tense talks?",
            "I hesitate to ask doubts out of pride while my harsh words damage relationships—what Gita wisdom guides this?",
        ],
        "te": [
            "అహంకారం వదిలి గురువులను వినయంగా ప్రశ్నించడం మరియు కుటుంబంతో కలతపెట్టకుండా సత్యంగా మాట్లాడటం ఎలా?",
            "ఉద్రిక్త సంభాషణలలో కలతపెట్టని, సత్యమైన, హితకరమైన వాక్కు (వాక్ తపస్సు) గురించి గీత 17వ అధ్యాయం ఏమి చెబుతుంది?",
            "గర్వం వల్ల సందేహాలు అడగలేకపోతున్నాను మరియు నా కఠిన మాటలు సంబంధాలను దెబ్బతీస్తున్నాయి.",
        ],
        "hi": [
            "अहंकार छोड़कर गुरु से विनम्र प्रश्न पूछने और परिवार से बिना दुख पहुँचाए सत्य बोलने की गीता की शिक्षा क्या है?",
            "कठिन बातचीत में उद्वेग-रहित, सत्य और हितकारी वाणी (वाङ्मय तप) के बारे में अध्याय 17 क्या सिखाता है?",
            "संकोच और अहंकार के कारण मैं प्रश्न नहीं पूछता और मेरी कठोर बातें रिश्तों में तनाव बढ़ाती हैं।",
        ],
    },
    {
        "group_id": "grp_gita_fearlessness_humility",
        "themes": ["fear_of_failure", "loss_of_confidence", "leadership_challenges", "ego", "ethical_dilemma"],
        "pos_story": "story_fearlessness_humility_gita_13_16",
        "pos_verses": ["bg_16_001", "bg_13_008", "bg_11_033"],
        "hard_neg_stories": ["story_arjuna_despair_kurukshetra", "story_hanuman_anirveda_lanka"],
        "hard_neg_verses": ["bg_02_047", "vr_05_012_010"],
        "en": [
            "How do I balance fearlessness (abhayam) and humility (amanitvam) when leading under intense pressure?",
            "What does Bhagavad Gita 16.1 say about fearlessness as the foremost ethical virtue alongside humility in Chapter 13?",
            "I freeze before public leadership out of fear of looking foolish, or else swing into defensive pride.",
        ],
        "te": [
            "తీవ్రమైన ఒత్తిడిలో నాయకత్వం వహించేటప్పుడు నిర్భయత్వం (అభయం) మరియు వినయం (అమానిత్వం) మధ్య సమతుల్యత ఎలా పాటించాలి?",
            "దైవీ సంపదలో మొదటి గుణమైన అభయం (16.1) మరియు జ్ఞాన గుణమైన అమానిత్వం (13.8) గురించి భగవద్గీత ఏమి చెబుతుంది?",
            "తప్పు జరుగుతుందేమోననే భయంతో నాయకత్వం తీసుకోవడానికి వెనుకాడుతున్నాను, లేదా అహంకారంతో వాదిస్తున్నాను.",
        ],
        "hi": [
            "भारी दबाव में नेतृत्व करते समय निडरता (अभय) और विनम्रता (अमानित्व) का संतुलन कैसे बनाए रखें?",
            "भगवद्गीता 16.1 में प्रथम दैवी गुण अभय और अध्याय 13 में अमानित्व के बारे में क्या शिक्षा दी गई है?",
            "गलत दिखने के डर से मैं नेतृत्व से पीछे हटता हूँ या फिर अहंकार में रक्षात्मक हो जाता हूँ।",
        ],
    },
    {
        "group_id": "grp_shanti_utthana_effort",
        "themes": ["procrastination", "lack_of_discipline", "lack_of_purpose", "ethical_dilemma", "leadership_challenges"],
        "pos_story": "story_bhishma_utthana_satya_shanti",
        "pos_verses": ["mb_12_058_014", "mb_12_160_024", "mb_01_056_033"],
        "hard_neg_stories": ["story_bhishma_shanti_anushasana", "story_arjuna_restless_mind_abhyasa"],
        "hard_neg_verses": ["mb_13_116_037", "bg_06_035"],
        "en": [
            "What did Bhishma teach Yudhishthira in the Shanti Parva about proactive exertion (utthana) over passive fatalism?",
            "Why does Mahabharata Shanti Parva pair active effort with unwavering truthfulness (satya) as the foundation of Dharma?",
            "I keep procrastinating after a setback and blaming luck—what Shanti Parva counsel helps me rebuild honestly?",
        ],
        "te": [
            "విధిని నిందించకుండా ఉత్థానం (చురుకైన కృషి) ద్వారా ముందుకు సాగడం గురించి శాంతిపర్వంలో భీష్ముడు ఏమి బోధించాడు?",
            "మహాభారత శాంతిపర్వంలో కృషితో పాటు సత్యనిష్ఠ (నాస్తి సత్యాత్పరో ధర్మః) ఎందుకు ధర్మానికి పునాదిగా చెప్పబడింది?",
            "వైఫల్యం తర్వాత అదృష్టాన్ని నిందిస్తూ వాయిదా వేస్తున్నాను—నిజాయితీగా మళ్ళీ ప్రారంభించడానికి భీష్ముని ఉపదేశం ఏమిటి?",
        ],
        "hi": [
            "महाभारत के शांति पर्व में भीष्म ने दैववाद छोड़कर सक्रिय उद्यम (उत्थान) के बारे में युधिष्ठिर को क्या उपदेश दिया?",
            "शांति पर्व में सक्रिय प्रयास के साथ सत्य (नास्ति सत्यात्परो धर्मः) को धर्म की नींव क्यों बताया गया है?",
            "असफलता के बाद मैं भाग्य को कोसते हुए टालमटोल कर रहा हूँ—भीष्म का कौन-सा उपदेश मुझे फिर से ईमानदार पहल करने में मदद करेगा?",
        ],
    },
    {
        "group_id": "grp_sita_integrity_ashoka",
        "themes": ["ethical_dilemma", "loneliness", "relationship_difficulties", "fear_of_failure", "decision_making"],
        "pos_story": "story_sita_integrity_ashoka_vatika",
        "pos_verses": ["vr_05_021_003", "vr_05_012_010"],
        "hard_neg_stories": ["story_hanuman_anirveda_lanka", "story_shishupala_patience_boundaries"],
        "hard_neg_verses": ["vr_05_012_010", "km_shis_01_001"],
        "en": [
            "How did Sita maintain calm boundaries and moral dignity when isolated and pressured in Ashoka Vatika?",
            "Everyone pressures me to compromise my values—how can Sita's blade of grass symbol inspire quiet strength?",
            "What Valmiki Ramayana Sundara Kanda verse captures Sita drawing an ethical boundary before Ravana?",
        ],
        "te": [
            "అశోకవనంలో ఒంటరిగా బందీగా ఉన్నప్పుడు సీతమ్మ తన ఆత్మగౌరవాన్ని మరియు నైతిక సరిహద్దులను ఎలా నిలబెట్టుకుంది?",
            "ఇతరుల ఒత్తిడిలో విలువలు వదులుకోకుండా సీతమ్మ గడ్డిపోచను ఉంచిన ఘట్టం నుండి మనం ఏమి నేర్చుకోవాలి?",
            "రావణుని ముందు సీతమ్మ ప్రశాంతంగా సరిహద్దు గీసిన సుందరకాండ శ్లోకం ఏమిటి?",
        ],
        "hi": [
            "अशोक वाटिका में अकेली रहते हुए भी माता सीता ने रावण के दबाव के सामने अपनी मर्यादा और आत्मबल कैसे बनाए रखा?",
            "जब लोग गलत समझौता करने का दबाव डालें, तो सीता का तिनके की ओट वाला प्रसंग क्या सिखाता है?",
            "वाल्मीकि रामायण सुंदरकांड में रावण के सामने सीता की मर्यादा दर्शाने वाला श्लोक कौन-सा है?",
        ],
    },
    {
        "group_id": "grp_karna_loyalty_dilemma",
        "themes": ["ethical_dilemma", "decision_making", "relationship_difficulties", "greed", "karma_dharma"],
        "pos_story": "story_karna_loyalty_dilemma_krishna",
        "pos_verses": ["mb_05_139_012", "mb_05_037_015"],
        "hard_neg_stories": ["story_vidura_niti_dhritarashtra", "story_yaksha_prashna_yudhishthira"],
        "hard_neg_verses": ["mb_05_037_015", "mb_03_313_117"],
        "en": [
            "Why did Karna refuse Krishna's offer of kingship in Udyoga Parva, and what does his dilemma teach about loyalty?",
            "I feel gratitude toward a close friend who helped me, yet their current choices are wrong—what Mahabharata story explores this?",
            "What Mahabharata verse shows Karna refusing to speak falsely for the entire earth or gold?",
        ],
        "te": [
            "ఉద్యోగపర్వంలో కృష్ణుడు రాజ్యం ఇస్తానని చెప్పినా కర్ణుడు ఎందుకు నిరాకరించాడు, ఆ స్నేహధర్మ సంకటం ఏమి బోధిస్తుంది?",
            "నాకు సహాయం చేసిన మిత్రుడు ఇప్పుడు తప్పు చేస్తున్నాడు—కృతజ్ఞత మరియు నైతికత మధ్య ఉన్న సంఘర్షణను వివరించే మహాభారత కథ ఏది?",
            "భూమండలం లేదా బంగారం కోసం కూడా అబద్ధం చెప్పనని కర్ణుడు పలికిన మహాభారత శ్లోకం ఏమిటి?",
        ],
        "hi": [
            "उद्योग पर्व में श्रीकृष्ण के राज्य-प्रस्ताव को कर्ण ने क्यों ठुकराया और उनका यह नैतिक द्वंद्व हमें क्या सिखाता है?",
            "जिस मित्र ने संकट में साथ दिया वह अब गलत रास्ते पर है—कृतज्ञता और सही-गलत के बीच फंसे होने पर महाभारत की कौन-सी कथा मार्गदर्शन देती है?",
            "कर्ण ने पूरी पृथ्वी या स्वर्ण के लिए भी असत्य न बोलने की बात महाभारत के किस श्लोक में कही है?",
        ],
    },
    {
        "group_id": "grp_spiritual_confusion_bhakti",
        "themes": ["spiritual_confusion", "lack_of_purpose", "karma_dharma", "loneliness", "anxiety_overthinking"],
        "pos_story": "story_spiritual_clarity_bhakti_karma_jnana",
        "pos_verses": ["bg_09_026", "bg_07_016", "bg_09_022", "bg_12_013"],
        "hard_neg_stories": ["story_arjuna_despair_kurukshetra", "story_yaksha_prashna_yudhishthira"],
        "hard_neg_verses": ["bg_02_047", "mb_03_313_117"],
        "en": [
            "I feel spiritually confused about Bhakti, Karma, and Moksha and guilty that I lack time for elaborate rituals.",
            "What does Bhagavad Gita 9.26 teach about offering simple devotion like a leaf or water with a sincere heart?",
            "How can I connect Dharma and Karma to daily life when I feel lost spiritually?",
        ],
        "te": [
            "భక్తి, కర్మ, మోక్షం గురించి నాకు ఆధ్యాత్మిక సందేహంగా ఉంది—పెద్ద పూజలు చేసే సమయం లేకపోతే ఎలా ప్రారంభించాలి?",
            "పత్రం పుష్పం ఫలం తోయం (9.26) ద్వారా నిష్కళంకమైన మనస్సుతో చేసే సరళ భక్తి గురించి భగవద్గీత ఏమి చెబుతుంది?",
            "ఆధ్యాత్మికంగా దిశ కోల్పోయినట్లు అనిపించినప్పుడు దైనందిన జీవితంలో ధర్మాన్ని ఎలా ఆచరించాలి?",
        ],
        "hi": [
            "भक्ति, कर्म और मोक्ष को लेकर मेरे मन में आध्यात्मिक उलझन है—बड़े कर्मकांड के बिना सरल साधना कैसे करूँ?",
            "गीता 9.26 में पत्र, फूल, फल या जल के सरल और निश्छल समर्पण के बारे में क्या बताया गया है?",
            "जब जीवन में आध्यात्मिक दिशा की कमी लगे, तो दैनिक जीवन में धर्म और कर्म को कैसे जोड़ें?",
        ],
    },
    {
        "group_id": "grp_greed_jealousy_restraint",
        "themes": ["greed", "jealousy", "anger", "attachment", "financial_difficulties"],
        "pos_story": "story_kama_krodha_lobha_restraint",
        "pos_verses": ["bg_16_021", "bg_05_018", "bg_02_062"],
        "hard_neg_stories": ["story_krodha_chain_gita", "story_shishupala_patience_boundaries"],
        "hard_neg_verses": ["bg_02_063", "km_shis_01_001"],
        "en": [
            "Everyone around me seems richer and more successful—how do I overcome greed and jealousy without bitterness?",
            "What are the three self-destructive gates (kama, krodha, lobha) warned against in Bhagavad Gita 16.21?",
            "Why does craving more status leave me anxious and envious, and what wisdom breaks that cycle?",
        ],
        "te": [
            "నా చుట్టూ ఉన్నవారందరూ ఎక్కువ సంపాదిస్తున్నారని ఈర్ష్య మరియు తీరని లోభంతో మనస్సు అశాంతిగా ఉంది—దీనిని ఎలా జయించాలి?",
            "భగవద్గీత 16.21లో హెచ్చరించిన కామ, క్రోధ, లోభాలు అనే మూడు నాశన ద్వారాలు ఏవి?",
            "ఎంత వచ్చినా చాలదనే ఆశ మరియు ఇతరులతో అసూయ నుండి బయటపడటానికి గీత ఏ మార్గం చూపుతుంది?",
        ],
        "hi": [
            "मेरे आसपास के लोगों की अधिक समृद्धि देखकर मुझे ईर्ष्या और और अधिक पाने का लालच (लोभ) सताता है—मन को शांत कैसे करूँ?",
            "भगवद्गीता 16.21 में काम, क्रोध और लोभ को आत्म-नाश के तीन द्वार क्यों कहा गया है?",
            "पद और धन की अतृप्त इच्छा तथा तुलना की जलन से बाहर निकलने का क्या उपाय है?",
        ],
    },
    {
        "group_id": "grp_raghuvamsha_stewardship",
        "themes": ["greed", "financial_difficulties", "leadership_challenges", "lack_of_purpose"],
        "pos_story": "story_raghuvamsha_dilipa_purposeful_wealth",
        "pos_verses": ["km_ragh_01_007", "km_ragh_01_001"],
        "hard_neg_stories": ["story_kama_krodha_lobha_restraint", "story_vidura_niti_dhritarashtra"],
        "hard_neg_verses": ["bg_16_021", "mb_05_037_015"],
        "en": [
            "What ideal of purposeful wealth and measured truthful speech (mita-bhashana) does Kalidasa describe in Raghuvamsha 1.7?",
            "How does Kalidasa's Raghuvamsha show leaders earning responsibly for generosity rather than hoarding?",
            "Which classical Pancha Mahakavya stanza connects restraint in speech directly with upholding truth?",
        ],
        "te": [
            "కాళిదాసు రఘువంశం 1.7లో దానం కోసం సంపద మరియు సత్యం కోసం మితభాషణ అనే ఆదర్శాన్ని ఎలా వర్ణించాడు?",
            "ధనాన్ని స్వార్థానికి కాకుండా దానధర్మాలకు ఉపయోగించాలని బోధించే రఘువంశ మహాకావ్య ఘట్టం ఏది?",
            "తక్కువగా కానీ సత్యంగా మాట్లాడటం (మితభాషణం) గురించి చెప్పే సంస్కృత మహాకావ్య శ్లోకం ఏది?",
        ],
        "hi": [
            "कालिदास ने रघुवंशम् 1.7 में त्याग के लिए धन अर्जन और सत्य के लिए मितभाषण (संयमित वाणी) का क्या आदर्श बताया है?",
            "संस्कृत महाकाव्य रघुवंशम् में लोभ के बिना परोपकार के लिए समृद्धि कमाने की कौन-सी शिक्षा मिलती है?",
            "अतिशयोक्ति छोड़कर सत्य की रक्षा के लिए कम बोलने की प्रेरणा किस पंचमहाकाव्य श्लोक में है?",
        ],
    },
    {
        "group_id": "grp_kumarasambhava_tapas",
        "themes": ["academic_pressure", "lack_of_discipline", "fear_of_failure", "loss_of_confidence"],
        "pos_story": "story_kumarasambhava_parvati_tapas",
        "pos_verses": ["km_kuma_05_086", "km_kuma_01_001"],
        "hard_neg_stories": ["story_hanuman_anirveda_lanka", "story_lakshmana_encourages_rama_pampa"],
        "hard_neg_verses": ["vr_05_012_010", "vr_04_001_121"],
        "en": [
            "What does Kalidasa's Kumarasambhava 5.86 mean by 'kleshah phalena hi punar navatam vidhatte'?",
            "I feel drained halfway through demanding study—what Kumarasambhava episode shows effort renewed through its fruit?",
            "How did Parvati's perseverance in Kumarasambhava Sarga 5 turn grueling discipline into lasting confidence?",
        ],
        "te": [
            "కాళిదాసు కుమారసంభవం 5.86లోని 'క్లేశః ఫలేన హి పునర్నవతాం విధత్తే' అనే సూక్తి అర్థం ఏమిటి?",
            "సుదీర్ఘ చదువులో అలసిపోయినప్పుడు పార్వతి తపస్సు నుండి మనకు ఎలాంటి ధైర్యం లభిస్తుంది?",
            "కఠినమైన సాధన ఫలితంతో కొత్త ఉత్సాహంగా మారుతుందని చెప్పే సంస్కృత మహాకావ్య ప్రసంగం ఏది?",
        ],
        "hi": [
            "कालिदास के कुमारसम्भवम् 5.86 की पंक्ति 'क्लेशः फलेन हि पुनर्नवतां विधत्ते' का क्या अर्थ है?",
            "लंबी पढ़ाई और तैयारी की थकान के बीच पार्वती की तपस्या का प्रसंग हमें क्या धैर्य सिखाता है?",
            "कठिन परिश्रम किस प्रकार सार्थक फल पाकर सारी थकान को नए उत्साह में बदल देता है?",
        ],
    },
    {
        "group_id": "grp_bharata_family_reconciliation",
        "themes": ["grief", "family_problems", "attachment", "karma_dharma"],
        "pos_story": "story_rama_console_bharata_chitrakuta",
        "pos_verses": ["vr_02_105_016", "vr_01_001_001"],
        "hard_neg_stories": ["story_lakshmana_encourages_rama_pampa", "story_arjuna_despair_kurukshetra"],
        "hard_neg_verses": ["vr_04_001_121", "bg_01_047"],
        "en": [
            "After a painful family bereavement in Ayodhya, how did Rama counsel Bharata at Chitrakuta to turn grief into steady duty?",
            "I feel guilty and overwhelmed by family loss—what Valmiki Ramayana Ayodhya Kanda dialogue teaches calm acceptance?",
            "How does Rama compare passing human gatherings to logs meeting and parting on a river?",
        ],
        "te": [
            "అయోధ్యలో తండ్రి మరణం తర్వాత చిత్రకూటంలో భరతుని దుఃఖాన్ని ఓదార్చి రాముడు కర్తవ్యాన్ని ఎలా బోధించాడు?",
            "కుటుంబ విషాదం తర్వాత మనస్సు కుంగిపోయినప్పుడు వాల్మీకి రామాయణం అయోధ్యకాండ ఏ ఓదార్పునిస్తుంది?",
            "నదిలో కట్టెలు కలిసి విడిపోయినట్లుగా జీవితంలో కలయికలు-వియోగాలు సహజమని రాముడు ఏ శ్లోకంలో చెప్పాడు?",
        ],
        "hi": [
            "अयोध्या में पिता के वियोग के बाद चित्रकूट में श्रीराम ने भरत के शोक को कर्तव्य-निष्ठा में कैसे बदला?",
            "पारिवारिक दुख और अपराधबोध के समय वाल्मीकि रामायण के अयोध्याकांड का कौन-सा संवाद शांति देता है?",
            "नदी में बहती लकड़ियों के मिलने-बिछुड़ने के उदाहरण से श्रीराम ने जीवन की क्षणभंगुरता कैसे समझाई?",
        ],
    },
    {
        "group_id": "grp_maricha_resisting_peer_pressure",
        "themes": ["ethical_dilemma", "leadership_challenges", "decision_making"],
        "pos_story": "story_maricha_counsel_ravana",
        "pos_verses": ["vr_03_037_002", "mb_05_037_015"],
        "hard_neg_stories": ["story_vidura_niti_dhritarashtra", "story_vibhishana_sharanagati_rama"],
        "hard_neg_verses": ["vr_06_018_003", "bg_17_015"],
        "en": [
            "Everyone at work flatters a reckless manager—what Ramayana Aranya Kanda counsel warns against echo chambers?",
            "How did Maricha warn Ravana about harsh, beneficial truth vs sweet destructive flattery?",
            "I am pressured by a stubborn team lead to ignore ethical warnings; what classical dialogue speaks to this?",
        ],
        "te": [
            "అహంకారి అయిన నాయకుడికి పొగడ్తలు చెప్పి నాశనం చేసే సలహాదారుల గురించి అరణ్యకాండలో మారీచుడు ఏమి హెచ్చరించాడు?",
            "హితకరమైన కఠిన సత్యాన్ని వినకుండా విపత్తు తెచ్చుకున్న రావణునికి మారీచుడు ఇచ్చిన హితబోధ ఏమిటి?",
            "మొండి అధికారి ముందు నిజాయితీగా హెచ్చరించాల్సిన పరిస్థితిలో ఏ రామాయణ ఘట్టం మార్గదర్శకం ఇస్తుంది?",
        ],
        "hi": [
            "हठी और अहंकारी प्रमुख की हाँ में हाँ मिलाने के खतरे पर अरण्यकांड में मारीच ने रावण को क्या चेतावनी दी?",
            "चापलूसी और हितकारी कठोर सत्य के अंतर पर वाल्मीकि रामायण का कौन-सा प्रसंग प्रकाश डालता है?",
            "जब कोई वरिष्ठ व्यक्ति गलत ज़िद पर अड़ा हो, तो मारीच का संवाद हमें क्या सिखाता है?",
        ],
    },
    {
        "group_id": "grp_vibhishana_standing_for_ethics",
        "themes": ["ethical_dilemma", "relationship_difficulties", "leadership_challenges", "decision_making"],
        "pos_story": "story_vibhishana_sharanagati_rama",
        "pos_verses": ["vr_06_018_003", "vr_07_091_001"],
        "hard_neg_stories": ["story_karna_loyalty_dilemma_krishna", "story_vidura_niti_dhritarashtra"],
        "hard_neg_verses": ["mb_05_139_012", "mb_05_037_015"],
        "en": [
            "My close circle expects blind loyalty even when they mistreat others—how did Vibhishana choose conscience over clan?",
            "Why did Rama welcome Vibhishana in Yuddha Kanda (6.18) despite Sugriva's doubts about trusting a former adversary?",
            "When leaving an unethical environment feels lonely, what Ramayana story reinforces courage of conscience?",
        ],
        "te": [
            "నా బృందం తప్పు చేస్తున్నా గుడ్డిగా సమర్థించమని ఒత్తిడి చేస్తోంది—విభీషణుడు కుటుంబం కంటే ధర్మాన్ని ఎలా ఎంచుకున్నాడు?",
            "యుద్ధకాండలో శరణాగతుడైన విభీషణుడిని రాముడు ఎలా ఆదరించి నమ్మకాన్ని నిలబెట్టాడు?",
            "అనైతిక వాతావరణం నుండి ధర్మపక్షం వైపు నిలబడటానికి ధైర్యం ఇచ్చే రామాయణ ఘట్టం ఏది?",
        ],
        "hi": [
            "मेरा समूह गलत काम में भी अंधे समर्थन की उम्मीद करता है—विभीषण ने कुल के बजाय अंतरात्मा और धर्म को कैसे चुना?",
            "युद्धकांड में सुग्रीव की शंकाओं के बावजूद श्रीराम ने शरणार्थी विभीषण को स्वीकार कर क्या आदर्श रखा?",
            "जब अनैतिक माहौल छोड़कर सही पक्ष में खड़ा होना कठिन लगे, तो रामायण की कौन-सी कथा बल देती है?",
        ],
    },
    {
        "group_id": "grp_vidura_speaking_truth_seniors",
        "themes": ["family_problems", "ego", "leadership_challenges", "decision_making"],
        "pos_story": "story_vidura_niti_dhritarashtra",
        "pos_verses": ["mb_05_037_015", "mb_05_033_050"],
        "hard_neg_stories": ["story_maricha_counsel_ravana", "story_bhishma_shanti_anushasana"],
        "hard_neg_verses": ["vr_03_037_002", "mb_13_116_037"],
        "en": [
            "How does Vidura balance deep respect for elder Dhritarashtra with refusing to sugarcoat disastrous family bias?",
            "What Mahabharata Udyoga Parva teaching contrasts easy flatterers (priyavadinah) with rare truthful counselors?",
            "How can I push back respectfully when parents or elders ignore clear warning signs due to emotional bias?",
        ],
        "te": [
            "ధృతరాష్ట్రుని పట్ల గౌరవం ఉంచుతూనే, పుత్రవ్యామోహం వల్ల కలిగే ప్రమాదాన్ని విదురుడు ఎలా స్పష్టంగా చెప్పాడు?",
            "ఎప్పుడూ తియ్యగా పొగిడేవారికీ, కష్టమైనా మేలు చేసే సత్యం చెప్పేవారికీ మధ్య తేడాను విదుర నీతి ఎలా వివరిస్తుంది?",
            "పెద్దలు భావోద్వేగంతో తప్పుడు నిర్ణయం తీసుకుంటున్నప్పుడు మర్యాదగా నిజాన్ని ఎలా చెప్పాలి?",
        ],
        "hi": [
            "बड़ों के प्रति सम्मान रखते हुए भी धृतराष्ट्र के मोह के विरुद्ध विदुर ने निष्पक्ष सत्य कैसे कहा?",
            "सदैव मीठा बोलने वाले चापलूसों और कटु किंतु हितकारी सत्य कहने वाले मित्र की दुर्लभता पर विदुर नीति क्या कहती है?",
            "जब परिवार या वरिष्ठजन मोहवश चेतावनी अनदेखी करें, तो मर्यादित रूप से सत्य कैसे रखें?",
        ],
    },
    {
        "group_id": "grp_bhishma_ahimsa_digital_anger",
        "themes": ["anger", "relationship_difficulties", "ethical_dilemma", "karma_dharma"],
        "pos_story": "story_bhishma_shanti_anushasana",
        "pos_verses": ["mb_13_116_037", "bg_17_015"],
        "hard_neg_stories": ["story_krodha_chain_gita", "story_shishupala_patience_boundaries"],
        "hard_neg_verses": ["bg_02_063", "km_shis_01_001"],
        "en": [
            "How does Bhishma's teaching in Anushasana Parva define Ahimsa not just physically, but in restraint, charity, and speech?",
            "I keep snapping with bitter sarcasm in online chats and group arguments—what Mahabharata insight restores compassion?",
            "What did Bhishma tell Yudhishthira about ahimsa parama dharma, dama, and tapas?",
        ],
        "te": [
            "అనుశాసన పర్వంలో భీష్ముడు అహింసను కేవలం శారీరకంగా కాకుండా ఆత్మసంయమం, దానం మరియు తపస్సుగా ఎలా నిర్వచించాడు?",
            "చాటింగ్ లేదా చర్చలలో వ్యంగ్యంగా, కటువుగా మాట్లాడే అలవాటును మాని కరుణతో ఎలా వ్యవహరించాలి?",
            "అహింసా పరమో ధర్మః అంటూ యుధిష్ఠిరుడికి భీష్ముడు బోధించిన మహాభారత సారాంశం ఏమిటి?",
        ],
        "hi": [
            "अनुशासन पर्व में भीष्म ने अहिंसा को केवल शारीरिक न मानकर आत्मसंयम (दम), दान और तप क्यों कहा है?",
            "ऑनलाइन चैट और बहस में कटु व्यंग्य करने की आदत छोड़कर करुणा और वाणी-संयम कैसे अपनाएँ?",
            "युधिष्ठिर को भीष्म पितामह द्वारा दिया गया 'अहिंसा परमो धर्मः' का उपदेश दैनिक संवाद में कैसे लागू होता है?",
        ],
    },
    {
        "group_id": "grp_yaksha_integrity_under_pressure",
        "themes": ["ethical_dilemma", "decision_making", "karma_dharma", "academic_pressure"],
        "pos_story": "story_yaksha_prashna_yudhishthira",
        "pos_verses": ["mb_03_312_128", "mb_03_313_117"],
        "hard_neg_stories": ["story_nala_damayanti_integrity", "story_fearlessness_humility_gita_13_16"],
        "hard_neg_verses": ["km_nais_01_001", "bg_16_001"],
        "en": [
            "Classmates cheat on online assessments and pressure me to share answers—what Yaksha Prashna verse speaks to protecting Dharma?",
            "What does Yudhishthira's answer 'dharma eva hato hanti dharmo rakshati rakshitah' mean during tough moral tests?",
            "When conflicting rules confuse me, why does Vana Parva 3.313 say 'mahajano yena gatah sa panthah'?",
        ],
        "te": [
            "తోటి విద్యార్థులు పరీక్షలలో అక్రమ మార్గాలు ఎంచుకుంటున్నా నిజాయితీగా ఉండటానికి యక్షప్రశ్నలోని 'ధర్మో రక్షతి రక్షితః' ఏమి బోధిస్తుంది?",
            "కష్టమైన నైతిక పరీక్షలో ధర్మాన్ని కాపాడితే ధర్మమే మనల్ని కాపాడుతుందని యుధిష్ఠిరుడు ఎలా నిరూపించాడు?",
            "భిన్న వాదనల మధ్య సందేహం వచ్చినప్పుడు సజ్జనులు నడిచిన మార్గమే సరైనదని చెప్పిన వనపర్వ శ్లోకం ఏది?",
        ],
        "hi": [
            "जब परीक्षा या करियर में अन्य लोग अनुचित शॉर्टकट अपनाएँ, तो यक्ष प्रश्न का 'धर्मो रक्षति रक्षितः' श्लोक क्या सिखाता है?",
            "विपरीत परिस्थितियों में भी सत्य और ईमानदारी न छोड़ने पर युधिष्ठिर ने धर्म की रक्षा कैसे की?",
            "भिन्न तर्कों की उलझन में 'महाजनो येन गतः स पन्थाः' का व्यावहारिक अर्थ क्या है?",
        ],
    },
    {
        "group_id": "grp_nala_resilience_financial_setback",
        "themes": ["financial_difficulties", "loss_of_confidence", "relationship_difficulties", "grief"],
        "pos_story": "story_nala_damayanti_integrity",
        "pos_verses": ["km_nais_01_001", "mb_01_056_033"],
        "hard_neg_stories": ["story_bhishma_utthana_satya_shanti", "story_sita_integrity_ashoka_vatika"],
        "hard_neg_verses": ["mb_12_058_014", "vr_05_021_003"],
        "en": [
            "My family hit sudden financial losses and I feel ashamed compared to wealthier friends—what Naishadha Charita lesson sustains dignity?",
            "How did Nala and Damayanti stay mutually faithful and resilient after losing status and wealth?",
            "Why do classical poets in Naishadha Charita treat stories of steadfast character as richer than nectar?",
        ],
        "te": [
            "కుటుంబంలో ఆకస్మిక ఆర్థిక నష్టం వల్ల ఆత్మవిశ్వాసం కోల్పోతున్నాను—నలదమయంతుల కథ మనోధైర్యాన్ని ఎలా ఇస్తుంది?",
            "సంపద మరియు రాజ్యం కోల్పోయిన తర్వాత కూడా నలదమయంతులు పరస్పర విశ్వాసాన్ని ఎలా కాపాడుకున్నారు?",
            "కష్టాలలో నిలిచిన ఆదర్శ కథలు అమృతం కంటే విలువైనవని శ్రీహర్షుడు నైషధ చరిత్రలో ఎందుకు చెప్పాడు?",
        ],
        "hi": [
            "अचानक आए आर्थिक संकट से मेरा आत्मविश्वास टूट रहा है—नैषधचरित में नल और दमयंती का चरित्र क्या संबल देता है?",
            "धन और पद छिन जाने के बाद भी नल-दमयंती ने आपसी विश्वास और सम्मान को कैसे जीवित रखा?",
            "श्रीहर्ष के नैषधचरित 1.1 में चरित्रवान लोगों की कथाओं को अमृत से भी श्रेष्ठ क्यों बताया गया है?",
        ],
    },
    {
        "group_id": "grp_gita_overthinking_comparison_b",
        "themes": ["anxiety_overthinking", "jealousy", "fear_of_failure", "career_confusion"],
        "pos_story": "story_arjuna_despair_kurukshetra",
        "pos_verses": ["bg_02_047", "bg_02_048", "bg_06_005"],
        "hard_neg_stories": ["story_kama_krodha_lobha_restraint", "story_arjuna_restless_mind_abhyasa"],
        "hard_neg_verses": ["bg_16_021", "bg_06_035"],
        "en": [
            "Everyone around me gets placements while my inbox stays silent—how does Bhagavad Gita 2.48 samatva steady my mind?",
            "Instead of spiraling over rank predictions after every mock test, how do I apply Nishkama Karma cleanly?",
            "Why did Krishna remind Arjuna in Chapter 2 never to attach to inaction even when results feel uncertain?",
        ],
        "te": [
            "చుట్టూ అందరికీ ప్లేస్‌మెంట్స్ వస్తుంటే నాకు ఆందోళన పెరుగుతోంది—భగవద్గీత 2.48 చెప్పిన సమత్వం మనస్సును ఎలా నిలకడగా ఉంచుతుంది?",
            "ప్రతి మాక్ టెస్ట్ తర్వాత ర్యాంక్ గురించి అతిగా ఆలోచించకుండా నిష్కామ కర్మను ఎలా ఆచరించాలి?",
            "ఫలితం అనిశ్చితంగా ఉన్నా అకర్మణ్యతకు (ప్రయత్నం ఆపడానికి) లోనుకావద్దని కృష్ణుడు ఎందుకు చెప్పాడు?",
        ],
        "hi": [
            "सभी साथियों को प्लेसमेंट मिल रहा है और मेरी चिंता बढ़ रही है—गीता 2.48 का समत्व भाव मन को कैसे शांत रखता है?",
            "हर मॉक टेस्ट के बाद परिणाम के बारे में अधिक सोचने के बजाय निष्काम कर्म कैसे लागू करूँ?",
            "परिणाम अनिश्चित होने पर भी अकर्मण्यता (आलस्य) से दूर रहने का उपदेश श्रीकृष्ण ने गीता 2.47 में क्यों दिया?",
        ],
    },
]


def build_annotations_dataset(output_path: Path | None = None) -> list[dict]:
    """Generate the reviewed multilingual JSONL annotation dataset."""
    out = output_path or (PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v1.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    idx = 1
    for grp in _GROUPS:
        for lang in ("en", "te", "hi"):
            for q_text in grp[lang]:
                records.append(
                    {
                        "example_id": f"ann_{idx:04d}",
                        "paraphrase_group_id": grp["group_id"],
                        "language": lang,
                        "user_query": q_text,
                        "themes": grp["themes"],
                        "positive_story_id": grp["pos_story"],
                        "positive_verse_ids": grp["pos_verses"],
                        "hard_negative_story_ids": grp["hard_neg_stories"],
                        "hard_negative_verse_ids": grp["hard_neg_verses"],
                        "annotation_status": "reviewed_phase7_seed",
                        "reviewer": "ADHI TATTVA Phase 7 Curated Set",
                    }
                )
                idx += 1

    out.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    return records


if __name__ == "__main__":
    recs = build_annotations_dataset()
    print(f"Created {len(recs)} reviewed annotations across {len(_GROUPS)} paraphrase groups.")

