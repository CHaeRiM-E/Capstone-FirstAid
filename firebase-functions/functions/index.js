

const { onRequest } = require("firebase-functions/v2/https");

const { defineSecret } = require("firebase-functions/params");

const logger = require("firebase-functions/logger");



const { initializeApp } = require("firebase-admin/app");

const { getAuth } = require("firebase-admin/auth");



initializeApp();





const mfdsApiKey = defineSecret("MFDS_API_KEY");



exports.searchMedicine = onRequest(

  {

    region: "asia-northeast3",

    secrets: [mfdsApiKey],

    maxInstances: 2,

    timeoutSeconds: 30,

    cors: false,

  },

  async (req, res) => {

    if (req.method !== "GET") {

      return res.status(405).json({ error: "GET 요청만 가능합니다." });

    }



    const authHeader = req.headers.authorization || "";

    const match = authHeader.match(/^Bearer (.+)$/i);



    if (!match) {

      return res.status(401).json({

        error: "로그인이 필요합니다.",

      });

    }





    try {

      await getAuth().verifyIdToken(match[1]);

    } catch (error) {

      logger.warn("Invalid Firebase authentication token");

      return res.status(401).json({

        error: "로그인 인증이 유효하지 않습니다.",

      });

    }



    const medicineName = String(req.query.name || "").trim();



    if (medicineName.length < 2 || medicineName.length > 100) {

      return res.status(400).json({

        error: "의약품 이름을 2~100자로 입력해 주세요.",

      });

    }



    try {

      const url = new URL(

        "https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService08/getDrugPrdtPrmsnInq08"

      );



      url.searchParams.set("serviceKey", mfdsApiKey.value());

      url.searchParams.set("type", "json");

      url.searchParams.set("pageNo", "1");

      url.searchParams.set("numOfRows", "10");

      url.searchParams.set("item_name", medicineName);



      const response = await fetch(url);



      if (!response.ok) {

  const errorBody = await response.text();



  logger.error("MFDS API request failed", {

    status: response.status,

    responseBody: errorBody.slice(0, 1000),

  });



  return res.status(502).json({

    error: "식약처 API 요청에 실패했습니다.",

  });

}



      const data = await response.json();



      if (data.header?.resultCode !== "00") {

        logger.error("MFDS API error", {

          resultCode: data.header?.resultCode,

        });



        return res.status(502).json({

          error: "식약처 API 조회에 실패했습니다.",

        });

      }



      const rawItems = data.body?.items || [];

      const items = Array.isArray(rawItems) ? rawItems : [rawItems];



      const medicines = items.map((item) => ({

        itemSeq: item.ITEM_SEQ || "",

        name: item.ITEM_NAME || "",

        company: item.ENTP_NAME || "",

        ingredients: item.ITEM_INGR_NAME || "",

        category: item.SPCLTY_PBLC || "",

        imageUrl: item.BIG_PRDT_IMG_URL || "",

      }));



      return res.json({

        success: true,

        totalCount: Number(data.body?.totalCount || 0),

        medicines,

      });

    } catch (error) {

      logger.error("Medicine search failed", error);



      return res.status(500).json({

        error: "의약품 검색 중 오류가 발생했습니다.",

      });

    }

  }

);



/**

 * 식약처 의약품 상세정보 조회

 * GET /getMedicineDetail?itemSeq=품목기준코드

 *

 * Firebase 로그인 필수

 * 기존 searchMedicine, analyzeInjury 함수는 유지

 */

