export async function analyzeCard(file, { outer, inner }, { back, side, signal } = {}) {
  const data = new FormData();
  data.append("image_file", file);
  data.append("card_corners", JSON.stringify(outer));
  data.append("inner_corners", JSON.stringify(inner));
  if (back) data.append("back_image_file", back);
  if (side) data.append("side_image_file", side);

  const response = await fetch("/api/analyze", { method: "POST", body: data, signal });
  const responseText = await response.text();
  let body = null;
  if (responseText) {
    try {
      body = JSON.parse(responseText);
    } catch {
      if (response.ok) {
        throw new Error("The analysis service returned an unreadable response. Please try again.");
      }
    }
  }
  if (!response.ok) {
    const detail = body?.detail;
    if (typeof detail === "string") throw new Error(detail);
    if (detail && typeof detail === "object" && !Array.isArray(detail)) {
      const reasons = Array.isArray(detail.retake_reasons) ? detail.retake_reasons.join(" ") : "";
      const providerBody = typeof detail.provider_response_body === "string"
        ? `Gemini response body:\n${detail.provider_response_body}`
        : "";
      if (detail.message || reasons || providerBody) {
        throw new Error([detail.message, reasons, providerBody].filter(Boolean).join("\n\n"));
      }
    }
    if (Array.isArray(detail)) {
      const messages = detail.map((item) => item?.msg).filter(Boolean);
      if (messages.length) throw new Error(messages.join(" "));
    }
    const statusMessages = {
      413: "This photo is too large to upload. Choose a smaller image and try again.",
      415: "This photo format isn’t supported. Use a JPEG, PNG, or WebP image.",
      502: "The optional photo-analysis provider could not complete the request. Please try again later.",
      503: "The analysis service is temporarily unavailable. Please try again.",
      504: "The review timed out before it could finish. Please try again.",
    };
    throw new Error(
      statusMessages[response.status]
        ?? `The analysis service returned an error (HTTP ${response.status}). Please try again.`,
    );
  }
  if (!body || typeof body !== "object") {
    throw new Error("The analysis service returned an empty response. Please try again.");
  }
  if (!body.vision) {
    throw new Error("The AI condition review was not returned. Please try again later.");
  }
  return body;
}
