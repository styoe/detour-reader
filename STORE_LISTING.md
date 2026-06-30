# Chrome Web Store — Detour Reader

Copy-paste material for the Developer Dashboard. Fill the bracketed bits.

---

## Item name
Detour Reader

## Summary (max 132 chars)
Open the page you're on in archive.today with one click — it fills in the URL and submits it for you.

## Category
Productivity  (alternatively: Tools)

## Language
English

---

## Detailed description

Detour Reader does one thing, and does it with a single click.

When you click the toolbar icon, Detour Reader opens archive.today in a new tab,
types the URL of the page you were viewing into the "save the page" box, and
submits it — exactly as you would by hand. archive.today then shows you the
existing snapshot or archives the page fresh.

That's the whole extension. No popups, no menus, no accounts, no tracking.

Why you'd want it:
• Read articles that have since changed or vanished.
• Grab a permanent, citable snapshot of a page in one click.
• Skip the manual copy-paste-into-archive.today dance.

How it works:
Clicking the icon reads the URL of your current tab and opens archive.today in a
new tab. Once that page loads, the extension fills the archive.today submission
box with your URL and submits the form. It deliberately drives the real page (it
does not make background requests on your behalf), which is why it works
reliably even when archive.today is behind a Cloudflare check.

Privacy:
Detour Reader only acts when you click the icon. At that moment it reads the
current tab's URL and enters it into archive.today (a third-party service) so the
page can be located or archived. It does not collect, store, or transmit
anything else, and there is no analytics or tracking of any kind. Full policy:
[YOUR PRIVACY POLICY URL]

---

## Permission justifications (dashboard asks for each)

activeTab:
  "Used only when the user clicks the extension icon, to read the URL of the
   current tab so it can be entered into archive.today. No browsing data is
   accessed at any other time."

scripting:
  "Used to fill the archive.today submission box with the user's URL and submit
   the form, in the archive.today tab the extension opens. The injected script
   runs only on archive.today pages and only after the user clicks the icon."

Host permissions (https://archive.today/* and mirrors):
  "Used so the extension can fill and submit the 'save the page' form on the
   archive.today tab it opens. It only acts on archive.today and its mirrors."

Single purpose:
  "Open the user's current page in archive.today with one click."

---

## Assets checklist
- [x] Icon 128x128 (icon128.png)
- [ ] At least one screenshot, 1280x800 or 640x400 PNG/JPG
- [ ] (Optional) Small promo tile 440x280
- [ ] Privacy policy published at a public URL (see PRIVACY_POLICY.md)