exports.getMedicineDetail = onRequest(

  {

    region: "asia-northeast3",

    secrets: [mfdsApiKey],

    maxInstances: 2,

    timeoutSeconds: 30,

    cors: false,

  },

  async (req, res) => {

    if (req.method !== "GET") {

      return res.status(405).json({

        error: "GET 요청만 가능합니다.",

      });

    }



    const authHeader = req.headers.authorization || "";

    const match = authHeader.match(/^Bearer (.+)$/i);



    if (!match) {

      return res.status(401).json({

        error: "로그인이 필요합니다.",

      });

    }



    try {

      await getAuth().verifyIdToken(match[1]);

    } catch (error) {

      return res.status(401).json({

        error: "로그인 인증이 유효하지 않습니다.",

      });

    }



    const itemSeq = String(req.query.itemSeq || "").trim();



    if (!/^\d{5,20}$/.test(itemSeq)) {

      return res.status(400).json({

        error: "올바른 의약품 품목기준코드가 필요합니다.",

      });

    }



    const requestJson = async (endpoint, params) => {

      const url = new URL(endpoint);



      url.searchParams.set("serviceKey", mfdsApiKey.value());

      url.searchParams.set("type", "json");

      url.searchParams.set("pageNo", "1");

      url.searchParams.set("numOfRows", "1");



      for (const [key, value] of Object.entries(params)) {

        url.searchParams.set(key, value);

      }



      const controller = new AbortController();

      const timer = setTimeout(() => controller.abort(), 12000);



      try {

        const response = await fetch(url, {

          signal: controller.signal,

        });



  if (!response.ok) {

  const errorBody = await response.text();



  logger.error("MFDS_DETAIL_HTTP_ERROR", {

    status: response.status,

    endpoint: url.pathname,

    responseBody: errorBody.slice(0, 1500),

  });



  throw new Error(`MFDS HTTP ${response.status}`);

}

        const data = await response.json();

        logger.info("MFDS_DETAIL_API_RESPONSE", {

  endpoint: url.pathname,

  resultCode: data.header?.resultCode,

  resultMsg: data.header?.resultMsg,

  totalCount: data.body?.totalCount,

  itemCount: Array.isArray(data.body?.items)

    ? data.body.items.length

    : data.body?.items ? 1 : 0,

});



        if (

          data.header?.resultCode != null &&

          String(data.header.resultCode).padStart(2, "0") !== "00"

        ) {

          throw new Error("MFDS resultCode 오류");

        }



        const rawItems = data.body?.items || [];

        return Array.isArray(rawItems)

          ? rawItems

          : [rawItems];

      } finally {

        clearTimeout(timer);

      }

    };



    // HTML 형태의 허가 문서를 읽기 쉬운 텍스트로 변환

    const toPlainText = (value) => {

      if (!value) return "";



      let text =

        typeof value === "string"

          ? value

          : JSON.stringify(value);



      return text

        .replace(/<br\s*\/?>/gi, "\n")

        .replace(/<\/?(?:p|div|li|tr)>/gi, "\n")

        .replace(/<[^>]*>/g, " ")

        .replace(/&nbsp;/gi, " ")

        .replace(/&lt;/gi, "<")

        .replace(/&gt;/gi, ">")

        .replace(/&amp;/gi, "&")

        .replace(/[ \t]+/g, " ")

        .replace(/\n\s*\n+/g, "\n")

        .trim();

    };



    try {

      // 1. 식약처 의약품 허가 상세정보

      const detailItems = await requestJson(

        "https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService08/getDrugPrdtPrmsnDtlInq08",

        { item_seq: itemSeq }

      );



      const detail = detailItems.find(

        (item) => String(item.ITEM_SEQ || "") === itemSeq

      );



      if (!detail) {

        return res.status(404).json({

          error: "해당 품목의 상세정보를 찾지 못했습니다.",

        });

      }



      // 2. e약은요: 쉬운 설명 및 부작용

      // 이 서비스에 없는 전문의약품도 있으므로 실패해도 상세 조회는 유지

      let easy = null;



      try {

        const easyItems = await requestJson(

          "https://apis.data.go.kr/1471000/DrbEasyDrugInfoService/getDrbEasyDrugList",

          { itemSeq }

        );



        easy = easyItems.find(

          (item) => String(item.itemSeq || "") === itemSeq

        ) || null;

      } catch (error) {

        logger.warn("e약은요 정보 조회 불가", {

          itemSeq,

          message: error.message,

        });

      }



// 식약처 문서가 문자열 또는 구조화된 객체로 올 수 있음

const readDocument = (value) => {

  if (!value) return "";



  if (typeof value === "string") {

    const trimmed = value.trim();



    if (trimmed.startsWith("{") || trimmed.startsWith("[")) {

      try {

        return readDocument(JSON.parse(trimmed));

      } catch (_) {

        // JSON이 아니면 원문을 사용

      }

    }



    return toPlainText(value)

      .replace(/\]\]>/g, "")

      .replace(/<!\[CDATA\[/g, "")

      .trim();

  }



  if (Array.isArray(value)) {

    return value.map(readDocument).filter(Boolean).join("\n");

  }



  if (typeof value === "object") {

    return Object.values(value)

      .map(readDocument)

      .filter(Boolean)

      .join("\n");

  }



  return String(value);

};



// 허가정보의 이상반응 절만 분리

// 절을 정확하게 구분할 수 없으면 빈 문자열을 반환

const extractAdverseReactions = (text) => {

  if (!text) return "";



  const lines = text

    .split(/\n/)

    .map(line => line.trim())

    .filter(Boolean);



  const start = lines.findIndex(line =>

    /^(?:\d+[.\)]\s*)?(?:이상반응|이상약물반응|부작용)\s*[:：]?$/.test(line)

  );



  if (start < 0) return "";



  const end = lines.findIndex((line, index) =>

    index > start &&

    /^(?:\d+[.\)]\s*)?(?:일반적 주의|상호작용|임부|수유부|소아|고령자|과량투여|보관|적용상의 주의)\s*[:：]?$/.test(line)

  );



  return lines

    .slice(start + 1, end > start ? end : undefined)

    .join("\n")

    .slice(0, 12000);

};



const efficacy =

  readDocument(easy?.efcyQesitm) ||

  readDocument(detail.EE_DOC_DATA) ||

  readDocument(detail.EE_DOC) ||

  readDocument(detail.EFCT);



const usage =

  readDocument(easy?.useMethodQesitm) ||

  readDocument(detail.UD_DOC_DATA) ||

  readDocument(detail.UD_DOC);



const fullPrecautions =

  readDocument(detail.NB_DOC_DATA) ||

  readDocument(detail.NB_DOC);



const sideEffects =

  readDocument(easy?.seQesitm) ||

  extractAdverseReactions(fullPrecautions);



const precautions =

  readDocument(easy?.atpnQesitm) ||

  fullPrecautions;



const warnings = readDocument(easy?.atpnWarnQesitm);

const interactions = readDocument(easy?.intrcQesitm);



logger.info("MFDS_DETAIL_DIAGNOSTIC", {

  itemSeq,

  detailFields: Object.keys(detail),

  easyAvailable: Boolean(easy),

  efficacyAvailable: Boolean(efficacy),

  sideEffectsAvailable: Boolean(sideEffects),

  precautionsAvailable: Boolean(precautions)

});

      const storage =

        toPlainText(easy?.depositMethodQesitm) ||

        toPlainText(detail.STORAGE_METHOD);



      return res.json({

        success: true,

        itemSeq,

        name: detail.ITEM_NAME || "",

        company: detail.ENTP_NAME || "",

        ingredients: detail.MAIN_ITEM_INGR || "",

        efficacy,

        usage,

        precautions,

        warnings,

        interactions,

        sideEffects,

        storage,

        sideEffectsAvailable: sideEffects.length > 0,

        source: {

          detail: "식품의약품안전처 의약품 제품 허가정보",

          easy: easy ? "식품의약품안전처 e약은요" : null,

        },

      });



    } catch (error) {

      logger.error("Medicine detail lookup failed", {

        itemSeq,

        message: error.message,

      });



      return res.status(502).json({

        error: "식약처 상세정보를 불러오지 못했습니다.",

      });

    }

  }

);



