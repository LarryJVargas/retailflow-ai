import { Product, ProductCreate, ProductUpdate } from "../types/product";
import { InventoryItem, InventorySummary } from "../types/inventory";
import { InventoryAnalysisResponse } from "../types/ai";
import { DemoStatusResponse } from "../types/demo";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
).replace(/\/$/, "");

const DEFAULT_TIMEOUT_MS = 90_000;
const AI_TIMEOUT_MS = 120_000;

async function fetchWithTimeout(
  url: string,
  options: RequestInit = {},
  timeoutMs = DEFAULT_TIMEOUT_MS,
): Promise<Response> {
  return fetch(url, {
    ...options,
    signal: AbortSignal.timeout(timeoutMs),
  });
}

export class ApiError extends Error {
  status: number;
  details?: unknown;
  retryAfter?: number;

  constructor(
    status: number,
    message: string,
    details?: unknown,
    retryAfter?: number,
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
    this.retryAfter = retryAfter;
  }
}
function parseRetryAfter(value: string | null): number | undefined {
  if (!value) return undefined;

  const seconds = Number(value);

  if (Number.isFinite(seconds) && seconds >= 0) {
    return Math.ceil(seconds);
  }

  const retryDate = Date.parse(value);

  if (!Number.isNaN(retryDate)) {
    return Math.max(0, Math.ceil((retryDate - Date.now()) / 1000));
  }

  return undefined;
}

export function getApiErrorMessage(
  error: unknown,
  fallback = "Ocurrió un error inesperado.",
): string {
  if (error instanceof ApiError) {
    switch (error.status) {
      case 400:
        return "La solicitud contiene datos incorrectos.";

      case 403:
        return "Esta operación no está permitida. Los productos originales están protegidos en modo demo.";

      case 404:
        return "El recurso solicitado ya no está disponible. Actualizá los datos e intentá nuevamente.";

      case 409:
        return error.message;

      case 422:
        return "Los datos ingresados no son válidos. Revisá los campos y volvé a intentarlo.";

      case 429:
        if (error.retryAfter !== undefined && error.retryAfter > 0) {
          return (
            "Se alcanzó el límite de solicitudes. " +
            `Esperá aproximadamente ${error.retryAfter} ` +
            "segundos antes de volver a intentarlo."
          );
        }

        return (
          "Se alcanzó el límite de solicitudes. " +
          "Esperá unos instantes antes de volver a intentarlo."
        );
      case 500:
      case 502:
      case 503:
      case 504:
        return "El servidor no está disponible temporalmente. Intentá nuevamente más tarde.";

      default:
        return fallback;
    }
  }
  if (error instanceof Error && error.name === "TimeoutError") {
    return (
      "El servidor está tardando demasiado en responder. " +
      "Intentá nuevamente en unos instantes."
    );
  }

  if (error instanceof TypeError) {
    return "No se pudo establecer comunicación con el servidor. Verificá tu conexión e intentá nuevamente.";
  }

  return fallback;
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let errorMessage = `Error HTTP ${response.status}: ${response.statusText}`;
    let details: unknown = null;

    try {
      const errorJson = await response.json();
      details = errorJson;

      if (errorJson.detail) {
        if (typeof errorJson.detail === "string") {
          errorMessage = errorJson.detail;
        } else if (Array.isArray(errorJson.detail)) {
          // Errores de validación Pydantic 422
          errorMessage = errorJson.detail
            .map((err: { loc?: string[]; msg?: string }) => {
              const field = err.loc ? err.loc.join(".") : "";
              return `${field}: ${err.msg}`;
            })
            .join(" | ");
        }
      }
    } catch {
      // No era JSON, usar texto por defecto
    }

    throw new ApiError(
      response.status,
      errorMessage,
      details,
      parseRetryAfter(response.headers.get("Retry-After")),
    );
  }

  if (response.status === 204) {
    return null as T;
  }

  return response.json();
}

export const api = {
  // Estado público del Demo Mode
  async getDemoStatus(): Promise<DemoStatusResponse> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/demo/status`, {
      cache: "no-store",
    });

    return handleResponse<DemoStatusResponse>(res);
  },

  // Productos (CRUD)
  async getProducts(skip = 0, limit = 100): Promise<Product[]> {
    const res = await fetchWithTimeout(
      `${API_BASE_URL}/products?skip=${skip}&limit=${limit}`,
    );
    return handleResponse<Product[]>(res);
  },

  async getProductById(id: number): Promise<Product> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/products/${id}`);
    return handleResponse<Product>(res);
  },

  async createProduct(payload: ProductCreate): Promise<Product> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/products`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleResponse<Product>(res);
  },

  async updateProduct(id: number, payload: ProductUpdate): Promise<Product> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/products/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleResponse<Product>(res);
  },

  async deleteProduct(id: number): Promise<void> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/products/${id}`, {
      method: "DELETE",
    });
    return handleResponse<void>(res);
  },

  // Inventario
  async getInventorySummary(): Promise<InventorySummary> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/inventory/summary`);
    return handleResponse<InventorySummary>(res);
  },

  async getLowStockProducts(): Promise<InventoryItem[]> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/inventory/low-stock`);
    return handleResponse<InventoryItem[]>(res);
  },

  async getOutOfStockProducts(): Promise<InventoryItem[]> {
    const res = await fetchWithTimeout(
      `${API_BASE_URL}/inventory/out-of-stock`,
    );
    return handleResponse<InventoryItem[]>(res);
  },

  async downloadInventoryReport(): Promise<{
    blob: Blob;
    filename: string;
  }> {
    const res = await fetchWithTimeout(`${API_BASE_URL}/inventory/report`);

    if (!res.ok) {
      await handleResponse<never>(res);
    }

    const disposition = res.headers.get("Content-Disposition") || "";

    let filename = "inventory_report.csv";

    const match = disposition.match(/filename="?([^";]+)"?/);

    if (match && match[1]) {
      filename = match[1];
    }

    const blob = await res.blob();

    return { blob, filename };
  },

  // IA - Análisis de Inventario
  async analyzeInventory(): Promise<InventoryAnalysisResponse> {
    const res = await fetchWithTimeout(
      `${API_BASE_URL}/ai/analyze-inventory`,
      {
        method: "POST",
      },
      AI_TIMEOUT_MS,
    );

    return handleResponse<InventoryAnalysisResponse>(res);
  },
};
