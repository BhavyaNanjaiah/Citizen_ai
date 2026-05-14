const session = {
  id: crypto.randomUUID(),
  userType: "citizen",
  module: "module_1",
  language: "english",
  location: "",
  task: "hospital",
};

const SARVAM_PROXY_BASE = "/api/sarvam";

let facilities = [
  {
    name: "Primary Health Centre, Vangal",
    type: "PHC",
    subtype: "Upgraded/Block PHC",
    state: "Tamil Nadu",
    district: "Karur",
    taluk: "",
    village: "Vangal",
    address: "Vangal - 639116",
    pincode: "639116",
    phone: "04324-296937",
    email: "vaangalphc@gmail.com",
    distanceKm: null,
    hours: null,
    source: "Karur District Administration hospital directory",
  },
  {
    name: "CHC Hospital Kampli",
    type: "CHC",
    subtype: "Community Health Center",
    state: "Karnataka",
    district: "Ballari",
    taluk: "Kampli",
    village: "Kampli",
    address: "Near Maremma Temple, Ballari - 583132",
    pincode: "583132",
    phone: "08394-250699",
    email: "mophckampli@gmail.com",
    distanceKm: null,
    hours: null,
    source: "Ballari District Administration hospital directory",
  },
  {
    name: "District Hospital Ballari",
    type: "District Hospital",
    subtype: "District Hospital",
    state: "Karnataka",
    district: "Ballari",
    taluk: "Ballari",
    village: "Ballari",
    address: "Anantapur Road, Ballari",
    pincode: "",
    phone: "08392-275255",
    email: "ballarids@gmail.com",
    distanceKm: null,
    hours: null,
    source: "Ballari District Administration hospital directory",
  },
];

const messages = {
  english: {
    location: "Please tell me your village or taluk.",
    schemeQuestion:
      "Please tell me your ration card type, annual family income, state, and whether your family is SECC listed.",
    appointmentQuestion: "Please tell me the facility, department, and preferred date.",
    out:
      "I can only help with hospitals, health schemes, appointments, and maternal health. For anything else, please call 104 or visit your nearest PHC.",
    hmUnavailable:
      "HMIS is unavailable, so I cannot confirm the appointment now. Please visit your nearest PHC with your Aadhaar card or call 104.",
    maternal:
      "Under NHM programme guidance, please complete your ANC checkup on the date given by your PHC. Would you like me to remind you 2 days before?",
  },
  tamil: {
    location: "தயவு செய்து உங்கள் கிராமம் அல்லது தாலுகாவை சொல்லுங்கள்.",
    schemeQuestion:
      "தயவு செய்து ரேஷன் கார்டு வகை, ஆண்டு குடும்ப வருமானம், மாநிலம், மற்றும் SECC பட்டியலில் உள்ளீர்களா என்பதை சொல்லுங்கள்.",
    appointmentQuestion: "தயவு செய்து மருத்துவமனை, துறை, மற்றும் விரும்பும் தேதியை சொல்லுங்கள்.",
    out:
      "நான் மருத்துவமனைகள், சுகாதார திட்டங்கள், முன்பதிவுகள், மற்றும் தாய் நலன் பற்றி மட்டுமே உதவ முடியும். மற்ற விஷயங்களுக்கு 104-க்கு அழைக்கவும் அல்லது அருகிலுள்ள PHC-க்கு செல்லவும்.",
    hmUnavailable:
      "HMIS இணைப்பு இல்லாததால் இப்போது முன்பதிவை உறுதி செய்ய முடியவில்லை. தயவு செய்து உங்கள் ஆதார் அட்டையுடன் அருகிலுள்ள PHC-க்கு செல்லுங்கள் அல்லது 104-க்கு அழைக்கவும்.",
    maternal:
      "NHM திட்ட வழிகாட்டுதலின்படி, கர்ப்ப கால ANC பரிசோதனையை உங்கள் PHC கூறிய தேதியில் தவறாமல் செய்யுங்கள். அடுத்த பரிசோதனைக்கு 2 நாட்களுக்கு முன் நினைவூட்ட வேண்டுமா?",
  },
  kannada: {
    location: "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಗ್ರಾಮ ಅಥವಾ ತಾಲ್ಲೂಕನ್ನು ತಿಳಿಸಿ.",
    schemeQuestion:
      "ದಯವಿಟ್ಟು ರೇಷನ್ ಕಾರ್ಡ್ ಪ್ರಕಾರ, ವಾರ್ಷಿಕ ಕುಟುಂಬ ಆದಾಯ, ರಾಜ್ಯ, ಮತ್ತು ನಿಮ್ಮ ಕುಟುಂಬ SECC ಪಟ್ಟಿಯಲ್ಲಿದೆಯೇ ಎಂದು ತಿಳಿಸಿ.",
    appointmentQuestion: "ದಯವಿಟ್ಟು ಆಸ್ಪತ್ರೆ, ವಿಭಾಗ, ಮತ್ತು ಬೇಕಾದ ದಿನಾಂಕವನ್ನು ತಿಳಿಸಿ.",
    out:
      "ನಾನು ಆಸ್ಪತ್ರೆಗಳು, ಆರೋಗ್ಯ ಯೋಜನೆಗಳು, ಅಪಾಯಿಂಟ್ಮೆಂಟ್‌ಗಳು, ಮತ್ತು ತಾಯಿ ಆರೋಗ್ಯದ ಬಗ್ಗೆ ಮಾತ್ರ ಸಹಾಯ ಮಾಡಬಹುದು. ಇತರ ವಿಷಯಗಳಿಗೆ 104-ಕ್ಕೆ ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ PHC-ಗೆ ಭೇಟಿ ನೀಡಿ.",
    hmUnavailable:
      "HMIS ಸಂಪರ್ಕ ಲಭ್ಯವಿಲ್ಲದ ಕಾರಣ ಈಗ ಅಪಾಯಿಂಟ್ಮೆಂಟ್ ದೃಢೀಕರಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಆಧಾರ್ ಕಾರ್ಡ್ ಜೊತೆಗೆ ಹತ್ತಿರದ PHC-ಗೆ ಭೇಟಿ ನೀಡಿ ಅಥವಾ 104-ಕ್ಕೆ ಕರೆ ಮಾಡಿ.",
    maternal:
      "NHM ಕಾರ್ಯಕ್ರಮ ಮಾರ್ಗಸೂಚಿಯ ಪ್ರಕಾರ, ಗರ್ಭಾವಸ್ಥೆಯ ANC ತಪಾಸಣೆಯನ್ನು ನಿಮ್ಮ PHC ತಿಳಿಸಿದ ದಿನಾಂಕದಲ್ಲಿ ತಪ್ಪದೆ ಮಾಡಿಸಿ. ಮುಂದಿನ ತಪಾಸಣೆಗೆ 2 ದಿನ ಮೊದಲು ನೆನಪಿಸಬೇಕೇ?",
  },
};

