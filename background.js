// Detour Reader
// One job: when the toolbar icon is clicked, open archive.today, type the
// current page's URL into the "save the page" box, and submit it — exactly as
// a human would. We deliberately do NOT fetch or auto-jump to snapshot URLs
// from the background: archive.today rate-limits (429) and Cloudflare-challenges
// those requests. Driving the form from inside a real tab behaves like a
// genuine user, so it sails through.

const BASE = "https://archive.ph"; // switch mirror here (archive.today / .is / .li)

// Click handler. There is no popup, so onClicked fires directly.
chrome.action.onClicked.addListener((tab) => {
  const target = tab && tab.url;
  if (!isArchivable(target)) {
    // chrome://, about:, extension pages, etc. — nothing to archive.
    return;
  }

  // Open archive.today in a new tab, then submit the form once it loads.
  chrome.tabs.create({ url: `${BASE}/` }, (newTab) => {
    if (!newTab || newTab.id == null) return;
    submitWhenReady(newTab.id, target);
  });
});

// archive.today often shows a Cloudflare interstitial before the real homepage.
// So we don't fire once and hope — we attempt the form submission on every
// "complete" load of the tab until one attempt actually finds the input and
// submits it, then we stop. A safety timeout tears the listener down so it
// never leaks if the user wanders off.
function submitWhenReady(tabId, target) {
  let done = false;

  const cleanup = () => {
    if (done) return;
    done = true;
    chrome.tabs.onUpdated.removeListener(onUpdated);
  };

  const onUpdated = (changedId, info) => {
    if (changedId !== tabId || info.status !== "complete") return;

    chrome.scripting
      .executeScript({
        target: { tabId },
        func: fillAndSave,
        args: [target],
      })
      .then((results) => {
        // results[0].result is true only when the form was found + submitted.
        if (results && results[0] && results[0].result) {
          cleanup();
        }
        // Otherwise this was the Cloudflare page (or a not-yet-ready DOM);
        // leave the listener attached for the next "complete".
      })
      .catch((err) => {
        // Injection can't run on the challenge page — that's expected; wait
        // for the next load. Real errors are logged for debugging.
        console.debug("Detour Reader: inject deferred:", err);
      });
  };

  chrome.tabs.onUpdated.addListener(onUpdated);

  // Give up after 2 minutes so the listener never lingers forever.
  setTimeout(cleanup, 120000);
}

// Runs in the archive.today page. Finds the "save the page" box, types the
// URL, and submits the form. Returns true on success so the worker knows to
// stop retrying. Must be self-contained — it's serialized into the page.
function fillAndSave(targetUrl) {
  const input =
    document.querySelector("#submiturl input#url") ||
    document.querySelector("#url") ||
    document.querySelector('form[action*="submit"] input[type="text"]') ||
    document.querySelector('input[name="url"]');

  if (!input) return false;

  input.value = targetUrl;

  const form = input.form;
  if (!form) return false;

  const button = form.querySelector(
    'input[type="submit"], button[type="submit"], button'
  );
  if (button) {
    button.click();
  } else {
    form.submit();
  }
  return true;
}

// Only http(s) pages can be archived.
function isArchivable(url) {
  return typeof url === "string" && /^https?:\/\//i.test(url);
}
