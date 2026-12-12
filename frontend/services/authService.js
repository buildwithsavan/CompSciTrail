import { apiClient, ApiError } from "./apiClient.js";
import {
    clearTokens,
    getAccessToken,
    hasValidSession,
    setTokens,
} from "./tokenService.js";

/**
 * Authenticate a user with username/password and persist JWT tokens.
 */
export async function login({ username, password }) {
    const tokens = await apiClient.post(
        "/api/auth/token/",
        { username, password },
        { auth: false, retryOnAuthError: false }
    );
    setTokens({ access: tokens.access, refresh: tokens.refresh });
    return getCurrentUser();
}

/**
 * Clear active authentication tokens and end the client session.
 */
export function logout() {
    clearTokens();
}

/**
 * Fetch the currently authenticated user's profile, or null if unauthenticated.
 */
export async function getCurrentUser() {
    if (!hasValidSession()) {
        return null;
    }
    try {
        return await apiClient.get("/api/auth/me/");
    } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
            clearTokens();
            return null;
        }
        throw error;
    }
}

/**
 * Verify a JWT token against the backend verification endpoint.
 */
export async function verifyToken(token = getAccessToken()) {
    if (!token) {
        return false;
    }
    try {
        await apiClient.post(
            "/api/auth/token/verify/",
            { token },
            { auth: false, retryOnAuthError: false }
        );
        return true;
    } catch {
        return false;
    }
}

/**
 * Check whether the client currently holds a valid JWT session.
 */
export function isAuthenticated() {
    return hasValidSession();
}