// Roboflow API 키를 Firebase Secret으로 관리

const roboflowApiKey = defineSecret("ROBOFLOW_API_KEY");



// 상처 종류 분석

exports.analyzeInjury = onRequest(

  {

    region: "asia-northeast3",

    secrets: [roboflowApiKey],

    maxInstances: 2,

    timeoutSeconds: 60,

    cors: false,

  },

  async (req, res) => {

    if (req.method !== "POST") {

      return res.status(405).json({

        error: "POST 요청만 가능합니다.",

      });

    }



    // Firebase 로그인 확인

    const authHeader = req.headers.authorization || "";

    const match = authHeader.match(/^Bearer (.+)$/i);



    if (!match) {

      return res.status(401).json({

        error: "로그인이 필요합니다.",

      });

    }



    try {

      await getAuth().verifyIdToken(match[1]);

    } catch (error) {

      return res.status(401).json({

        error: "로그인 인증이 유효하지 않습니다.",

      });

    }



    // 이미지 입력 확인

    const imageBase64 = req.body?.image;



    if (

      typeof imageBase64 !== "string" ||

      !imageBase64 ||

      imageBase64.length > 14000000

    ) {

      return res.status(400).json({

        error: "올바른 이미지 데이터가 필요합니다.",

      });

    }



    try {

      const url = process.env.ROBOFLOW_WORKFLOW_URL;
      if (!url || !url.startsWith("https://serverless.roboflow.com/infer/workflows/")) {
        return res.status(500).json({ error: "Roboflow workflow configuration required" });
      }



      const response = await fetch(url, {

        method: "POST",

        headers: {

          "Content-Type": "application/json",

          Authorization: `Bearer ${roboflowApiKey.value()}`,

        },

        body: JSON.stringify({

          inputs: {

            image: {

              type: "base64",

              value: imageBase64,

            },

          },

        }),

      });



      if (!response.ok) {

        logger.error("Roboflow request failed", {

          status: response.status,

        });



        return res.status(502).json({

          error: "상처 분석 서버 요청에 실패했습니다.",

        });

      }



      const data = await response.json();



      const prediction =

        data.outputs?.[0]?.predictions;



      const className =

        prediction?.top ||

        prediction?.predictions?.[0]?.class;



      const confidence =

        prediction?.confidence ??

        prediction?.predictions?.[0]?.confidence;



      if (!className || typeof confidence !== "number") {

        return res.status(502).json({

          error: "상처 분석 결과를 확인할 수 없습니다.",

        });

      }



      const classMap = {

        abrasion: "찰과상",

        abrasions: "찰과상",

        bruise: "타박상",

        burn: "화상",

        cut: "베인상처",

        insect_bite: "벌레물림",

        insect_bites: "벌레물림",

      };



      const injuryName =

        classMap[className.toLowerCase()];



      if (!injuryName) {

        return res.status(502).json({

          error: "지원하지 않는 상처 분류 결과입니다.",

        });

      }



      return res.json({

        success: true,

        injuryName,

        className,

        confidence: confidence * 100,

      });



    } catch (error) {

      logger.error("Injury analysis failed", error);



      return res.status(500).json({

        error: "상처 분석 중 오류가 발생했습니다.",

      });

    }

  }

);