const keywords = {
  appointment: [
    "appointment",
    "opd",
    "booking",
    "book",
    "slot",
    "ನೇಮಕಾತಿ",
    "ಅಪಾಯಿಂಟ್ಮೆಂಟ್",
    "முன்பதிவு",
    "அப்பாயிண்ட்மென்ட்",
  ],
  maternal: [
    "pregnancy",
    "pregnant",
    "anc",
    "immunization",
    "vaccine",
    "child",
    "jsy",
    "pmmvy",
    "ಗರ್ಭ",
    "ಲಸಿಕೆ",
    "கர்ப்ப",
    "தடுப்பூசி",
  ],
  scheme: [
    "scheme",
    "ayushman",
    "pmjay",
    "cmchis",
    "insurance",
    "benefit",
    "ಯೋಜನೆ",
    "ஆயுஷ்மான்",
    "திட்டம்",
  ],
  hospital: [
    "hospital",
    "phc",
    "clinic",
    "treatment",
    "doctor",
    "where",
    "ಆಸ್ಪತ್ರೆ",
    "ಚಿಕಿತ್ಸೆ",
    "மருத்துவமனை",
    "சிகிச்சை",
  ],
};

const chatLog = document.querySelector("#chatLog");
const chatForm = document.querySelector("#chatForm");
const userInput = document.querySelector("#userInput");
const sarvamKeyInput = document.querySelector("#sarvamKeyInput");
const saveSarvamKey = document.querySelector("#saveSarvamKey");
const clearSarvamKey = document.querySelector("#clearSarvamKey");
const sarvamLanguageInput = document.querySelector("#sarvamLanguageInput");
const sarvamSpeakerInput = document.querySelector("#sarvamSpeakerInput");
const apiStatus = document.querySelector("#apiStatus");
const audioInput = document.querySelector("#audioInput");
const transcribeAudio = document.querySelector("#transcribeAudio");
const startRecording = document.querySelector("#startRecording");
const stopRecording = document.querySelector("#stopRecording");
const recordingStatus = document.querySelector("#recordingStatus");
const speakLast = document.querySelector("#speakLast");
const translateLast = document.querySelector("#translateLast");
const liveAnswerInput = document.querySelector("#liveAnswerInput");
const villageInput = document.querySelector("#villageInput");
const facilityTypeInput = document.querySelector("#facilityTypeInput");
const schemeInput = document.querySelector("#schemeInput");
const stateInput = document.querySelector("#stateInput");
const cardInput = document.querySelector("#cardInput");
const incomeInput = document.querySelector("#incomeInput");
const seccInput = document.querySelector("#seccInput");
const appointmentFacilityInput = document.querySelector("#appointmentFacilityInput");
const departmentInput = document.querySelector("#departmentInput");
const dateInput = document.querySelector("#dateInput");
const maternalTopicInput = document.querySelector("#maternalTopicInput");
const weeksInput = document.querySelector("#weeksInput");
const reminderInput = document.querySelector("#reminderInput");
const languageState = document.querySelector("#languageState");
const logCount = document.querySelector("#logCount");
let lastAssistantResponse = "";
let mediaRecorder = null;
let recordedChunks = [];
let recordingStream = null;

