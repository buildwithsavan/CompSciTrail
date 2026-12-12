const ACCESS_TOKEN_KEY = "cst_access_token";
const REFRESH_TOKEN_KEY = "cst_refresh_token";

/**
 * Retrieve the stored JWT access token.
 */
export function getAccessToken() {
    return window.localStorage.getItem(ACCESS_TOKEN_KEY);
}

/**
 * Retrieve the stored JWT refresh token.
 */
export function getRefreshToken() {
    return window.localStorage.getItem(REFRESH_TOKEN_KEY);
}

/**
 * Persist access and/or refresh tokens in localStorage.
 */
export function setTokens({ access = null, refresh = null } = {}) {
    if (access) {
        window.localStorage.setItem(ACCESS_TOKEN_KEY, access);
    }
    if (refresh) {
        window.localStorage.setItem(REFRESH_TOKEN_KEY, refresh);
    }
}

/**
 * Remove stored JWT tokens.
 */
export function clearTokens() {
    window.localStorage.removeItem(ACCESS_TOKEN_KEY);
    window.localStorage.removeItem(REFRESH_TOKEN_KEY);
}

/**
 * Decode a JWT payload without validating the signature.
 */
export function decodeJwtPayload(token) {
    if (!token || typeof token !== "string") {
        return null;
    }
    const parts = token.split(".");
    if (parts.length !== 3) {
        return null;
    }
    try {
        const base64Url = parts[1];
        const base64 = base64Url.replace(/-/g, "+").replace(/_/g, "/");
        const padded = base64.padEnd(base64.length + ((4 - (base64.length % 4)) % 4), "=");
        const json = window.atob(padded);
        return JSON.parse(json);
    } catch {
        return null;
    }
}

/**
 * Return true if the JWT is missing, malformed, or past its expiration time.
 */
export function isTokenExpired(token, leewaySeconds = 10) {
    const payload = decodeJwtPayload(token);
    if (!payload || typeof payload.exp !== "number") {
        return true;
    }
    const nowSeconds = Math.floor(Date.now() / 1000);
    return payload.exp <= nowSeconds + leewaySeconds;
}

/**
 * Return true if an active access or refresh token is available.
 */
export function hasValidSession() {
    const access = getAccessToken();
    if (access && !isTokenExpired(access)) {
        return true;
    }
    const refresh = getRefreshToken();
    return Boolean(refresh && !isTokenExpired(refresh));
}

/**
 * Build an Authorization header object when an access token is present.
 */
export function getAuthHeader() {
    const token = getAccessToken();
    if (!token) {
        return {};
    }
    return { Authorization: `Bearer ${token}` };
}
