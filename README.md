# Detour Reader

A minimal Chrome extension with one job: click the toolbar icon to open the
page you're currently on in [archive.today](https://archive.today).

## Behavior

When you click the icon, the extension:

1. Opens archive.today in a **new tab**.
2. Types the current page's URL into the **"save the page"** box.
3. Submits the form — exactly as a human would.

Driving the real homepage form (instead of fetching snapshot/`?run=1` URLs from
the background) is deliberate: archive.today rate-limits (429) and
Cloudflare-challenges background requests. Acting from inside a genuine tab sails
through. If archive.today shows a Cloudflare interstitial first, the extension
waits and submits the form once the real page loads.

## Install (unpacked)

1. Open `chrome://extensions`.
2. Toggle **Developer mode** on (top right).
3. Click **Load unpacked** and select this folder.
4. The icon appears in the toolbar. Pin it for easy access.

## Files

Extension (these get packaged/uploaded):
- `manifest.json` — MV3 manifest. No popup, so clicks fire `action.onClicked`.
- `background.js` — service worker holding all the logic.
- `icon16/32/48/128.png` — icons.

Publishing helpers (not part of the extension):
- `make_icons.py` — regenerates the icon set.
- `make_screenshot.py` — regenerates the store screenshot.
- `screenshot-1280x800.png` — store listing screenshot.
- `STORE_LISTING.md` — copy-paste text + permission justifications for the dashboard.
- `PRIVACY_POLICY.md` — privacy policy to publish at a public URL.
- `detour-reader.zip` — the uploadable package (run `zip` to rebuild).

## Publishing

1. Register a Chrome Web Store developer account ($5 one-time).
2. Publish `PRIVACY_POLICY.md` somewhere public (GitHub Pages, a Gist) and copy the URL.
3. Upload `detour-reader.zip`.
4. Fill the listing from `STORE_LISTING.md`, upload `screenshot-1280x800.png`,
   paste the privacy policy URL, and answer the data-use questions.
5. Submit for review.

Rebuild the zip after any change:

    zip detour-reader.zip manifest.json background.js icon16.png icon32.png icon48.png icon128.png

## Notes & tuning

- The form-filling logic lives in `fillAndSave()` in `background.js`. It looks
  for the "save the page" input (`#url`) with several fallbacks. If
  archive.today changes its homepage markup and submission stops working,
  that's the selector list to adjust.
- To switch mirror domains, change `BASE` at the top of `background.js`
  (e.g. `https://archive.today`). The `host_permissions` already cover the
  common mirrors.
- No icon files are bundled, so Chrome shows a default puzzle-piece icon. Drop
  `icon16/48/128.png` in and add an `"icons"` block to `manifest.json` if you
  want custom art.