document.querySelector("#sessionId").textContent = `Session ${session.id}`;

function detectLanguage(text) {
  if (/[\u0b80-\u0bff]/.test(text)) return "tamil";
  if (/[\u0c80-\u0cff]/.test(text)) return "kannada";
  return "english";
}

function classifyTask(text) {
  const lowered = text.toLowerCase();
  return Object.entries(keywords).find(([, list]) =>
    list.some((keyword) => lowered.includes(keyword.toLowerCase())),
  )?.[0];
}

function extractLocation(text) {
  const match = text.match(/\b(?:from|in|near|village|taluk|district)\s+([a-zA-Z ]{3,40})/i);
  return match ? match[1].trim() : "";
}

function facilityHaystack(facility) {
  return [
    facility.name,
    facility.type,
    facility.subtype,
    facility.state,
    facility.district,
    facility.taluk,
    facility.village,
    facility.address,
    facility.pincode,
  ]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
}

function typeMatches(facility, requestedType) {
  const type = `${facility.type || ""} ${facility.subtype || ""}`.toLowerCase();
  if (requestedType === "Nearest available") return true;
  if (requestedType === "District hospital") return type.includes("district");
  if (requestedType === "PHC") return type.includes("phc") || type.includes("primary health");
  if (requestedType === "CHC") return type.includes("chc") || type.includes("community health");
  return true;
}

function rankFacility(facility, query, requestedType) {
  const haystack = facilityHaystack(facility);
  const tokens = query.split(/\s+/).filter((token) => token.length > 2);
  const matchScore = tokens.reduce((score, token) => score + (haystack.includes(token) ? 1 : 0), 0);
  const exactPlaceScore = [facility.village, facility.taluk, facility.district, facility.pincode]
    .filter(Boolean)
    .some((value) => value.toLowerCase() === query)
    ? 5
    : 0;
  const typeScore = typeMatches(facility, requestedType) ? 3 : 0;
  return matchScore + exactPlaceScore + typeScore;
}

function nearestFacility(locationQuery) {
  const normalized = locationQuery.trim().toLowerCase();
  const requestedType = facilityTypeInput.value;
  if (!normalized) return null;

  const ranked = facilities
    .map((facility) => ({ facility, score: rankFacility(facility, normalized, requestedType) }))
    .filter((item) => item.score > 0 && (typeMatches(item.facility, requestedType) || requestedType === "Nearest available"))
    .sort((left, right) => right.score - left.score);

  if (ranked.length > 0) return ranked[0].facility;

  const anyTypeRanked = facilities
    .map((facility) => ({ facility, score: rankFacility(facility, normalized, "Nearest available") }))
    .filter((item) => item.score > 0)
    .sort((left, right) => right.score - left.score);

  return anyTypeRanked[0]?.facility || null;
}

function parseIncomeLakh(text) {
  const lakhMatch = text.match(/\b([0-9]+(?:\.[0-9]+)?)\s*(?:lakh|lac|lakhs|l)\b/i);
  if (lakhMatch) return Number(lakhMatch[1]);
  const rupeeMatch = text.match(/\b([0-9]{5,7})\b/);
  if (rupeeMatch) return Number(rupeeMatch[1]) / 100000;
  return Number(incomeInput.value || 0) / 100000;
}

