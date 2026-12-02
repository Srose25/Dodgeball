/**
 * Runtime frontend configuration for the separately hosted authoritative server.
 *
 * Set BACKEND_WS_URL for a GitHub Pages deployment. Leave it empty for the
 * documented local same-origin fallback for localhost or a LAN HTTP address,
 * or override it with ?ws=wss://host/ws during testing. The query override is
 * intentionally explicit and is never inferred from a GitHub Pages hostname.
 */
export const BACKEND_WS_URL = "";

export function configuredWebSocketUrl(locationObject = window.location) {
  const queryUrl = new URLSearchParams(locationObject.search).get("ws");
  const explicitUrl = (queryUrl || BACKEND_WS_URL).trim();
  if (explicitUrl) {
    let endpoint;
    try {
      endpoint = new URL(explicitUrl, locationObject.href);
    } catch {
      throw new Error("The backend WebSocket URL is invalid.");
    }
    if (!["ws:", "wss:"].includes(endpoint.protocol)) {
      throw new Error("The backend endpoint must use ws:// or wss://.");
    }
    if (locationObject.protocol === "https:" && endpoint.protocol !== "wss:") {
      throw new Error("HTTPS hosted pages require a wss:// backend endpoint.");
    }
    return endpoint.toString();
  }

  const hostname = locationObject.hostname.toLowerCase();
  const isLoopback = ["localhost", "127.0.0.1", "::1"].includes(hostname);
  const isPrivateLanIpv4 = hostname.split(".").length === 4 && (() => {
    const octets = hostname.split(".").map(Number);
    if (octets.some((octet) => !Number.isInteger(octet) || octet < 0 || octet > 255)) {
      return false;
    }
    return octets[0] === 10
      || (octets[0] === 192 && octets[1] === 168)
      || (octets[0] === 172 && octets[1] >= 16 && octets[1] <= 31);
  })();
  const isLocalHttp = locationObject.protocol === "http:" && (isLoopback || isPrivateLanIpv4);
  if (isLocalHttp) {
    return `ws://${locationObject.host}/ws`;
  }

  throw new Error(
    "No backend WebSocket URL is configured. Set client/config.js or use ?ws=wss://host/ws."
  );
}
