// viewer-response: strip Server banner + default Cross-Origin-Resource-Policy.
function handler(event) {
  var response = event.response;
  var headers  = response.headers;

  // Strip Server banner (was the original purpose of this function).
  delete headers['server'];

  // Preserve an explicit Cross-Origin-Resource-Policy set by the behavior's
  // Response Headers Policy (e.g. /images/* sets 'cross-origin' so social
  // link-preview and email-signature fetchers can load OG/signature PNGs);
  // default to 'same-origin' only when absent.
  if (!headers['cross-origin-resource-policy']) {
    headers['cross-origin-resource-policy'] = { value: 'same-origin' };
  }

  return response;
}