function hospitalResponse(input) {
  const formLocation = villageInput.value.trim();
  session.location = extractLocation(input) || formLocation || session.location;
  if (!session.location) return messages[session.language].location;

  const facility = nearestFacility(session.location);
  if (!facility) {
    if (session.language === "tamil") {
      return `இந்த இடத்திற்கான அரசு மருத்துவமனை பதிவு உள்ளூர் தரவுத்தளத்தில் இல்லை. தயவு செய்து அருகிலுள்ள PHC-க்கு செல்லுங்கள் அல்லது 104-க்கு அழைக்கவும்.`;
    }
    if (session.language === "kannada") {
      return `ಈ ಸ್ಥಳಕ್ಕೆ ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಯ ದಾಖಲೆ ಸ್ಥಳೀಯ ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ಇಲ್ಲ. ದಯವಿಟ್ಟು ಹತ್ತಿರದ PHC-ಗೆ ಭೇಟಿ ನೀಡಿ ಅಥವಾ 104-ಕ್ಕೆ ಕರೆ ಮಾಡಿ.`;
    }
    return `I do not have a verified facility record for ${session.location} in the local database. Please contact your nearest PHC or call 104.`;
  }
  const place = [facility.village, facility.taluk, facility.district, facility.state].filter(Boolean).join(", ");
  if (session.language === "tamil") {
    const distanceText = facility.distanceKm == null
      ? "சரிபார்க்கப்பட்ட ஆதாரத்தில் தூரம் இல்லை"
      : `${session.location} இலிருந்து ${facility.distanceKm} கி.மீ.`;
    const hoursText = facility.hours || "சரிபார்க்கப்பட்ட ஆதாரத்தில் செயல்படும் நேரம் இல்லை";
    const contactText = facility.phone ? ` தொடர்புக்கு: ${facility.phone}.` : "";
    return `உங்கள் அருகிலுள்ள ${facility.type} ${facility.name}, ${place} பகுதியில் உள்ளது; ${distanceText}. ${hoursText}.${contactText}`;
  }
  if (session.language === "kannada") {
    const distanceText = facility.distanceKm == null
      ? "ಪರಿಶೀಲಿಸಿದ ಮೂಲದಲ್ಲಿ ದೂರ ಲಭ್ಯವಿಲ್ಲ"
      : `${session.location} ಇಂದ ${facility.distanceKm} ಕಿ.ಮೀ.`;
    const hoursText = facility.hours || "ಪರಿಶೀಲಿಸಿದ ಮೂಲದಲ್ಲಿ ಕಾರ್ಯ ಸಮಯ ಲಭ್ಯವಿಲ್ಲ";
    const contactText = facility.phone ? ` ಸಂಪರ್ಕ: ${facility.phone}.` : "";
    return `ನಿಮ್ಮ ಹತ್ತಿರದ ${facility.type} ${facility.name}, ${place} ನಲ್ಲಿ ಇದೆ; ${distanceText}. ${hoursText}.${contactText}`;
  }
  const distanceText = facility.distanceKm == null ? "distance is not available in the verified source" : `${facility.distanceKm} km from ${session.location}`;
  const hoursText = facility.hours || "operating hours are not available in the verified source";
  const contactText = facility.phone ? ` Contact: ${facility.phone}.` : "";
  return `Your nearest ${facility.type} is ${facility.name} in ${place}; ${distanceText}. ${hoursText}.${contactText}`;
}

function schemeResponse(input) {
  const text = input.toLowerCase();
  const income = parseIncomeLakh(input);
  const state = stateInput.value;
  const seccListed = seccInput.checked || ["secc", "listed", "yes", "ஆம்", "ಹೌದು"].some((word) => text.includes(word));
  const tamilNadu = state === "Tamil Nadu" || text.includes("tamil nadu") || text.includes("தமிழ்நாடு");
  const mentionsCmchis = text.includes("cmchis") || text.includes("முதல்வர்");
  const mentionsPmjay = text.includes("pmjay") || text.includes("ayushman") || text.includes("ஆயுஷ்மான்");
  const hasMinimumInputs = cardInput.value !== "Unknown" && incomeInput.value && state;

  if (!hasMinimumInputs && !mentionsCmchis && !mentionsPmjay) {
    return messages[session.language].schemeQuestion;
  }

  let eligible;
  let scheme;
  if (mentionsCmchis) {
    eligible = tamilNadu;
    scheme = "CMCHIS";
  } else {
    eligible = income < 2.5 && seccListed;
    scheme = "AB-PMJAY";
  }

  if (session.language === "tamil") {
    const status = eligible ? "தகுதியானவர்" : "தகுதியற்றவர்";
    const action = scheme === "CMCHIS"
      ? "அருகிலுள்ள அரசு இணைந்த மருத்துவமனைக்கு ரேஷன் கார்டு மற்றும் ஆதார் அட்டையுடன் செல்லுங்கள்"
      : "அருகிலுள்ள PMJAY உதவி மையத்திற்கு ஆதார் அட்டை மற்றும் ரேஷன் கார்டுடன் செல்லுங்கள்";
    return `NHM திட்ட வழிகாட்டுதலின்படி, நீங்கள் ${scheme} திட்டத்திற்கு ${status}. உங்கள் அடுத்த படி: ${action}.`;
  }

  if (session.language === "kannada") {
    const status = eligible ? "ಅರ್ಹರಾಗಿದ್ದೀರಿ" : "ಅರ್ಹರಾಗಿಲ್ಲ";
    const action = scheme === "CMCHIS"
      ? "ಹತ್ತಿರದ ಸರ್ಕಾರಿ empanelled ಆಸ್ಪತ್ರೆಗೆ ರೇಷನ್ ಕಾರ್ಡ್ ಮತ್ತು ಆಧಾರ್ ಕಾರ್ಡ್ ಜೊತೆಗೆ ಭೇಟಿ ನೀಡಿ"
      : "ಹತ್ತಿರದ PMJAY ಸಹಾಯ ಕೌಂಟರ್‌ಗೆ ಆಧಾರ್ ಕಾರ್ಡ್ ಮತ್ತು ರೇಷನ್ ಕಾರ್ಡ್ ಜೊತೆಗೆ ಭೇಟಿ ನೀಡಿ";
    return `NHM ಕಾರ್ಯಕ್ರಮ ಮಾರ್ಗಸೂಚಿಯ ಪ್ರಕಾರ, ನೀವು ${scheme} ಯೋಜನೆಗೆ ${status}. ನಿಮ್ಮ ಮುಂದಿನ ಹಂತ: ${action}.`;
  }

  const status = eligible ? "are" : "are not";
  const action = scheme === "CMCHIS"
    ? "visit the nearest government empanelled hospital with your ration card and Aadhaar card"
    : "visit the nearest PMJAY help desk with your Aadhaar card and ration card";
  return `Based on NHM programme guidance and what you told me, you ${status} eligible for ${scheme}. Your next step is to ${action}.`;
}

