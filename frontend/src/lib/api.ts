import { VerifyRequestPayload, VerifyResponse } from "@/types/verification";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiError extends Error {
  statusCode?: number;
  constructor(message: string, statusCode?: number) {
    super(message);
    this.name = "ApiError";
    this.statusCode = statusCode;
  }
}

export async function verifyOffer(
  payload: VerifyRequestPayload
): Promise<VerifyResponse> {
  const url = `${API_BASE_URL.replace(/\/$/, "")}/api/verify`;

  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      let errorMessage = `Server returned status ${response.status}`;
      try {
        const errorJson = await response.json();
        if (errorJson.detail) {
          if (typeof errorJson.detail === "string") {
            errorMessage = errorJson.detail;
          } else if (Array.isArray(errorJson.detail)) {
            errorMessage = errorJson.detail
              .map((d: { msg?: string }) => d.msg || JSON.stringify(d))
              .join(", ");
          }
        }
      } catch {
        // Fallback to generic message
      }
      throw new ApiError(errorMessage, response.status);
    }

    const data: VerifyResponse = await response.json();
    return data;
  } catch (err: unknown) {
    if (err instanceof ApiError) {
      throw err;
    }

    if (err instanceof TypeError && err.message.toLowerCase().includes("fetch")) {
      throw new ApiError(
        `Unable to connect to StudentShield verification service at ${API_BASE_URL}. Please ensure the FastAPI backend is running.`
      );
    }

    throw new ApiError(
      err instanceof Error
        ? err.message
        : "An unexpected error occurred while verifying the offer."
    );
  }
}
