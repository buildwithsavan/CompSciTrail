import {
    clearTokens,
    getAuthHeader,
    getRefreshToken,
    setTokens,
} from "./tokenService.js";

let refreshPromise = null;

/**
 * Structured error thrown for non-2xx API responses or network failures.
 */
export class ApiError extends Error {
    constructor(message, { status = 0, data = null, code = "api_error" } = {}) {
        super(message);
        this.name = "ApiError";
        this.status = status;
        this.data = data;
        this.code = code;
    }
}

function getCsrfToken() {
    const appEl = document.getElementById("app");
    if (appEl?.dataset?.csrfToken) {
        return appEl.dataset.csrfToken;
    }
    const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
}

/**
 * Extract a readable error message from DRF or generic error payloads.
 */
export function extractErrorMessage(data, fallback = "Request failed.") {
    if (!data) {
        return fallback;
    }
    if (typeof data === "string") {
        return data;
    }
    if (typeof data.detail === "string") {
        return data.detail;
    }
    if (typeof data.message === "string") {
        return data.message;
    }
    if (typeof data === "object") {
        const firstKey = Object.keys(data)[0];
        if (firstKey) {
            const value = data[firstKey];
            if (Array.isArray(value) && value.length) {
                return `${firstKey}: ${value[0]}`;
            }
            if (typeof value === "string") {
                return `${firstKey}: ${value}`;
            }
        }
    }
    return fallback;
}

/**
 * Parse a fetch Response into JSON or text.
 */
export async function parseApiResponse(response) {
    if (response.status === 204) {
        return null;
    }
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
        return response.json();
    }
    const text = await response.text();
    return text || null;
}

/**
 * Refresh the JWT access token using the stored refresh token.
 */
export async function refreshAccessToken() {
    const refresh = getRefreshToken();
    if (!refresh) {
        clearTokens();
        return null;
    }
    if (refreshPromise) {
        return refreshPromise;
    }

    refreshPromise = (async () => {
        try {
            const response = await fetch("/api/auth/token/refresh/", {
                method: "POST",
                headers: {
                    Accept: "application/json",
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ refresh }),
            });
            const data = await parseApiResponse(response);
            if (!response.ok || !data?.access) {
                clearTokens();
                return null;
            }
            setTokens({ access: data.access, refresh: data.refresh || refresh });
            return data.access;
        } catch {
            clearTokens();
            return null;
        } finally {
            refreshPromise = null;
        }
    })();

    return refreshPromise;
}

/**
 * Execute an HTTP API request with standardized headers, auth, and error handling.
 */
export async function apiRequest(
    endpoint,
    {
        method = "GET",
        body = undefined,
        headers = {},
        auth = true,
        retryOnAuthError = true,
        signal = undefined,
    } = {}
) {
    const upperMethod = method.toUpperCase();
    const requestHeaders = {
        Accept: "application/json",
        ...headers,
    };

    const isFormData = typeof FormData !== "undefined" && body instanceof FormData;
    let payload = body;

    if (body !== undefined && body !== null && !isFormData && typeof body === "object") {
        requestHeaders["Content-Type"] = requestHeaders["Content-Type"] || "application/json";
        payload = JSON.stringify(body);
    }

    if (!["GET", "HEAD", "OPTIONS", "TRACE"].includes(upperMethod)) {
        const csrfToken = getCsrfToken();
        if (csrfToken && !requestHeaders["X-CSRFToken"]) {
            requestHeaders["X-CSRFToken"] = csrfToken;
        }
    }

    if (auth) {
        Object.assign(requestHeaders, getAuthHeader());
    }

    let response;
    try {
        response = await fetch(endpoint, {
            method: upperMethod,
            headers: requestHeaders,
            body: payload,
            signal,
        });
    } catch (error) {
        throw new ApiError(error?.message || "Network request failed.", {
            status: 0,
            code: "network_error",
        });
    }

    if (response.status === 401 && auth && retryOnAuthError && getRefreshToken()) {
        const refreshed = await refreshAccessToken();
        if (refreshed) {
            return apiRequest(endpoint, {
                method: upperMethod,
                body,
                headers,
                auth,
                retryOnAuthError: false,
                signal,
            });
        }
    }

    const data = await parseApiResponse(response);

    if (!response.ok) {
        throw new ApiError(
            extractErrorMessage(data, `Request failed with status ${response.status}.`),
            {
                status: response.status,
                data,
                code: data?.code || "http_error",
            }
        );
    }

    return data;
}

export const apiClient = {
    get: (endpoint, options = {}) => apiRequest(endpoint, { ...options, method: "GET" }),
    post: (endpoint, body, options = {}) =>
        apiRequest(endpoint, { ...options, method: "POST", body }),
    put: (endpoint, body, options = {}) =>
        apiRequest(endpoint, { ...options, method: "PUT", body }),
    patch: (endpoint, body, options = {}) =>
        apiRequest(endpoint, { ...options, method: "PATCH", body }),
    delete: (endpoint, options = {}) => apiRequest(endpoint, { ...options, method: "DELETE" }),
};
