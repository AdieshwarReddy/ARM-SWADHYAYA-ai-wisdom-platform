"""Build Milestone 5 reviewed 378-query EN/TE/HI retrieval dataset (v2) covering all 27 stories."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.training.dataset_splitter import (
    load_annotations,
    split_without_paraphrase_leakage,
    verify_no_leakage,
)

# 8 additional multilingual groups (x 9 queries = 72 new queries -> 378 total across 42 groups)
_V2_EXTRA_GROUPS: list[dict] = [
    {
        "group_id": "grp_m4_draupadi_sabha_injustice",
        "themes": ["ethical_dilemma", "leadership_challenges", "decision_making"],
        "pos_story": "story_sabha_dharma_draupadi_courage",
        "pos_verses": ["mb_03_312_128", "mb_05_037_015", "mb_12_160_024"],
        "hard_neg_stories": ["story_karna_loyalty_dilemma_krishna", "story_vidura_niti_dhritarashtra"],
        "hard_neg_verses": ["mb_05_139_012", "mb_05_033_050"],
        "en": [
            "Seniors at my workplace stay silent while someone is treated unfairly—how did Draupadi challenge unethical silence?",
            "Everyone pressures me to stay quiet about an unethical shortcut, how can I ask reasoned questions calmly?",
            "How did Draupadi stand up for fairness in the royal Sabha when powerful elders hesitated?",
        ],
        "te": [
            "అన్యాయం జరుగుతున్నా పెద్దలు మౌనంగా ఉన్నప్పుడు ద్రౌపది సభలో ధర్మాన్ని ఎలా ప్రశ్నించింది?",
            "సమూహ ఒత్తిడిలోనూ అన్యాయంపై నిజాయితీతో కూడిన ప్రశ్న ఎలా అడగాలి?",
            "పని ప్రదేశంలో అన్యాయాన్ని ఆవేశం లేకుండా దృఢమైన సత్యంతో ఎలా ఎదుర్కోవాలి?",
        ],
        "hi": [
            "जब सभा में बड़े लोग चुप रहे तब द्रौपदी ने अन्याय के विरुद्ध धर्म का प्रश्न कैसे उठाया?",
            "कार्यस्थल पर समूह के दबाव में भी नैतिक सच शांति से कैसे कहें?",
            "अधिकारियों की चुप्पी के बीच सत्यनिष्ठा से सवाल उठाने की महाभारत से क्या सीख मिलती है?",
        ],
    },
    {
        "group_id": "grp_m4_bharata_savitri_purpose_artha",
        "themes": ["lack_of_purpose", "career_confusion", "financial_difficulties"],
        "pos_story": "story_bharata_savitri_dharma_artha_kama",
        "pos_verses": ["mb_18_005_049", "mb_01_056_033", "mb_03_313_116"],
        "hard_neg_stories": ["story_karna_loyalty_dilemma_krishna", "story_raghuvamsha_dilipa_purposeful_wealth"],
        "hard_neg_verses": ["mb_05_139_012", "km_ragh_01_007"],
        "en": [
            "Can honest ethics and financial career prosperity go together according to Bharata Savitri in Svargarohana Parva?",
            "I feel torn between dishonest money shortcuts and building a meaningful career with integrity.",
            "What does Vyasa closing verse in Mahabharata Parva 18 teach about Dharma producing Artha and Kama?",
        ],
        "te": [
            "మహాభారత స్వర్గారోహణ పర్వం 18.5.49 ప్రకారం ధర్మం మరియు సంపద (అర్థం) కలిసి ఎలా సాగుతాయి?",
            "డబ్బు కోసం తప్పుడు అడ్డదారులు తొక్కకుండా నిజాయితీ కెరీర్ ఎలా నిర్మించుకోవాలి?",
            "వ్యాసుని చివరి ఉపదేశమైన భారత సావిత్రి మన జీవిత లక్ష్యానికి ఏమి నేర్పుతుంది?",
        ],
        "hi": [
            "महाभारत के स्वर्गारोहण पर्व 18.5.49 में व्यासजी ने धर्म से अर्थ और काम की सिद्धि कैसे बताई है?",
            "धन और करियर के लिए गलत शॉर्टकट छोड़कर ईमानदार उद्देश्य कैसे चुनें?",
            "क्या नैतिक ईमानदारी के साथ अच्छी आजीविका और संतोष दोनों मिल सकते हैं?",
        ],
    },
    {
        "group_id": "grp_m4_raghuvamsha_imposter_ocean",
        "themes": ["fear_of_failure", "loss_of_confidence", "academic_pressure"],
        "pos_story": "story_raghuvamsha_humility_overwhelm",
        "pos_verses": ["km_ragh_01_002", "km_ragh_01_001"],
        "hard_neg_stories": ["story_arjuna_despair_kurukshetra", "story_kumarasambhava_parvati_tapas"],
        "hard_neg_verses": ["bg_02_047", "km_kuma_05_086"],
        "en": [
            "I feel like I am trying to cross an ocean in a tiny boat with this huge syllabus—what did Kalidasa say in Raghuvamsha 1.2?",
            "My technical ambitions feel too vast for my current ability and imposter syndrome holds me back.",
            "How does Kalidasa metaphor of a tiny raft crossing the sea help anxious beginners start anyway?",
        ],
        "te": [
            "పెద్ద సిలబస్ ఒక మహాసముద్రంలా ఉంది, నా ప్రయత్నం చిన్న తెప్పలా అనిపిస్తోంది—కాళిదాసు రఘువంశం 1.2 ఏమి చెబుతుంది?",
            "గొప్ప లక్ష్యాన్ని చూసి భయం మరియు ఆత్మన్యూనత కలిగినప్పుడు ఎలా ప్రారంభించాలి?",
            "సముద్రాన్ని చిన్న పడవతో దాటే కాళిదాసు ఉదాహరణ విద్యార్థులకు ఏ ధైర్యం ఇస్తుంది?",
        ],
        "hi": [
            "मेरा पाठ्यक्रम विशाल समुद्र जैसा है और मेरी क्षमता छोटी नाव जैसी लगती है—रघुवंश 1.2 क्या सिखाता है?",
            "बड़े लक्ष्य के सामने कमज़ोरी या इम्पोस्टर सिंड्रोम महसूस हो तो शुरुआत कैसे करें?",
            "छोटी नौका से सागर पार करने की कालिदास की उपमा विद्यार्थियों को क्या प्रेरणा देती है?",
        ],
    },
    {
        "group_id": "grp_m4_gita_titiksha_2_14_and_2_50",
        "themes": ["anxiety_overthinking", "grief", "procrastination"],
        "pos_story": "story_gita_equanimity_2_14_and_2_50",
        "pos_verses": ["bg_02_014", "bg_02_050", "bg_03_008"],
        "hard_neg_stories": ["story_arjuna_despair_kurukshetra", "story_spiritual_clarity_bhakti_karma_jnana"],
        "hard_neg_verses": ["bg_02_047", "bg_09_026"],
        "en": [
            "How does Bhagavad Gita 2.14 teach enduring painful emotional waves like seasonal heat and cold?",
            "I oscillate between burnout and laziness; how does Yogah Karmasu Kaushalam (2.50) balance steady effort?",
            "Why does Krishna say action is better than inaction in Gita 3.8 when feelings fluctuate?",
        ],
        "te": [
            "సుఖదుఃఖాలను వేడి-చలిలా ఓపికతో సహించమని భగవద్గీత 2.14 ఏమి బోధిస్తోంది?",
            "పనుల్లో వాయిదా లేకుండా యోగః కర్మసు కౌశలం (గీత 2.50) ఎలా సహాయపడుతుంది?",
            "మనస్సు అస్థిరంగా ఉన్నప్పుడు కూడా కర్తవ్యం చేయాలని గీత 3.8 ఎందుకు చెబుతుంది?",
        ],
        "hi": [
            "सुख-दुःख को सर्दी-गर्मी की तरह अस्थायी मानकर सहने के लिए गीता 2.14 क्या सिखाती है?",
            "योगः कर्मसु कौशलम् (गीता 2.50) और नियमित कर्म (गीता 3.8) आलस्य से कैसे बचाते हैं?",
            "उतार-चढ़ाव के बीच भी शांत कुशलता से अपना कर्तव्य कैसे निभाएँ?",
        ],
    },
    {
        "group_id": "grp_m5_disambiguate_grief_non_finance",
        "themes": ["grief", "loneliness"],
        "pos_story": "story_lakshmana_encourages_rama_pampa",
        "pos_verses": ["vr_04_001_121", "mb_03_313_116"],
        "hard_neg_stories": ["story_nala_damayanti_integrity", "story_raghuvamsha_dilipa_purposeful_wealth"],
        "hard_neg_verses": ["mb_01_056_033", "km_ragh_01_007"],
        "en": [
            "I am grieving a painful personal loss and feel completely heartbroken—not about money, just missing someone dear.",
            "After bereavement and emotional loss I have zero strength to move forward.",
            "Losing someone beloved left an ache in my heart; which authentic episode heals sorrow cleanly?",
        ],
        "te": [
            "ప్రియమైన వారిని కోల్పోయిన నష్టం మరియు దుఃఖంతో నా హృదయం బరువెక్కింది.",
            "ఆత్మీయుల వియోగ బాధ నుండి బయటపడి మనోధైర్యం పొందడానికి ఏ కథ సహాయపడుతుంది?",
            "ఆర్థిక విషయం కాదు—ఆత్మీయుల నష్టం వల్ల కలిగిన దుఃఖాన్ని ఎలా తట్టుకోవాలి?",
        ],
        "hi": [
            "किसी प्रियजन को खोने के गहरे शोक और दुःख से मेरा मन टूट गया है।",
            "आत्मीय व्यक्ति के वियोग और भावनात्मक क्षति के समय किस कथा से सहारा मिलता है?",
            "दुःख और शोक के कारण आगे बढ़ने की शक्ति नहीं बची है, कृपया मार्गदर्शन दें।",
        ],
    },
    {
        "group_id": "grp_m5_disambiguate_anger_control",
        "themes": ["anger", "relationship_difficulties"],
        "pos_story": "story_krodha_chain_gita",
        "pos_verses": ["bg_02_062", "bg_02_063", "bg_16_002"],
        "hard_neg_stories": ["story_spiritual_clarity_bhakti_karma_jnana", "story_bhishma_utthana_satya_shanti"],
        "hard_neg_verses": ["bg_09_026", "bg_07_016"],
        "en": [
            "I get angry easily and yell at people I love—how do I break the chain of frustration before regretting it?",
            "Short-tempered outbursts ruin peace in my relationships; what did Krishna explain about anger darkening wisdom?",
            "I feel irritated quickly at small mistakes and snap at people who care about me.",
        ],
        "te": [
            "చిన్న విషయాలకే కోపంతో అరుస్తున్నాను, ఆ తర్వాత ఆప్తులను బాధపెట్టానని పశ్చాత్తాపపడుతున్నాను.",
            "కోపం వల్ల వివేకం ఎలా నశిస్తుందో భగవద్గీత 2.62-63 శ్లోకాలు ఏమి వివరిస్తున్నాయి?",
            "కుటుంబం మరియు మిత్రులపై తరచూ కోపం రాకుండా మనస్సును ఎలా నియంత్రించుకోవాలి?",
        ],
        "hi": [
            "मुझे बहुत जल्दी गुस्सा आ जाता है और मैं अपनों पर चिल्ला पड़ता हूँ।",
            "क्रोध से विवेक नष्ट होने की श्रृंखला के बारे में गीता 2.62-63 क्या समझाती है?",
            "छोटी-छोटी बातों पर चिढ़ और क्रोध के आवेग को कैसे रोकें?",
        ],
    },
    {
        "group_id": "grp_m5_peer_comparison_perseverance",
        "themes": ["fear_of_failure", "career_confusion", "jealousy"],
        "pos_story": "story_hanuman_anirveda_lanka",
        "pos_verses": ["vr_05_012_010"],
        "hard_neg_stories": ["story_karna_loyalty_dilemma_krishna", "story_maricha_counsel_ravana"],
        "hard_neg_verses": ["mb_05_139_012"],
        "en": [
            "I work very hard, yet my classmates are getting jobs and I fear I am failing behind everyone.",
            "Seeing friends earn offers while I still struggle makes me anxious about failure—what story inspires steady resilience?",
            "How can I overcome peer comparison fear after repeated unsuccessful job applications?",
        ],
        "te": [
            "నేను ఎంత కష్టపడినా నా స్నేహితులకు ఉద్యోగాలు వస్తున్నాయి, నాకు మాత్రం ఫలితం రాక భయంగా ఉంది.",
            "తోటివారు ముందుకు వెళ్తుంటే నా ఆత్మవిశ్వాసం తగ్గిపోతోంది—ఏ కథ నాకు ధైర్యాన్ని ఇస్తుంది?",
            "పలు ప్రయత్నాల తర్వాత కూడా విజయం రాక పోలికతో ఆందోళన పడుతున్నాను.",
        ],
        "hi": [
            "मैं बहुत मेहनत कर रहा हूँ लेकिन मेरे दोस्तों को नौकरी मिल रही है और मुझे असफलता का डर है।",
            "साथियों की सफलता देखकर मैं निराश हो रहा हूँ—धैर्य और प्रयास बनाए रखने की कौन-सी कथा है?",
            "लगातार अस्वीकृति के बाद तुलना और असफलता के भय से कैसे बाहर निकलें?",
        ],
    },
    {
        "group_id": "grp_m5_negation_loneliness_not_angry",
        "themes": ["loneliness", "spiritual_confusion"],
        "pos_story": "story_sita_integrity_ashoka_vatika",
        "pos_verses": ["vr_05_021_003"],
        "hard_neg_stories": ["story_krodha_chain_gita", "story_kama_krodha_lobha_restraint"],
        "hard_neg_verses": ["bg_02_062", "bg_16_021"],
        "en": [
            "I am not angry at anyone and have no financial trouble—I just feel deeply isolated and alone in a new city.",
            "Staying firm in values while feeling lonely and unsupported without resentment toward peers.",
            "When I feel left alone far from family, how did Sita keep inner dignity intact?",
        ],
        "te": [
            "నాకు ఎవరిమీదా కోపం లేదు, ఆర్థిక ఇబ్బంది లేదు—కొత్త నగరంలో చాలా ఒంటరిగా అనిపిస్తోంది.",
            "కుటుంబానికి దూరంగా ఒంటరిగా ఉన్నప్పుడు సీతమ్మ మనోధైర్యాన్ని ఎలా నిలుపుకుంది?",
            "ఇతరులపై కోపం పెంచుకోకుండా ఒంటరితనాన్ని ఆత్మస్థైర్యంతో ఎలా ఎదుర్కోవాలి?",
        ],
        "hi": [
            "मुझे किसी से गुस्सा नहीं है और न ही पैसों की समस्या है—बस नए शहर में बहुत अकेलापन लग रहा है।",
            "परिवार से दूर अकेलेपन के बीच भी सीता माता ने अपनी आंतरिक गरिमा कैसे बनाए रखी?",
            "अकेले रहते हुए बिना किसी द्वेष के आत्मबल कैसे स्थिर रखें?",
        ],
    },
]


def build_v2_annotations() -> dict:
    v1_path = PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v1.jsonl"
    v2_path = PROJECT_ROOT / "data" / "annotations" / "retrieval_annotations_v2.jsonl"
    records = load_annotations(v1_path)
    idx = len(records) + 1

    for grp in _V2_EXTRA_GROUPS:
        for lang in ("en", "te", "hi"):
            for query in grp[lang]:
                records.append(
                    {
                        "example_id": f"ann_{idx:04d}",
                        "paraphrase_group_id": grp["group_id"],
                        "language": lang,
                        "user_query": query,
                        "themes": grp["themes"],
                        "positive_story_id": grp["pos_story"],
                        "positive_verse_ids": grp["pos_verses"],
                        "hard_negative_story_ids": grp["hard_neg_stories"],
                        "hard_negative_verse_ids": grp["hard_neg_verses"],
                        "annotation_status": "reviewed_milestone5_v2",
                        "reviewer": "ARM SWADHYAYA AI Milestone 5 Curated Set",
                    }
                )
                idx += 1

    v2_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    splits = split_without_paraphrase_leakage(records, seed=42)
    verify_no_leakage(splits.train, splits.val, splits.test)
    return {
        "total_records": len(records),
        "total_groups": len({r["paraphrase_group_id"] for r in records}),
        "train": len(splits.train),
        "val": len(splits.val),
        "test": len(splits.test),
        "output_path": str(v2_path),
    }


if __name__ == "__main__":
    print(json.dumps(build_v2_annotations(), indent=2))
