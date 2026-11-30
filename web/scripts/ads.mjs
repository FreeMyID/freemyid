// Google AdSense auto ads on every page built from Base.astro (owner decision 2026-11-30: ads pay for development;
// site-wide for a baseline while traffic is low; first it was the download page only).
// One source of truth for which pages carry ads and what their CSP allows. Used by tighten-csp.mjs
// (writes the policy) and check-site.mjs (checks it). The app itself has no ads; every other page
// keeps the strict policy (script-src 'none' or 'self', no third-party requests).
// The Cloudflare header for these paths (tools/cloudflare_ads_headers.py) leaves the script/frame/style
// rules to this per-page meta policy and keeps frame-ancestors 'none'.

export const ADSENSE_CLIENT = "ca-pub-1256414073678403";
export const ADSENSE_SRC = `https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${ADSENSE_CLIENT}`;

// A page is an ad page when it loads the AdSense loader (Base.astro `ads` prop, on by default). Redirect stubs
// and anything not built from Base stay strict.
export const isAdPage = (html) => html.includes(ADSENSE_SRC);

// Hosts AdSense loads scripts, frames and requests from (Google's AdSense CSP guidance).
export const AD_HOSTS = [
  "https://pagead2.googlesyndication.com",
  "https://*.googlesyndication.com",
  "https://*.doubleclick.net",
  "https://*.googleadservices.com",
  "https://*.google.com",
  "https://*.gstatic.com",
  "https://*.adtrafficquality.google",
];

// Directives that replace the strict ones on ad pages. style-src needs 'unsafe-inline' because the
// ad code sets inline style attributes on the slots it inserts; scripts stay hash/host-limited.
export function adDirectives(scriptSrc) {
  const hosts = AD_HOSTS.join(" ");
  return [
    `script-src ${scriptSrc} ${hosts}`,
    `frame-src ${hosts}`,
    `connect-src ${hosts}`,
    "img-src 'self' https: data:",
    "style-src 'self' 'unsafe-inline'",
  ];
}

// Google's documented per-link opt-out from vignette (full-screen) ads: data-google-vignette="false" on every
// link of an ad page, so leaving the download page never pops a full-screen ad
// (https://support.google.com/adsense/answer/17016693). Anchor (pinned bar) ads have no code opt-out; they are
// switched off in AdSense > Auto ads > Overlay formats. Never hide ads with CSS (AdSense policy).
export const markLinks = (html) =>
  html.replace(/<a(?=[\s>])(?![^>]*\sdata-google-vignette=)/gi, '<a data-google-vignette="false"');