function appointmentResponse(input) {
  const text = input.toLowerCase();
  const hasFacility = ["hospital", "phc", "chc", "clinic", "மருத்துவமனை", "ಆಸ್ಪತ್ರೆ"].some((word) =>
    text.includes(word),
  );
  const hasDepartment = ["general", "medicine", "opd", "obg", "pediatrics", "fever", "துறை", "ವಿಭಾಗ"].some((word) =>
    text.includes(word),
  );
  const hasDate = /\b(today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|\d{1,2}[/-]\d{1,2}|\d{4}-\d{2}-\d{2})\b/i.test(
    text,
  );
  if (!hasFacility || !hasDepartment || !hasDate) return messages[session.language].appointmentQuestion;
  return messages[session.language].hmUnavailable;
}

function maternalResponse() {
  const weeks = Number(weeksInput.value || 0);
  const topics = {
    english: {
      "ANC checkup": "ANC checkup",
      "Child immunization": "child immunization",
      "JSY benefit": "JSY benefit",
      "PMMVY instalment": "PMMVY instalment",
    },
    tamil: {
      "ANC checkup": "ANC பரிசோதனை",
      "Child immunization": "குழந்தை தடுப்பூசி",
      "JSY benefit": "JSY நலன்",
      "PMMVY instalment": "PMMVY தவணை",
    },
    kannada: {
      "ANC checkup": "ANC ತಪಾಸಣೆ",
      "Child immunization": "ಮಕ್ಕಳ ಲಸಿಕೆ",
      "JSY benefit": "JSY ಸೌಲಭ್ಯ",
      "PMMVY instalment": "PMMVY ಕಂತು",
    },
  };
  const topic = topics[session.language][maternalTopicInput.value];

  if (session.language === "tamil") {
    const reminderText = reminderInput.checked
      ? "2 நாட்களுக்கு முன் நினைவூட்ட வேண்டுமா?"
      : "நினைவூட்டலுக்கு அருகிலுள்ள PHC-க்கு செல்லுங்கள் அல்லது 104-க்கு அழைக்கவும்.";
    return `NHM திட்ட வழிகாட்டுதலின்படி, ${topic} தொடர்பான உங்கள் அடுத்த பரிசோதனை ${weeks} வாரங்களில் உள்ளது. ${reminderText}`;
  }
  if (session.language === "kannada") {
    const reminderText = reminderInput.checked
      ? "2 ದಿನಗಳ ಮೊದಲು ನೆನಪಿಸಬೇಕೇ?"
      : "ನೆನಪಿನ ಸಹಾಯಕ್ಕಾಗಿ ಹತ್ತಿರದ PHC-ಗೆ ಭೇಟಿ ನೀಡಿ ಅಥವಾ 104-ಕ್ಕೆ ಕರೆ ಮಾಡಿ.";
    return `NHM ಕಾರ್ಯಕ್ರಮ ಮಾರ್ಗಸೂಚಿಯ ಪ್ರಕಾರ, ${topic} ಸಂಬಂಧಿಸಿದ ನಿಮ್ಮ ಮುಂದಿನ ತಪಾಸಣೆ ${weeks} ವಾರಗಳಲ್ಲಿ ಇದೆ. ${reminderText}`;
  }
  const reminderText = reminderInput.checked
    ? "Would you like me to remind you 2 days before?"
    : "Please contact your nearest PHC or call 104 for reminder support.";
  return `Your next ${topic} visit is due in ${weeks} weeks under NHM programme guidance. ${reminderText}`;
}

function handleInput(input) {
  session.language = detectLanguage(input);
  languageState.textContent = session.language[0].toUpperCase() + session.language.slice(1);
  const task = classifyTask(input) || session.task;

  if (task === "hospital") return hospitalResponse(input);
  if (task === "scheme") return schemeResponse(input);
  if (task === "appointment") return appointmentResponse(input);
  if (task === "maternal") return maternalResponse();
  return messages[session.language].out;
}

function appendMessage(role, text, extraClass = "") {
  const message = document.createElement("div");
  message.className = `message ${role} ${extraClass}`.trim();
  const meta = document.createElement("span");
  meta.className = "message-meta";
  meta.textContent = role === "citizen" ? "Citizen" : "Aarogya";
  message.append(meta, document.createTextNode(text));
  chatLog.append(message);
  chatLog.scrollTop = chatLog.scrollHeight;
  return message;
}

function removeMessage(message) {
  if (message && message.parentElement) {
    message.remove();
  }
}

