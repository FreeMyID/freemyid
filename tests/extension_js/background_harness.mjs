// Runs the extension's real background script (extension/src/background/main.js) in Node with a
// fake browser API, plays a few senders against it and prints what happened as JSON.
// Driven by tests/test_extension_background_js.py. No network, no files written.
//
// usage: node background_harness.mjs <absolute path to main.js>

import { pathToFileURL } from "node:url";

const EXT = "chrome-extension://fakeextensionid/";
const BROKERS = {
  schema: 1,
  registry_version: "test",
  brokers: { fakepeople: { name: "Fake People", banner: true },
             otherbroker: { name: "Other Broker", banner: true } },
  hosts: { "fakepeople.example": "fakepeople", "otherbroker.example": "otherbroker" },
};

let listener;
const native = [];      // requests the background sent to the app
const toTab = [];       // messages the background sent to a tab
let tabState = {};      // what the fake content script answers, per test

globalThis.fetch = async () => ({ json: async () => BROKERS });
globalThis.chrome = {
  runtime: {
    id: "fakeextensionid",
    getURL: (p) => EXT + p,
    getManifest: () => ({}),
    onMessage: { addListener: (fn) => { listener = fn; } },
    sendNativeMessage: async (_host, req) => {
      native.push(req);
      const base = { v: req.v, id: req.id, type: req.type, ok: true };
      if (req.type === "fill_plan") return { ...base, assignments: [{ key: "f0", value: "Jane" }] };
      if (req.type === "start_removal") return { ...base, accepted: true, now: false };
      return base;
    },
  },
  tabs: {
    sendMessage: async (tabId, msg) => {
      toTab.push({ tabId, type: msg.type });
      if (msg.type === "fmid.scan") return tabState.scan;
      if (msg.type === "fmid.apply") return { ok: true, filled: 1, skipped: 0 };
      if (msg.type === "fmid.form_probe") return { ok: true, boxes: 1 };
      return undefined;
    },
    get: async () => ({ url: tabState.tabUrl }),
  },
  storage: { local: { get: async () => ({}), set: async () => {}, remove: async () => {} } },
  permissions: { contains: async () => false, onRemoved: { addListener: () => {} } },
};

await import(pathToFileURL(process.argv[2]).href);

/** Send one internal message as `sender` and wait for the answer. */
function ask(message, sender) {
  return new Promise((resolve) => {
    const keep = listener(message, { id: "fakeextensionid", ...sender }, resolve);
    if (keep !== true) resolve(undefined);
  });
}

const page = (host) => ({ url: `https://${host}/optout`, frameId: 0, tab: { id: 7 } });
const popup = { url: EXT + "src/popup/popup.html" };
const scanOn = (host) => ({ ok: true, host, controls: [{ key: "f0", tag: "input", type: "text",
  name: "first", id: "", label: "First name", labelledby: "", aria: "", placeholder: "",
  autocomplete: "", title: "", visible: true, in_captcha: false, disabled: false,
  has_value: false, maxlength: -1, option_values: [], option_texts: [] }] });

const results = {};
async function run(name, setup, message, sender) {
  native.length = 0;
  toTab.length = 0;
  tabState = setup;
  const reply = await ask(message, sender);
  results[name] = { reply, native: native.map((r) => r.type), toTab: toTab.map((m) => m.type) };
}

await run("banner_same_broker", { scan: scanOn("fakepeople.example") },
          { type: "fmid.fill", brokerId: "fakepeople" }, page("fakepeople.example"));
await run("banner_other_broker", { scan: scanOn("fakepeople.example") },
          { type: "fmid.fill", brokerId: "otherbroker" }, page("fakepeople.example"));
await run("banner_tab_moved_on", { scan: scanOn("otherbroker.example") },
          { type: "fmid.fill", brokerId: "fakepeople" }, page("fakepeople.example"));
await run("banner_scan_without_host", { scan: { ...scanOn("x"), host: undefined } },
          { type: "fmid.fill", brokerId: "fakepeople" }, page("fakepeople.example"));
await run("banner_in_a_frame", { scan: scanOn("fakepeople.example") },
          { type: "fmid.fill", brokerId: "fakepeople" }, { ...page("fakepeople.example"), frameId: 3 });
await run("popup_same_broker",
          { scan: scanOn("fakepeople.example"), tabUrl: "https://fakepeople.example/optout" },
          { type: "fmid.fill", tabId: 7 }, popup);
await run("popup_tab_moved_on",
          { scan: scanOn("otherbroker.example"), tabUrl: "https://fakepeople.example/optout" },
          { type: "fmid.fill", tabId: 7 }, popup);
await run("popup_not_a_broker",
          { scan: scanOn("example.org"), tabUrl: "https://example.org/" },
          { type: "fmid.fill", tabId: 7 }, popup);
await run("page_asks_pair_start", {}, { type: "fmid.pair_start" }, page("fakepeople.example"));
await run("page_removal_other_broker", {}, { type: "fmid.start_removal", brokerId: "otherbroker" },
          page("fakepeople.example"));

process.stdout.write(JSON.stringify(results));