// Gemini 약봉투 이미지 분석 (기존 함수 유지)
// 아래 코드는 index.js의 "// Gemini 약봉투 이미지 분석"부터 파일 끝까지 교체하세요.
// 다른 Firebase 함수는 수정하지 않습니다.
const geminiApiKey = defineSecret("GEMINI_API_KEY");

exports.analyzePrescription = onRequest(
  {
    region: "asia-northeast3",
    secrets: [geminiApiKey],
    maxInstances: 2,
    timeoutSeconds: 90,
    cors: false,
  },
  async (req, res) => {
    if (req.method !== "POST") {
      return res.status(405).json({ error: "POST 요청만 가능합니다." });
    }

    const match = (req.headers.authorization || "").match(/^Bearer (.+)$/i);
    if (!match) return res.status(401).json({ error: "로그인이 필요합니다." });
    try {
      await getAuth().verifyIdToken(match[1]);
    } catch (_) {
      return res.status(401).json({ error: "로그인 인증이 유효하지 않습니다." });
    }

    const image = req.body?.image;
    const mimeType = req.body?.mimeType || "image/jpeg";
    if (
      typeof image !== "string" ||
      image.length < 100 ||
      image.length > 10000000 ||
      !["image/jpeg", "image/png", "image/webp"].includes(mimeType)
    ) {
      return res.status(400).json({ error: "올바른 약봉투 이미지가 필요합니다." });
    }

    const prompt = `이 이미지는 처방약 봉투 또는 처방전입니다.
보이는 약품명, 용량, 복용 횟수, 복용 일수를 정확히 추출하세요.
읽을 수 없는 정보는 추측하지 마세요.
환자 이름, 병원 이름, 전화번호 등 개인정보는 반환하지 마세요.
JSON 형식으로 다음 구조를 반환하세요:
{"medicines":[{"name":"","dose":"","frequency":"","days":null,"confidence":"high"}],"notes":[]}
confidence는 high, medium, low 중 하나입니다.
days는 확인되지 않으면 null입니다.
약품이 없으면 medicines를 빈 배열로 반환하세요.`;

    const requestBody = JSON.stringify({
      contents: [{ parts: [
        { text: prompt },
        { inline_data: { mime_type: mimeType, data: image } },
      ] }],
      generationConfig: { responseMimeType: "application/json", temperature: 0 },
    });

    // 동일 모델 재시도 후, 예비 모델로 전환합니다.
    // 모델 제공 여부는 계정/프로젝트에 따라 달라질 수 있습니다.
    const attempts = ["gemini-3.8-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"];
    let lastStatus = 0;
    let lastMessage = "AI 분석 요청을 처리하지 못했습니다.";

    for (let i = 0; i < attempts.length; i++) {
      const model = attempts[i];
      try {
        const response = await fetch(
          `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "x-goog-api-key": geminiApiKey.value(),
            },
            body: requestBody,
            signal: AbortSignal.timeout(20000),
          }
        );

        if (response.ok) {
          const result = await response.json();
          const output = result.candidates?.[0]?.content?.parts
            ?.map((part) => part.text || "").join("") || "";
          if (!output) throw new Error("Gemini 응답에 분석 텍스트가 없습니다.");
          const parsed = JSON.parse(output);
          logger.info("Gemini prescription analysis succeeded", { model, attempt: i + 1 });
          return res.json({
            success: true,
            medicines: Array.isArray(parsed.medicines) ? parsed.medicines : [],
            notes: Array.isArray(parsed.notes) ? parsed.notes : [],
            source: "Gemini AI 이미지 분석",
            requiresConfirmation: true,
          });
        }

        lastStatus = response.status;
        const rawError = await response.text();
        try {
          lastMessage = JSON.parse(rawError).error?.message || `HTTP ${lastStatus}`;
        } catch (_) {
          lastMessage = `HTTP ${lastStatus}`;
        }
        logger.warn("Gemini prescription upstream error", {
          model, attempt: i + 1, status: lastStatus, message: lastMessage.slice(0, 300),
        });
        // 잘못된 API 키(401/403), 잘못된 요청(400)은 재시도로 해결되지 않습니다.
        if ([400, 401, 403].includes(lastStatus)) break;
      } catch (error) {
        lastMessage = error.name === "TimeoutError"
          ? "Gemini 요청 시간 초과" : error.message;
        logger.warn("Gemini prescription attempt failed", {
          model, attempt: i + 1, message: String(lastMessage).slice(0, 300),
        });
      }
      if (i < attempts.length - 1) {
        await new Promise((resolve) => setTimeout(resolve, 1000 * (i + 1)));
      }
    }

    // 기존 Android 앱의 HTTP 실패 처리 및 OCR 대체 경로를 유지합니다.
    return res.status(502).json({
      error: "AI 약봉투 분석 서버가 응답하지 않았습니다. OCR로 분석해 주세요.",
      upstreamStatus: lastStatus || null,
      upstreamMessage: String(lastMessage).slice(0, 300),
    });
  }
);