function saveLog(userText, responseText) {
  const logs = JSON.parse(localStorage.getItem("aarogya-ui-logs") || "[]");
  const record = {
    timestamp: new Date().toISOString(),
    session_id: session.id,
    user_type: session.userType,
    module_used: session.module,
    detected_language: session.language,
    location: session.location,
    user_input: userText,
    response: responseText,
  };
  logs.push(record);
  localStorage.setItem("aarogya-ui-logs", JSON.stringify(logs));
  logCount.textContent = String(logs.length);

  fetch("/api/log", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(record),
  }).catch(() => {
    // Local storage remains the offline fallback if backend logging fails.
  });
}

async function submitText(text) {
  const value = text.trim();
  if (!value) return;
  appendMessage("citizen", value);
  const structuredResponse = handleInput(value);
  let response = localLivelyResponse(structuredResponse);
  let thinkingMessage = null;

  if (liveAnswerInput.checked && hasSarvamAccess()) {
    thinkingMessage = appendMessage("assistant", "Thinking with Sarvam Chat...", "thinking");
    try {
      response = await sarvamChatAnswer(value, structuredResponse, classifyTask(value) || session.task);
    } catch (error) {
      response = `${localLivelyResponse(structuredResponse)} Using safe local response because live Sarvam Chat is unavailable.`;
    } finally {
      removeMessage(thinkingMessage);
    }
  }

  appendMessage("assistant", response);
  lastAssistantResponse = response;
  saveLog(value, response);
}

function getSarvamKey() {
  return localStorage.getItem("sarvam-api-key") || "";
}

function hasSarvamAccess() {
  return Boolean(getSarvamKey()) || apiStatus.dataset.serverKey === "available";
}

function updateApiStatus() {
  const hasKey = Boolean(getSarvamKey());
  const hasServerKey = apiStatus.dataset.serverKey === "available";
  apiStatus.textContent = hasKey ? "Key saved" : hasServerKey ? "Server key" : "Not connected";
  sarvamKeyInput.value = hasKey ? "••••••••••••••••" : "";
}

function localLivelyResponse(structuredResponse) {
  if (session.language === "tamil") {
    return `${structuredResponse} உதவி தேவைப்பட்டால், அருகிலுள்ள PHC அல்லது 104-ஐ தொடர்பு கொள்ளுங்கள்.`;
  }
  if (session.language === "kannada") {
    return `${structuredResponse} ಹೆಚ್ಚಿನ ಸಹಾಯ ಬೇಕಾದರೆ, ಹತ್ತಿರದ PHC ಅಥವಾ 104-ನ್ನು ಸಂಪರ್ಕಿಸಿ.`;
  }
  return `${structuredResponse} I can help with the next step too, and if anything is unclear, please contact your nearest PHC or call 104.`;
}

async function sarvamRequest(path, options = {}) {
  const key = getSarvamKey();
  const headers = {
    ...(options.headers || {}),
  };

  if (key) {
    headers["api-subscription-key"] = key;
  }

  if (!key) {
    apiStatus.textContent = "Using server key";
  }

  if (!key && apiStatus.dataset.serverKey !== "available") {
    throw new Error("Please paste and save your Sarvam API subscription key first.");
  }

  const response = await fetch(`${SARVAM_PROXY_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Sarvam API error ${response.status}: ${detail || response.statusText}`);
  }

  return response.json();
}

async function loadFacilities() {
  try {
    const response = await fetch("/api/facilities");
    if (!response.ok) return;
    const records = await response.json();
    facilities = records.map((item) => ({
      name: item.name,
      type: item.type,
      subtype: item.subtype,
      state: item.state,
      district: item.district,
      taluk: item.taluk,
      village: item.village,
      address: item.address,
      pincode: item.pincode,
      phone: item.phone,
      email: item.email,
      distanceKm: item.distance_km,
      hours: item.hours,
      source: item.source,
    }));
  } catch {
    // Keep bundled fallback facility data.
  }
}

async function loadHealthStatus() {
  try {
    const response = await fetch("/api/health");
    if (response.ok) {
      const health = await response.json();
      apiStatus.dataset.serverKey = health.sarvam_key_configured ? "available" : "";
      updateApiStatus();
    }
  } catch {
    apiStatus.dataset.serverKey = "";
  }
}

function base64ToBlob(base64, type) {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let index = 0; index < binary.length; index += 1) {
    bytes[index] = binary.charCodeAt(index);
  }
  return new Blob([bytes], { type });
}

async function speakText(text) {
  const result = await sarvamRequest("/text-to-speech", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      text,
      target_language_code: sarvamLanguageInput.value,
      speaker: sarvamSpeakerInput.value,
      model: "bulbul:v3",
    }),
  });

  const audioBase64 = result.audios?.[0] || result.audio;
  if (!audioBase64) {
    throw new Error("Sarvam TTS did not return audio.");
  }

  const audio = new Audio(URL.createObjectURL(base64ToBlob(audioBase64, "audio/wav")));
  await audio.play();
}

async function translateText(text) {
  const result = await sarvamRequest("/translate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      input: text,
      source_language_code: "auto",
      target_language_code: sarvamLanguageInput.value,
      speaker_gender: "Female",
      mode: "formal",
      model: "sarvam-translate:v1",
      enable_preprocessing: true,
    }),
  });

  return result.translated_text || result.output || result.translation || "";
}

async function transcribeSelectedAudio() {
  const file = audioInput.files?.[0];
  if (!file) {
    throw new Error("Please choose an audio file first.");
  }

  const body = new FormData();
  body.append("file", file);
  body.append("model", "saaras:v3");
  body.append("mode", "transcribe");
  body.append("language_code", sarvamLanguageInput.value);

  const result = await sarvamRequest("/speech-to-text", {
    method: "POST",
    body,
  });

  return result.transcript || result.text || "";
}

async function transcribeAudioBlob(blob, filename = "recording.webm") {
  const body = new FormData();
  body.append("file", blob, filename);
  body.append("model", "saaras:v3");
  body.append("mode", "transcribe");
  body.append("language_code", sarvamLanguageInput.value);

  const result = await sarvamRequest("/speech-to-text", {
    method: "POST",
    body,
  });

  return result.transcript || result.text || "";
}

function setRecordingState(isRecording, status) {
  startRecording.disabled = isRecording;
  stopRecording.disabled = !isRecording;
  recordingStatus.textContent = status;
}

async function startMicRecording() {
  if (!navigator.mediaDevices?.getUserMedia) {
    throw new Error("Microphone recording is not supported in this browser.");
  }
  if (location.protocol !== "https:" && location.hostname !== "127.0.0.1" && location.hostname !== "localhost") {
    throw new Error("Microphone access requires HTTPS or localhost.");
  }

  recordingStream = await navigator.mediaDevices.getUserMedia({ audio: true });
  recordedChunks = [];
  const mimeType = MediaRecorder.isTypeSupported("audio/webm") ? "audio/webm" : "";
  mediaRecorder = new MediaRecorder(recordingStream, mimeType ? { mimeType } : undefined);

  mediaRecorder.addEventListener("dataavailable", (event) => {
    if (event.data.size > 0) {
      recordedChunks.push(event.data);
    }
  });

  mediaRecorder.addEventListener("stop", async () => {
    const audioBlob = new Blob(recordedChunks, { type: "audio/webm" });
    recordingStream?.getTracks().forEach((track) => track.stop());
    recordingStream = null;
    mediaRecorder = null;
    setRecordingState(false, "Transcribing...");

    try {
      const transcript = await transcribeAudioBlob(audioBlob);
      if (!transcript) throw new Error("Sarvam STT did not return a transcript.");
      userInput.value = transcript;
      setRecordingState(false, "Transcribed");
      await submitText(transcript);
    } catch (error) {
      setRecordingState(false, "Ready");
      appendMessage("assistant", error.message);
    }
  });

  mediaRecorder.start();
  setRecordingState(true, "Recording...");
}

function stopMicRecording() {
  if (mediaRecorder && mediaRecorder.state === "recording") {
    mediaRecorder.stop();
  }
}

function responseLanguageLabel() {
  if (session.language === "tamil") return "Tamil";
  if (session.language === "kannada") return "Kannada";
  return "English";
}

async function sarvamChatAnswer(userText, structuredResponse, task) {
  const systemPrompt = [
    "You are Aarogya AI, a public healthcare citizen assistant for Tamil Nadu and Karnataka under NHM.",
    "Reply only in the requested language. Keep voice-style answers under 3 short sentences.",
    "You handle only hospital navigation, scheme eligibility, OPD appointment guidance, and maternal/NHM reminders.",
    "Do not diagnose illness. Do not invent medicine names, dosages, eligibility rules, facilities, distances, or appointment confirmations.",
    "Base the final answer only on the provided structured result. If uncertain, tell the user to contact the nearest PHC or call 104.",
    "Always mention NHM when answering protocol, scheme, or maternal-health guidance.",
  ].join(" ");

  const result = await sarvamRequest("/v1/chat/completions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model: "sarvam-30b",
      temperature: 0.35,
      max_tokens: 180,
      messages: [
        { role: "system", content: systemPrompt },
        {
          role: "user",
          content: [
            `Language: ${responseLanguageLabel()}`,
            `Task: ${task}`,
            `Citizen input: ${userText}`,
            `Structured safe result: ${structuredResponse}`,
            "Rewrite the structured result as a warm, natural citizen-facing answer. Do not add new facts.",
          ].join("\n"),
        },
      ],
    }),
  });

  const content = result.choices?.[0]?.message?.content || result.output_text || result.text || "";
  if (!content.trim()) {
    throw new Error("Sarvam Chat did not return a response.");
  }
  return content.trim();
}

function buildTaskInput(task) {
  if (task === "hospital") {
    const level = facilityTypeInput.value === "Nearest available" ? "nearest PHC" : facilityTypeInput.value;
    return `Where is the ${level} from ${villageInput.value || "my village"}?`;
  }

  if (task === "scheme") {
    const secc = seccInput.checked ? "SECC listed yes" : "SECC listed no";
    return `Am I eligible for ${schemeInput.value}? ration card ${cardInput.value}, income ${incomeInput.value}, ${stateInput.value}, ${secc}`;
  }

  if (task === "appointment") {
    const date = dateInput.value || "tomorrow";
    return `I want to book OPD appointment at ${appointmentFacilityInput.value || "PHC"} for ${departmentInput.value} on ${date}`;
  }

  if (task === "maternal") {
    return `I need ${maternalTopicInput.value} help and reminder in ${weeksInput.value || 4} weeks`;
  }

  return "";
}

function setActiveTask(task) {
  session.task = task;
  document.querySelectorAll(".task-button").forEach((item) => {
    item.classList.toggle("active", item.dataset.task === task);
  });
  document.querySelectorAll(".task-card").forEach((item) => {
    item.classList.toggle("active", item.dataset.panel === task);
  });
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  submitText(userInput.value);
  userInput.value = "";
  userInput.focus();
});

document.querySelectorAll(".task-button").forEach((button) => {
  button.addEventListener("click", () => {
    setActiveTask(button.dataset.task);
  });
});

document.querySelectorAll("[data-run-task]").forEach((button) => {
  button.addEventListener("click", () => {
    const task = button.dataset.runTask;
    setActiveTask(task);
    submitText(buildTaskInput(task));
  });
});

document.querySelector("#clearChat").addEventListener("click", () => {
  chatLog.replaceChildren();
});

document.querySelector("#downloadLogs").addEventListener("click", () => {
  const logs = localStorage.getItem("aarogya-ui-logs") || "[]";
  const blob = new Blob([logs], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "aarogya-ui-logs.json";
  anchor.click();
  URL.revokeObjectURL(url);
});

saveSarvamKey.addEventListener("click", () => {
  const value = sarvamKeyInput.value.trim();
  if (!value || value.includes("•")) return;
  localStorage.setItem("sarvam-api-key", value);
  updateApiStatus();
});

clearSarvamKey.addEventListener("click", () => {
  localStorage.removeItem("sarvam-api-key");
  updateApiStatus();
});

speakLast.addEventListener("click", async () => {
  try {
    await speakText(lastAssistantResponse || "Please tell me your village or taluk.");
  } catch (error) {
    appendMessage("assistant", error.message);
  }
});

translateLast.addEventListener("click", async () => {
  try {
    const translated = await translateText(lastAssistantResponse || "Please tell me your village or taluk.");
    if (!translated) throw new Error("Sarvam Translate did not return translated text.");
    appendMessage("assistant", translated);
    lastAssistantResponse = translated;
  } catch (error) {
    appendMessage("assistant", error.message);
  }
});

transcribeAudio.addEventListener("click", async () => {
  try {
    const transcript = await transcribeSelectedAudio();
    if (!transcript) throw new Error("Sarvam STT did not return a transcript.");
    userInput.value = transcript;
    submitText(transcript);
  } catch (error) {
    appendMessage("assistant", error.message);
  }
});

startRecording.addEventListener("click", async () => {
  try {
    await startMicRecording();
  } catch (error) {
    setRecordingState(false, "Ready");
    appendMessage("assistant", error.message);
  }
});

stopRecording.addEventListener("click", () => {
  stopMicRecording();
});

function drawDistrictCanvas() {
  const canvas = document.querySelector("#districtCanvas");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = "#e7f0ea";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.strokeStyle = "#b7cec4";
  ctx.lineWidth = 2;
  for (let x = 28; x < canvas.width; x += 42) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x - 34, canvas.height);
    ctx.stroke();
  }

  ctx.fillStyle = "#cfe2da";
  ctx.beginPath();
  ctx.moveTo(34, 126);
  ctx.bezierCurveTo(64, 68, 94, 56, 129, 76);
  ctx.bezierCurveTo(162, 94, 181, 40, 232, 57);
  ctx.bezierCurveTo(262, 67, 267, 119, 231, 139);
  ctx.bezierCurveTo(177, 167, 91, 161, 34, 126);
  ctx.fill();

  const points = [
    [78, 108, "#167a5b"],
    [136, 82, "#276fb7"],
    [198, 114, "#bd7a24"],
  ];

  points.forEach(([x, y, color]) => {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,0.95)";
    ctx.lineWidth = 3;
    ctx.stroke();
  });

  ctx.fillStyle = "#163e35";
  ctx.font = "700 13px system-ui";
  ctx.fillText("PHC", 63, 137);
  ctx.fillText("CHC", 121, 58);
  ctx.fillText("DH", 188, 144);
}

drawDistrictCanvas();
logCount.textContent = String(JSON.parse(localStorage.getItem("aarogya-ui-logs") || "[]").length);
appendMessage("assistant", "Please tell me your village or taluk.");
lastAssistantResponse = "Please tell me your village or taluk.";
updateApiStatus();
loadHealthStatus();
loadFacilities();
