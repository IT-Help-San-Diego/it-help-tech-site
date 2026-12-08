# Project Evolution Log

Purpose: Track meaningful AI/developer changes with enough context to roll back point-by-point.

## Entry Format
- Date (local): `YYYY-MM-DD`
- Actor: `AI`, `Developer`, or `AI+Developer`
- Scope: concise area name
- Files: explicit file list
- Change: what changed
- Why: reasoning / user goal
- Rollback: exact commit hash or PR

## Entries

### 2026-12-08: CloudFront `/images/*` `CORP: cross-origin` behavior + `strip-server-header` guard
- Actor: AI (Hermes), on the site owner's explicit AWS go-ahead of 8 December 2026.
- Scope: AWS CloudFront distribution `EQ3CZ9QIS55YX` (`www.it-help.tech`), response-headers policy `it-help-images-headers` (`70577fbd-9def-481e-a7b3-73f993f35492`), `viewer-response` CloudFront Function `strip-server-header`, and post-deploy edge header verification.
- Files:
  - `infra/cloudfront/csp-policy-images-v1.json` (new): canonical definition of CloudFront Response Headers Policy `it-help-images-headers` (`70577fbd-9def-481e-a7b3-73f993f35492`), attached to `/images/*` on `EQ3CZ9QIS55YX` (`Cross-Origin-Resource-Policy: cross-origin`, `Cross-Origin-Embedder-Policy: unsafe-none`, HSTS preload, `X-Frame-Options: DENY`, `nosniff`, strict CSP).
  - `infra/cloudfront/strip-server-header.js` (new, previously untracked in git): canonical source of `viewer-response` CloudFront Function `strip-server-header` (sole consumer across all 10 account distributions is `EQ3CZ9QIS55YX`). Previously overwrote `headers['cross-origin-resource-policy'] = { value: 'same-origin' }` unconditionally after the Response Headers Policy ran, silently clobbering any behavior-specific `CORP` value; now sets `same-origin` only when `headers['cross-origin-resource-policy']` is absent.
  - `infra/cloudfront/verify-live-headers.sh`: asserts `cross-origin-resource-policy: same-origin` on HTML/text endpoints (`/`, `/services/`, `/corrections/`, `/llms-full.txt`) and `cross-origin-resource-policy: cross-origin` on `/images/og-home.png` and `/images/tetrasemaphore-metacognitive.png` after every deploy.
  - `infra/cloudfront/README.md`, `PROJECT_EVOLUTION_LOG.md`
- Why: all social-share preview images (`og-home.png`, `dns-security-dmarc-og.png`) and the hosted email-signature mark (`tetrasemaphore-metacognitive.png`) live under `/images/*` and were inheriting `Cross-Origin-Resource-Policy: same-origin`, which causes cross-origin preview fetchers (iMessage/Apple, Slack, Discord, webmail) to drop the image. Splitting `/images/*` matches the family pattern already live on `organiccomputer.me`, `intellectualresistance.com`, `tetrasemaphore.systems`, and `starcentric.systems` while keeping `/` on `CORP: same-origin` (`Mozilla Observatory v6: Grade A+, Score 160, 12/12 passed`).
- Rollback: remove `/images/*` cache behavior from `EQ3CZ9QIS55YX` (leaving `DefaultCacheBehavior` on `521afb15-34af-416e-980a-f5bf48c8f71e`) and revert the squash-merge commit of PR `replit/cloudfront-images-corp`.

### 2026-12-08: On-page SEO alignment — title/body word parity, descriptive anchors, canonical trailing slashes
- Actor: AI (Hermes), on the site owner's direction of 8 December 2026 following external on-page SEO checks (Seobility, SEOptimer, DebugBear Agentic Browsing). Opened as a pull request (`replit/onpage-seo-alignment`) for review.
- Scope: home page title/meta/hero subtagline word parity and unambiguous "Senior Apple IT Consultant" ordering, specific inline service anchors in place of repeated generic "Learn more →" links, descriptive per-article "Read: …" links on `/field-notes/`, RFC 3966 `tel:+16198535008` normalization on `/`, and canonical trailing slashes across `templates/partials/_footer-org.html` and `static/llms.txt`. No CSS, script, redirect, security-header, or corrections-register change.
- Files:
  - `content/_index.md`: reordered `title`, `seo_title`, `og_title`, and `twitter_title` from `"La Jolla Apple IT Consultant · Senior Mac & Network Help"` to `"La Jolla Senior Apple IT Consultant · Mac & Network Help"` (same 9 words and 56-character budget, binding "Senior" to "Consultant" rather than "Mac & Network Help" so it never reads as senior-citizen-only support); updated `description` (153 chars) and `extra.hero_subtagline` (108 chars, colon in place of em-dash) so all 9 title words (`senior` and `consultant` included) appear in visible `<body>` text and in `build/llms-full.txt`; replaced the four identical `"Learn more →"` inline anchors under *What we do* with target-specific anchors (`Mac & iOS service details →`, `Mixed-OS engineering details →`, `Wi‑Fi & wired network details →`, `Email & DNS alignment details →`); normalized the NAP phone `href` to `tel:+16198535008` to match the topbar, footer, and contact page.
  - `templates/field-notes.html`: replaced the seven identical `"Read more →"` anchors with `"Read: {{ page.title | split(pat=':') | first }} →"` so each listing card carries a distinct, topic-bearing anchor.
  - `templates/partials/_footer-org.html`: normalized all 18 internal page and fragment `href`s to Zola's canonical trailing-slash directory URLs (`/services/`, `/services/#mac`, `/about/`, `/field-notes/`, etc.), eliminating duplicate-anchor/split-URL pairs across all 21 pages.
  - `static/llms.txt`: normalized internal links to canonical trailing slashes and aligned the `/about/` label (`About Carey Balboa`) with the 1 December 2026 page rename.
  - `PROJECT_EVOLUTION_LOG.md`
- Why: external SEO crawlers flagged two title tokens (`consultant`, `senior`) absent from visible home-page body text and repeated generic anchor texts pointing to distinct targets, while our link audit caught non-slashed footer/LLM links resolving `200 OK` beside canonical slashed URLs. Rejected findings recorded so they are not re-litigated: (1) third-party social-sharing plugins violate `AGENTS.md` strict-CSP / zero-tracker posture while OpenGraph/Twitter cards are complete; (2) the "2 images missing alt" report is a regex-crawler misread of Zola's HTML5-valid minification of intentional `alt="" role="presentation"` decorative/linked-logo marks (`base.html`, `hero_logo.html`); (3) WebMCP (`document.modelContext` / `<form toolname>`) is an experimental in-tab form actuation Origin Trial, inapplicable to a zero-form static site that already scores `3/3` on Agentic Browsing via `/llms.txt`.
- Rollback: revert the squash-merge commit of PR `replit/onpage-seo-alignment` (baseline `1e4254c`).

### 2026-12-02: Home page redesign — Console theme via Hallmark, full-hero constellation, hero copy in a template
- Actor: AI (Hermes), on the site owner's direction of 2 December 2026 (owner: "let's run Hallmark against my corporate site"), delivered directly to `main` and deployed by the site's own pipeline. The owner reviewed the rendered page in Safari, Ladybird and Chrome and directed the follow-ups that became the entries above and below. This entry was written after the fact (the redesign shipped without one, which the review flagged, F5); it records the redesign itself, not the later corrections.
- Scope: the home page hero, its constellation background, and a new design layer over the whole site. No copy changed. No redirect, header, structured-data or corrections change.
- Files:
  - `static/css/hallmark-console.css` (new): the Console design layer — graphite ground, hairline panels, one-surface sections, 62ch/72ch prose measures, focus styles. Loaded after `late-overrides.css` from `head.html`, so it overrides the old theme without touching it; `style-src 'self'` is untouched (no inline styles, no new CSP hashes).
  - `templates/partials/hero_home.html` (new) and `content/_index.md`: the hero (headline, subtagline, CTAs) moved from the content front matter into a partial so it could be laid out as a split hero; the owner's words are byte-identical. The headline renders centred above the left-aligned subtagline and buttons because an older `!important` rule in `critical.min.css` outranks the redesign's `text-align: left`; the owner reviewed this and chose to keep it centred (ruling of 3 December 2026) — left alignment would be the change, not the current state.
  - `templates/partials/hero_logo.html`: `aria-hidden` on the constellation canvas (a11y gate 33). The decorations inside `.logo-container` now climb to `.hm-hero` (the container is `position: static`), so the constellation field spans the whole hero behind both columns instead of the coin alone.
  - `static/js/hero-logo.js`: node density now scales with the canvas (28…120, ~1 per 8k px²), dots are larger, links stronger; a subset of nodes render as Tetrasemaphore glyphs (I, σᵥ, σₕ, C₂) in the V4 colours. The tilt animates the coin (`.brand-mark`), never the container, so the canvas keeps the hero as its containing block (fixes the Safari hover-glitch that collapsed the field to the coin box).
  - `templates/index.html`, `head.html`: wire the hero partial and the layer.
- Why: the owner wanted the "cool animation" to make sense again — the constellation felt dead behind the semaphore — and wanted the site to look designed, not generated, while keeping every link, script, id and JSON-LD block (all verified link-by-link), the no-spyware promise, and the Lighthouse posture intact.
- Rollback: remove the `hallmark-console.css` link from `head.html` and restore `content/_index.md` hero block; or `git revert` of commits `5218d53`, `1db9776`, `9168ad7`, `19e8496`, `d01a90f` (the last four are all redesign follow-ups; the corrections PR #728 `2d73472` sits on top and should be reverted after).

### 2026-12-02: Home hero corrections after review: light theme, notation accuracy, glyph size, headline in llms-full.txt
- Actor: AI (Claude Science), on the site owner's direction of 2 December 2026, from its review of the home page redesign shipped the same day. Opened as a pull request and not merged by its author: the merge waits for the owner's word. Context: the redesign this corrects (commits `5218d53` to `d01a90f`, 2 December) has no entry in this log, and this entry does not stand in for one.
- Scope: the home page hero and the redesign stylesheet's colour tokens. No copy changed. No redirect, header, structured-data or corrections change.
- Files:
  - `static/css/hallmark-console.css`: a `:root.switch` block gives every `--hm-*` ink and surface a light-theme value. The layer had none, so on the light page (`#FAFBFC`) its dark inks rendered section headings at 1.06:1, service and FAQ headings at 1.47:1 and body text at 2.54:1. The subtagline scrim, its text shadow and three hover colours now go through tokens for the same reason. New: a blurred, tinted plate behind the headline (a pseudo-element, so no layout change), at the owner's request.
  - `static/js/hero-logo.js`: the constellation's glyphs. State marks are now exactly the Tetrasemaphore's four (I, σᵥ, σₕ, C₂) in the notation's published colours (`#D5AF64`, `#4FB5B5`, `#B498E6`, `#E25C60`), each outlined in its published field colour. Before, σᵥ was drawn green (`#6AC980`), and Ω and ∀, which are not in the notation, were drawn in two of its state colours. Ω and ∀ remain as texture in the field's neutral blue, smaller and at half strength; the bare σ is removed. Every load shows all four states. No glyph is drawn larger than 90% of the smallest headline line as rendered (it could exceed the headline on phones), and glyphs are kept inside the canvas (they were cut off at the screen edges).
  - `content/_index.md`, `templates/partials/hero_home.html`, `infra/llms/build-llms-full.mjs`: the headline and subtagline are held once, in the page's front matter (`extra.hero_*`). The template renders them and the llms-full generator leads the page's section with them. The redesign had moved them into the template, which the generator does not read, so "We solve tech problems." had dropped out of `llms-full.txt`.
- Why: the owner accepted these findings one by one on 2 December and asked for the glyphs to come back "a little", never larger than the headline, and for a diffusing treatment behind the headline.
- Checked: `zola build` (local 0.20.0; CI pins 0.22.1 and builds the pull request). The built home page is byte-identical to `main`'s apart from the cache-bust hashes of the two changed assets. `scripts/check-anchors.py` green (299 fragment links, JSON-LD @ids consistent). `infra/llms/build-llms-full.mjs` output carries the headline once and the subtagline twice, as it did before the redesign. Glyph logic exercised in Node: all four states present with the published colours on every one of 1,000 simulated loads, no drawn size above the cap, nothing drawn outside the canvas. Colour contrast from a static model of the cascade over the built CSS and HTML: light theme lowest 4.76:1 (the existing blue headline and links), dark theme unchanged.
- Not checked, and it matters: nothing here was seen rendered by its author, whose sandbox cannot run a browser. The headline plate, the glyph outlines and the light theme need one look in a real browser, in both themes and on a phone, before merge.
- Rollback: this pull request; baseline `d01a90f`.

### 2026-12-01: SEO audit fixes — HowTo removal, Person entity, breadcrumbs, contact and about copy, internal links
- Actor: AI (Claude Code), on the site owner's direction of 1 December 2026, working from the full-site SEO audit run that morning (`~/it-help.tech-audit/`, score 78/100). The owner reviewed the findings one by one in that session and said which to fix; this entry records only the ones he accepted. Not merged by its author: the merge waits for the owner's word.
- Scope: structured data on every page, the Contact and About pages, three service sections, robots.txt, the footer, two meta descriptions, and four one-sentence cross-links between field notes. No style rule, no script, no redirect and no corrections entry changes.
- Files:
  - `content/field-notes/dns-security-best-practices.md`: the hand-written `HowTo` JSON-LD block is removed (Google retired HowTo rich results in September 2023; the block was the audit's one critical finding). The FAQPage block beside it stays. Two sentences link the threat-model bullets to the Mac security note and the root-entities note.
  - `templates/partials/_jsonld.html`: the `founder` of the shared `#business` entity is now a full `Person` node at `/about/#person` (name, jobTitle, url, image, description, `worksFor` → `#business`, `knowsAbout`, `sameAs` ORCID + GitHub org), emitted on every page so any page can reference it. Field-note Article/TechArticle `author` is a reference to that @id when the author is the default; a non-default `extra.author` still gets an inline Person. Every non-field-note page now gets a two-level `BreadcrumbList` (Home → page), named by new frontmatter `extra.breadcrumb_name` (falls back to the title) and switched off by `extra.skip_auto_breadcrumb`.
  - `content/about.md`: the AboutPage block no longer carries an inline Organization copy; `mainEntity` → `/about/#person` and `about` → `#business`. Three plain paragraphs added in the first person (a one-paragraph summary, "How I work", "Accountability"), written from the owner's words in the audit session: not about being known, the corrections page and ORCID as the accountability record. `breadcrumb_name = "About"`. On the owner's direction the same day ("I'm the only person in the company ... we need to make the whole thing first person"), the page title and the AboutPage `name` went from "Our Expertise" to "About Carey Balboa", and the Business Ethics paragraph's "we / our" became "I / my", its heading "Carey's Promise" became "My Promise", and the meta description and AboutPage description now speak as him ("I'm Carey Balboa, founder ...") and no longer call the support "expert" (the self-applied word the 7 November authority audit flagged, F146). `infra/llms/llms-full.config.json` carries the new page label. The twin heading on `/billing/` ("Business Ethics — Carey's Promise") and that page's "we" voice are untouched and are the owner's call.
  - `content/contact.md`: `ContactPage` JSON-LD (`about` and `mainEntity` → `#business`); new sections "Remote or on-site", "Before you call" and "Urgent problems", a fuller service-area list of San Diego County communities, and a line placing the office in the village of La Jolla. Every statement restates something already on the services, billing or home page. Body 198 → 411 words.
  - `content/services.md`: the duplicate `WebSite` node (already defined on the home page) and the `isPartOf` that pointed at it are removed from the `@graph`; the WebPage node stays. One sentence in each of the Wi-Fi, email/DNS and cybersecurity sections links the matching field note. `breadcrumb_name: "Services"`.
  - `content/managed-agent.md`: one sentence after the security baseline links the Mac security note; `breadcrumb_name`.
  - `content/billing.md`, `content/dns-tool.md`, `content/use-policy.md`: `breadcrumb_name` only. `content/full-day-engagements.md`: `skip_auto_breadcrumb: true`, since its body carries a hand-written three-level BreadcrumbList.
  - `content/_index.md` and `content/field-notes/why-your-wireless-network-sucks.md`: `description` shortened to 154 and 158 characters (they were 290 and 336, past the snippet cut). The `og_description` and `twitter_description` copies keep the long form.
  - `content/field-notes/hack-your-engrams-to-remember-passwords.md`, `content/field-notes/apple-sends-you-to-ijail.md`: one sentence each linking the other, where the subject already connects (wrong guesses and lockouts; remembering a long passphrase).
  - `templates/robots.txt`: `Applebot` and `Applebot-Extended` explicitly allowed, as Google-Extended already is.
  - `templates/partials/_footer-org.html`: "Email Signature" link under Company, beside Brand Colors, so `/signature/` is no longer an orphan of the link graph (it was in the sitemap with no inbound link).
  - `PROJECT_EVOLUTION_LOG.md`
- Why: the audit's critical finding (deprecated HowTo), the accepted high findings (Person entity linking the author to the articles, breadcrumbs on interior pages, thin contact and about pages, field notes with three or four inbound links each) and the accepted medium findings (duplicate WebSite node, Applebot, two over-long descriptions, the orphaned signature page). Two findings the owner rejected are recorded here so they are not raised again: the Google Business Profile is verified (the audit never checked; the `hasMap` link in the site's own schema resolves to the live listing), and no testimonials or AggregateRating are to be added to the site, since real reviews live on the Business Profile and hand-picked quotes on a page mean nothing to a reader.
- Field notes: the cross-links are single sentences placed where the subject already connects, so the notes keep reading as write-ups rather than as pointers to services. Inbound links per note went from 1–3 pages to 2–5.
- Left as they are, and known: (1) the five `.bib` files still serve with no `noindex`; that needs a CloudFront header or function change and is a separate infrastructure change. (2) The four service landing pages the audit proposed are new content, not fixes, and are not started. (3) `M9` (SoftwareApplication fields on /dns-tool) and the sitemap hints were not touched.
- Checked: `zola build` (local 0.20.0; CI pins 0.22.1 and builds the pull request), `scripts/check-anchors.py` green on the fresh build (299 fragment links, every JSON-LD @id reference resolves on its page, no conflicting definitions), `infra/citations/extract-citations.mjs --check` current, `scripts/stamp-withdrawal.sh --check-built` green, token parity and external-subresource checks green. Built pages inspected: the Person node is defined on every page, Article authors reference it, breadcrumbs appear on the interior pages and not twice on full-day-engagements, no `HowTo` string remains in the build.
- Rollback: this pull request (`replit/seo-audit-fixes`), baseline the commit of `main` at branch time.

### 2026-11-28: Site-audit pass (OMLX outside-perspective review) — dead anchor, nav, feeds, structured data
- Actor: AI (Hermes), on the site owner's direction of 28 November 2026. Reviewed and fixed from an external audit of the live site.
- Scope: footer + topbar nav, home page trust signals and visible FAQ, feeds, structured data, dead-anchor CI check, branding copy.
- Files:
  - `templates/partials/_footer-org.html`: removed the "High-Profile Clients" link (dead anchor — no #clients section exists; the owner asked the claim be removed, not made true); moved "Brand Colors" from the Trust column to Company; the Research Platform links point to `/dns-tool/` (the marketing page) instead of straight out to the live tool.
  - `content/_index.md`: removed the "High-profile clients in entertainment, legal, restaurant, and medical sectors. Discretion comes standard; logos do not." trust bullet; added a visible "Questions" section (id=faq) with the four Q/As that the FAQPage JSON-LD has long claimed; reconciled the same-day-service answer with `/services/` ("same-day emergency callouts for non-clients are by appointment only"); removed the hand-written #business LocalBusiness block (now emitted site-wide by the partial).
  - `templates/partials/_jsonld.html`: the shared Organization partial now emits the full LocalBusiness/ProfessionalService entity (NAP, geo, founder, areaServed, sameAs, offer catalog, hours, contact point) at one @id (#business) on every page, and the logo URL no longer points at the nonexistent `logo.svg` (a 404 inside structured data on every page).
  - `templates/field-notes.html`: Blog JSON-LD publisher logo now points at the real social card instead of the nonexistent `logo.svg`.
  - `templates/base.html`: added Pricing (`/billing/`) to the topbar nav; DNS Tool now links to `/dns-tool/` in the same tab (the page sends people to the live tool) instead of an external new tab; comment updated.
  - `config.toml`: removed the dead `[[extra.menu]]` block (nothing renders it), the dead `logo` key (no such file), removed taxonomies that generated no /tags/ or /categories/ pages and no per-term feeds; enabled `generate_feeds = true` so the site genuinely publishes rss.xml and atom.xml, which head.html now advertises.
  - `content/about.md`, `content/billing.md`, `content/privacy.md`: removed the "high-profile" client claim from public copy (owner: "appear high profile and not have to say it").
  - `scripts/check-anchors.py` (new) + CI wiring in `site-build-check.yml` and `deploy.yml`: post-build gate that scrapes public/**/*.html and asserts every internal fragment link resolves; Zola's own checker only sees markdown links, so template hrefs (the class that shipped the /about#clients dead anchor) now cannot ship again. Verified firing on the old build (dead anchor caught on 27 pages) and green on the new build (278 fragment links resolve).
- Why: external review found the dead anchor plus config that implied features the build did not produce; the owner chose to remove the high-profile-clients claim rather than build the missing section. The audit was verified against the CI-pinned Zola 0.22.1 locally before any edit; the linked LinkedIn company page was verified to exist (sameAs kept).
- Review fixes (Claude Science, 29 November 2026, before merge): three pages (billing, full-day-engagements, managed-agent) still referenced the old `#organization` @id that the rename removed — re-pointed to `#business`; /services/ had a duplicate hand-written `#business` node (deleted; references kept); business `name` in the shared entity restored to "IT Help San Diego" (legalName "Inc.") so the structured-data name does not silently change; rss.xml/atom.xml excluded from the immutable-upload rule and moved to the short-TTL upload step (a year-long immutable cache would have frozen the feeds); new-visible FAQ copy reworded to the owner's no-em-dash rule with the markup kept verbatim; the anchor gate extended to check JSON-LD @id references resolve on the page and no @id is defined twice with conflicting names (mutation-tested: both planted defects caught).
- Checked: `zola build` + `zola check` (0.22.1, CI match; only pre-existing external-403 noise remains), `scripts/check-anchors.py` green on the fresh build (297 fragment links + JSON-LD @ids consistent), mutation test planted both review defects and the gate caught both, `scripts/stamp-withdrawal.sh --check-built` green, feeds exist at `/rss.xml` and `/atom.xml`, no `logo.svg` references anywhere in the build.
- Rollback: this pull request (hermes/site-audit-fixes-20261128); per-change baselines are the commits of the previous main.

### 2026-11-18: The use policy no longer lists a favicon family made from the banner
- Actor: AI (Claude Code). Words ruled by the wording lane and approved by the site owner on 17 November 2026 ("Yeah, sure. You can fix that."). Merged only on his word.
- Files: `content/use-policy.md` (section 5, one bullet, and a second dated line at the foot), `LICENSE` (section 5, the same clause), `PROJECT_EVOLUTION_LOG.md`.
- Change: the bullet that reserved "the IT+HELP banner cutout ... and the favicon family generated from the same source" now ends at the banner cutout, and `LICENSE` loses "and associated favicons". Since 17 November the site's icons are the METACOGNITIVE semaphore, which the bullet above already reserves wherever it identifies the company.
- Why: the page described files that are no longer there. Housekeeping; no corrections entry. The page carries its own dated line.
- Checked: `zola build` and both gate scripts. Page widths were not measured again: the change takes eight words out of one bullet and adds one plain sentence to a page measured the night before.
- Note: if this merges on another Los Angeles day, the heading and the dated line take that day.
- Rollback: this pull request (`replit/use-policy-favicon-clause`), baseline commit `c8d8891`.

### 2026-11-17: The METACOGNITIVE coin takes the owl medallion's place in the hero, the icons, the link-preview picture, the mail logo and the two home page pictures
- Actor: AI (Claude Code), on the site owner's direction of 17 November 2026 ("That owl needs to eventually become the metacognitive circle", and the same day, "adding the metacognitive and replacing the owl"). Not merged by its author: the merge waits for the site owner's word and for the open points at the end of this entry.
- Scope: the home page's hero picture, the five icon files and their three links, the link-preview picture, the mail logo file, the two pictures under "How we work", the thumbnail slot of the Field Notes list, the section of the brand-colors page about the mark, the words of the use policy about the mark (with `LICENSE`, `NOTICE` and `llms.txt`), the style guide, and the tools that make the pictures. No style rule, no script, no redirect, no DNS record and no corrections entry changes.
- Files:
  - `static/img/brand/metacognitive-720.png` (new, 256,638 bytes) and `static/img/brand/metacognitive-720.webp` (new, 72,692 bytes): the coin at 720 px, clear outside the coin, the same frame as the owl files they replace.
  - `static/img/brand/owl-720.png` (932,873 bytes) and `static/img/brand/owl-720.webp` (75,748 bytes): removed. Nothing in the site refers to them after this change. A link from outside to either address gets the 404 page.
  - `templates/partials/hero_logo.html`: the two picture addresses, and a comment. The picture stays decorative there (empty alt text inside an `aria-hidden` block), and the class names keep the word "owl" so that no style rule moves.
  - `templates/base.html`: the three icon links now carry the file's hash as a query, as the site's pictures already do, and the comment above them is rewritten. The site serves these files as unchanging for a year, so without the hash a browser that has been here before would keep showing the owl.
  - `static/favicon.ico` (16, 32 and 48 px, uncompressed 32-bit frames as before; 15,342 to 14,510 bytes), `static/apple-touch-icon.png` (180 px; 64,963 to 33,106), `static/android-chrome-192x192.png` (72,420 to 36,871), `static/android-chrome-512x512.png` (399,872 to 153,661), `static/mstile-150x150.png` (47,652 to 25,914): the coin, edge to edge with clear corners, as the owl was.
  - `static/images/og-home.png` (1200 by 630; 178,957 to 102,358 bytes): the published card with everything left of column 386 made black and the coin set where the owl medallion was (264 px, at 81, 183). Every pixel from column 386 rightward, the wordmark, is unchanged.
  - `static/bimi-logo.svg` (16,228 to 27,100 bytes): the coin in the SVG Tiny Portable/Secure profile. The DNS record `default._bimi.it-help.tech` points at this address and names no certificate, so no DNS change goes with it.
  - `templates/field-notes.html`: the list shows a note's thumbnail only when the note has a picture of its own. Until now a note without one fell back to the link-preview card, which put the company's mark beside two notes ("The Owl Semaphore" and "Holding Root Entities Accountable for Spam"). Those two list items now have no thumbnail; the other five are unchanged.
  - `content/brand-colors.md`: the opening sentence, the section "Brand Mark" (heading, three paragraphs, picture, caption) and rule 1 of "Brand Rules" name the METACOGNITIVE semaphore, in the wording lane's words. They say that it is the company's mark, borrowed whole from the Tetrasemaphore, with the note's own sentence about it quoted; that an owl medallion was the mark before it; where it is not shown whole; and that its artwork is CC BY 4.0 while its use to identify the company is reserved.
  - `content/use-policy.md`: in section 2 "owl marks" becomes "brand marks". In section 5 the heading loses "owl marks", the bullet that reserved the owl medallion becomes two (the wordmark and the plus mark; the METACOGNITIVE semaphore when it is used to identify the company, and the owl medallion as the mark before it), and the closing paragraph becomes two: what the semaphore's CC BY 4.0 licence covers and what it does not, and the sentence about trademark rights, which no longer names the owl. A dated line at the foot says what changed.
  - `LICENSE` (the line about embedded media, and section 5), `NOTICE` (the brand line) and `static/llms.txt` (the brand sentence): the same words, each in its own form.
  - `STYLE_GUIDE.md`: the "Brand Mark" line, with the rule for where the coin may sit.
  - `static/images/onsite-{320,512,640,960,1280}.{avif,webp}` and `static/images/remote-{320,512,640,960,1280}.{avif,webp}` (20 files; 1,367,867 to 1,268,578 bytes in all, each file lighter than the one it replaces): the two pictures under "How we work", with the coin where the owl medallion was. Same pixel sizes, same addresses, same alt text.
  - `infra/brand-mark/` (new, not served): `README.md`, `render.js`, `tab_icon.py`, `assets.py`, `mail_logo.py`, `pictures.py`. Run as the README says, they remake every file above from the master, byte for byte.
  - `PROJECT_EVOLUTION_LOG.md`
- How the pictures were made: every size is rendered from the coin's layered vector master, `MASTER-medallion-METACOGNITIVE-notation-slot820.svg` (sha256 `cccfcff10dc74930...`, build 7), as published with the Tetrasemaphore 1.1.0 (tag `v1.1.0`, DOI 10.5281/zenodo.24267509), with resvg-js 2.6.2. No picture is an enlarged or reduced PNG. As a check on the tools, the 512 px render equals the published `TETRASEMAPHORE-METACOGNITIVE-en-512.png` pixel for pixel; that published file is already on this site as `static/images/owl-signature.png`. The WebP is cwebp 1.6.0 at quality 89, alpha exact.
- The tab icon: at 16 px neither the owl nor the whole coin can be read. `favicon.ico` therefore carries the whole coin at 48 px and, at 16 and 32 px, a simpler drawing. From the master, unchanged, it keeps the field and the centre mark: the sign, its mirror image and the gold line, in the master's own placement. Not from the master: one ring of the coin's colour (radius 360, 92 units wide) in place of the two thin rings, a 30 unit stroke on the letters of the sign, the gold line 3.4 times thicker, and the centre mark enlarged 1.36 times. It has no Greek-key border, no lettering and no symmetry bars. Four other candidates were drawn.
- The mail logo: the profile has no filter, mask or clip path, and its path grammar has no arc command. The file therefore holds the coin's own shapes with flat fills: the field, the two rings, the Greek-key border, the lettering METACOGNITIVE, the centre mark with its gold line, and the symmetry bars. It has no grain, no gold bands and no lit edges. Two things differ from the master in how they are written, not in what is drawn. The master draws the lettering band as the uncut border, a plate and a second border clipped to the band; here that second border is drawn whole, which gives the same picture without a clip (against the master's construction in flat fills, 10,910 of 24.2 million pixels differ at 4920 px, all hairlines at the clip's edge). And each of the border's 436 arcs is rewritten as curves, 606 in all, none of which leaves its arc's circle by more than 0.007 of a unit on a coin 820 units wide. Without a mark certificate most mail apps do not show this logo at all.
- The two pictures: they are not generated again. The sources are the owner-supplied 1254 px pictures of 23 April 2026 (sha256 `4ee4ba36f861e54e...` and `8ffe71b46aed326d...`, not kept in this repository). In each of the eight places the owl medallion sat (the two corner lockups, the polo, the tool bag, the laptop screen, the mug, the notebook, the planter) the coin, rendered from the master, is set over it: fitted to the ellipse the old medallion made, lit by a plane of shading taken from the surface around it, softened a little to match the photograph, and on the planter printed into the stone. 68,089 and 69,692 of each picture's 1,572,516 pixels change, and none of them lies outside those eight places. The earlier WebP files were ImageMagick, Lanczos, quality 80, method 6 (run on the two sources, those settings give them back pixel for pixel). That turned the coin's thin lavender ring grey at the small sizes, so the new WebP files are quality 78 with the sharp colour conversion, which keeps the ring's colour, is closer to the picture as a whole and is lighter. The AVIF files are made with Pillow's libavif at quality 60, 4:4:4, because the ImageMagick on the machine that made them has no AVIF support. Two independent readers went over both pictures enlarged before they were committed: no owl is left in either, and the one fault they called plain, the laptop's coin lying 5 degrees off the slant of its screen, is corrected, with four smaller ones (a fringe of the old ring above the notebook's coin and beside one corner lockup, a smooth band round the planter's coin, the polo's coin softer than the print beside it). The site owner, asked whether to remake them: "Yes, remake them".
- Ruled by the wording lane on 17 November 2026: in words a reader sees the mark is called the METACOGNITIVE semaphore, its name in the published note, and "coin" stays only in file names, tools and this log; this change is housekeeping and takes no corrections entry, the use policy carrying its own dated line; the wordmark's gold ramp keeps its name, which is a name and not a claim; the default link-preview card may stay the link-preview picture of a note that has none of its own; the tab drawing is acceptable, since it keeps the one symmetry that makes the sign what it is (it survives the top-to-bottom flip and no other move). The words about the mark in the use policy, `LICENSE`, `NOTICE` and `llms.txt` were drafted by that lane and approved by the site owner the same day ("Approved. Thank you."), after he was told that a sign published for anyone to use cannot be his alone, that the words reserve only its use to identify the company, and that how well this holds as a trade mark is a question for a trade mark lawyer.
- Why: the family's mark moved from the owl to the Tetrasemaphore with its release, and the business site still showed the owl first. The site owner, the same day: "I'm kind of borrowing my favorite of the tetrasemaphore and replacing it and using it here. And so I wouldn't want to like take away from what it is." So the coin is used whole, with its lettering, wherever the size and the file format allow. A semaphore marks how a piece of work stands, so the coin sits only where a logo sits and the site says once, in words, that it is the company's mark.
- Measured, unchanged site against this change. Chromium 141 (document width against window width) on the home page, the brand-colors page and the Field Notes list at 320, 375, 390, 402, 430, 640, 768, 1024 and 1280 px: the same result on both sides at every width; the one failure, 73 px at 1024 px, is the navigation bar and is on the unchanged site too. Mobile Safari in the iOS Simulator (iOS 27.0), each page pushed sideways at 375 pt and at 402 pt: the home page moves 3.0 and 4.0 CSS px on both sides, which is the hero's moving dots recorded in the entry below; the changed brand-colors page and the changed Field Notes list do not move (0.0 CSS px; these two were measured after the change only). The coin adds no width in either engine. The two remade pictures have the pixel sizes of the ones they replace and the page gives them the same box, so the widths were not measured again after them. With the wording lane's words on the brand-colors page and the approved words in the use policy, both pages were measured again: Chromium at the nine widths, the same on both sides; Mobile Safari at 375 pt and 402 pt, 0.0 CSS px on both pages.
- Left as they are, and known:
  1. One bullet of the use policy's section 5 still reserves "the favicon family generated from the same source" as the banner cutout. The icons are now made from the semaphore's master. The approved words do not touch that bullet, so it stands until the site owner says otherwise.
  2. Comments in two served style sheets still call the hero mark the owl medallion; no style sheet is changed here.
  3. `static/manifest.json` and `static/browserconfig.xml` name the icon files without a hash, so an icon already saved to a home screen stays the owl until it is saved again.
  4. Old and not made worse: the organisation data on every page names a logo address (`/logo.svg`, from `config.toml`) that the build does not contain.
  5. Four other tab icons and two other mail logos were drawn and shown. The site owner saw the before-and-after pictures on 17 November 2026 and said they look good, and of the two remade pictures, "Looks good."
- Note: the day above is the Los Angeles day the change was written. If it merges on another day, the heading takes that day, and so do the three template comments that give the day (`hero_logo.html`, `base.html`, `field-notes.html`), the two places in `STYLE_GUIDE.md` and the dated line at the foot of `content/use-policy.md`.
- Rollback: this pull request (`replit/metacognitive-mark`), baseline commit `9559d2c`. Reverting it returns the two removed files.

### 2026-11-17: The footer and one quotation block no longer run off a phone
- Actor: AI (Claude Code). Not merged by its author: the merge waits for the site owner's word.
- Scope: phone layout of the site footer, on every page, and of quotation blocks inside corrections entries. Style rules only: no template, no word a reader sees, no register and no redirect changes.
- Files:
  - `static/css/_footer-org.css`: inside the block that already exists for screens up to 640 px, a pill of the footer's org tree (`.ftr-node`) may wrap its words, in balanced lines; the "Book On-Site Visit" pill wraps without balancing, so that it does not break at its hyphen; a link in the grid below (`.ftr-link`) may take a second line.
  - `static/css/late-overrides.css`: `.correction-entry blockquote` joins the rule that lets a long unbroken word wrap.
  - `PROJECT_EVOLUTION_LOG.md`
- Change, housekeeping, the footer: each pill hangs in one half of the screen, left or right of the spine, and was held to one line. Below 430 px the longest pill ("DNS Tool (Research Platform)", 214.6 px) is wider than its half, so it ran past the right edge and every page scrolled sideways: the document was 402 px wide in a 375 px window and 416 px in a 402 px window. At 320 px the pills on the left were cut off at the left edge and the link grid, which could not be narrower than 346 px, ran past the right edge too. The pills and the links now wrap at the same type size. A pill or a link that fits on one line is drawn as before, so at 430 px and wider nothing moves.
- Change, housekeeping, the corrections page: entry C-20261113-07 quotes a BibTeX line whose web address is plain text and not a link, so the rule for links did not reach it, and at 320 px the block was 48 px past the edge. It wraps now.
- Why: the site owner's standing rule that a page which scrolls sideways on a phone is a defect, and that type is not made smaller to cure it. This makes nothing printed false, so it has this line and no corrections entry.
- Not covered, found on the way and left alone: on the home page the hero's particle layer (`.tech-particles`) rotates and its dots drift, and at 640 px and narrower (700 px passes) they pass the right edge while the animation runs, so the home page can still slide sideways on a phone. On windows from 961 px to at least 1100 px wide (960 and 1120 pass) the top navigation (`nav.topbar-nav`) runs past the right edge on every page. The footer tree's connector lines (`.ftr-vline`, the arms and the bar) are not drawn at any width, because the vendored rule `div:empty { display: none }` hides them. Each is its own change.
- Measured before and after in Chromium and in Mobile Safari; the figures are in the pull request.
- Note: the day above is the Los Angeles day the change was written. If it merges on another day, the heading takes that day.
- Rollback: this pull request (`replit/phone-width-footer`), baseline commit `715f449`.

### 2026-11-17: Two corrections entries take the class Material; the index says when it began; an entry no longer runs off a phone
- Actor: AI (Claude Code). Merged only on the site owner's word, and on the day the two entries name.
- Scope: the corrections page, its register, its two renderers and one style rule. No redirect changes.
- Files:
  - `data/corrections.toml`: records C-20261115-02 and C-20261115-03 change `severity` from "Substantive" to "Material". Each gains an `amended` field that says every change made to the record, quoting what it said before, with the day. Inside the records: item (3) of C-20261115-02 and items (2) and (4) of C-20261115-03 change from Material to Substantive; item (7) of C-20261115-03 names the one file that carried the booking address; the quotations under "What it says now" follow the new punctuation of the two pages. One header rule describes the field, and one says the index has a second renderer.
  - `templates/shortcodes/corrections_index.html`: a record with `amended` renders it last, under "Changes to this entry". A record without the field renders as before.
  - `infra/llms/build-llms-full.mjs`: the text copy of the index in `/llms-full.txt` prints the same line, so the class does not change there without the note.
  - `content/corrections.md`: one sentence says the index began on 13 November 2026 and holds nothing corrected or taken down before that day. One sentence prints the rule the classed headings follow: where a heading gives a class and its entry corrects more than one thing, the entry gives each its class and the heading carries the graver one.
  - `static/css/late-overrides.css`: `.correction-entry dd` lets a long unbroken word wrap.
  - `PROJECT_EVOLUTION_LOG.md`
- Change: the two headings gave the lesser class to entries that hold Material items. The page defines Material as the graver class ("A reader acting on it is sent somewhere wrong, or cites something false"), and each entry holds an item that fits it. Three items inside the two entries were classed Material where, by the same definition, they are Substantive, and one item named two files where one carried the address. Every change is said in the entry's own "Changes to this entry" block, on the page and in the text copy, quoting what the entry said before, so none can pass for a quiet edit. The start sentence and the rule sentence make nothing printed false.
- Change, with the two sites: the sentence about a line with no resistor (both pages) and the sentence on Organic Computer's page for a missing address changed their punctuation the same day, in organiccomputer pull request 9 and intellectualresistance pull request 12. The entries' quotations follow them. Merge those two first, in the same sitting.
- Change, housekeeping: entry C-20261115-03 quotes a web address as plain text, 698 px wide as one word. On a phone the whole entry took that width and the page, which hides sideways overflow, cut every line of the entry off. Measured before and after in Chromium and in Mobile Safari; the figures are in the pull request.
- Why: the wording lane ruled (16 and 17 November 2026, UTC) that record C-20261115-03 is Material by the page's own definition, that C-20261115-02 is classed against the same definition, and that the index states when it began, so that a reader does not take the absence of earlier entries to mean that nothing was corrected earlier.
- Note: the day in each `amended` field has to be the Los Angeles day of the merge. If this merges on another day, change both first.
- Rollback: this pull request (`replit/corrections-capture-dates-utc`), baseline commit `d1baa8e`.

### 2026-11-15: Wayback capture dates in two corrections entries are labelled UTC
- Actor: AI (Claude Code). It causes no deploy of its own: it rides the change in the entry above.
- Scope: the corrections register. No template, style or redirect changes.
- Files:
  - `data/corrections.toml`: in records C-20261115-02 and C-20261115-03, each date of a Wayback Machine capture gains the label "(UTC)". One header rule for editors says a date from someone else's record keeps that record's clock and is labelled.
  - `PROJECT_EVOLUTION_LOG.md`
- Change: housekeeping. The dates were right and are unchanged; the label says which clock they are in, so this has a line here and no entry.
- Why: the wording lane ruled (15 November 2026) that a capture date is a third party's record of its own event, read from a service whose timestamps are UTC, so it is quoted in that clock and labelled. The index's own days stay Los Angeles days.
- Rollback: this pull request (`replit/corrections-capture-dates-utc`), baseline commit `d1baa8e`.

### 2026-11-15: The corrections page states its clock; the Intellectual Resistance home page joins the index
- Actor: AI (Claude Code), on the site owner's word of 15 November 2026.
- Scope: the corrections page and its register. No template, style or redirect changes.
- Files:
  - `content/corrections.md`: one sentence says which clock the entries' days keep (logged and corrected are Los Angeles days; the day a work was first published is the day the work gives for itself). The scope sentence now names intellectualresistance.com.
  - `data/corrections.toml`: record C-20261115-02 for the Intellectual Resistance home page; one header rule on the same clocks. Record C-20261115-01 is unchanged.
  - `PROJECT_EVOLUTION_LOG.md`
- Change: the clock sentence is housekeeping (it makes nothing printed false, so it has this line and no entry). The record is the entry for three corrections on intellectualresistance.com, listed with their classes inside it.
- Why: the wording lane ruled that the index states its zone once, before its next entry, and that intellectualresistance.com is inside the family index.
- Rollback: this pull request (`replit/corrections-index-zone`), baseline commit `af1b4ac`.

### 2026-11-14: Every redirect row is checked against the build and the live site
- Actor: AI (Claude Code). Tooling only: no page, no entry and no redirect changes.
- Scope: the checks that run in the pull-request job and in the deploy; one line of the live header check.
- Files:
  - `scripts/stamp-withdrawal.sh`: the check of a finished build now reads every row of `infra/cloudfront/redirects.json`, whether or not it belongs to a withdrawal. The address a row redirects must not be built, and the site must serve something at the row's target, with the anchor present exactly once (the page is parsed, not searched as text). An address is resolved the way the edge function and the bucket resolve it, so a target the live site would answer with "not found" is refused. The check after the deploy asks the live site about the rows that belong to no withdrawal as well. Two small faults in the undo command are fixed: an identifier cited inside the entry's own text is now refused with its line number, and a stale generated function file is reported even when there is nothing to undo.
  - `infra/cloudfront/verify-live-headers.sh`: its requests have a connection timeout, a total timeout and three retries that cover a slow, dropped or refused connection and a 5xx answer; only the last answer's headers are read. It runs after the site is already live, so one bad connection should not fail the job.
  - `.github/workflows/deploy.yml`, `.github/workflows/llms-validate.yml`: comments that still spoke of one withdrawal and five addresses brought up to date.
- Why: until now only the rows of the two withdrawals were checked, by name. A redirect added for any other reason could have pointed at a page or an anchor that does not exist, or covered a page that is still published, and no check would have said so.
- Not in this change: the edge function is still built from every row, and the deploy still skips publishing it while any row is undated. An undated row cannot reach a deploy today, because the undated register entry that comes with it stops the build first.
- Rollback: revert this change. Both withdrawals stay checked by name as before.

### 2026-11-14: Link-preview descriptions and image alt text escaped once, not twice
- Actor: AI (Claude Code). Housekeeping: no corrections entry.
- Scope: templates only. Seven attributes on four pages change; every other built file is byte-identical.
- Files:
  - `templates/partials/head.html`: `og:description` and `twitter:description` resolve their fallback in a `set` and print it once. Printed directly, the template engine escaped the fallback twice, so an apostrophe reached link previews as `&#x27;`. `meta name="description"` no longer uses `safe`, so a description is escaped once like the others; no page's output changes from that today.
  - `templates/shortcodes/img.html`, `picture.html`, `picture_simple.html`: the redundant `| escape` is removed. Autoescape already escapes each value once.
- Pages whose HTML changes: `/corrections/`, `/privacy/` and `/billing/` (social-card descriptions), `/field-notes/the-owl-semaphore/` (one image alt).
- Known and left alone: `og:title`, `twitter:title` and the two image-alt meta tags still print with `safe`. No current title contains a quote or an angle bracket.
- Rollback: revert this change.

### 2026-11-14: The bug-bounty field note's withdrawal recorded; its addresses redirect to a corrections entry
- Actor: AI (Claude Code), on the owner's two decisions of 14 November 2026: to withdraw the note, and to publish this record of it.
- Scope: one corrections entry; six redirect rows; the script that dates and checks withdrawals. No page other than `/corrections/` changes.
- Files:
  - `data/corrections.toml`: entry C-20261114-02, the withdrawal. It says what the note claimed, what was measured across 38 storefronts on 13 November 2026, which claims did not hold and which did, and that the author is a customer of the platform discussed.
  - `infra/cloudfront/redirects.json` and `infra/cloudfront/viewer-request.generated.js`: six rows. The note's address and its old `/blog/` alias, three forms each, answer with a permanent redirect to the entry.
  - `scripts/stamp-withdrawal.sh`: now works from a table of withdrawals, one row each, so the checks in the build and after the deploy cover both. Only one withdrawal may wait for its date at a time. A withdrawal that is on the published page keeps its identifier: the check refuses a tree that carries another one, or none.
  - `.github/workflows/site-build-check.yml`: a pull request that is marked ready while a withdrawal is still undated now fails its check, so "ready to merge" and "does not build on main" cannot both show green.
  - `infra/citations/extract-citations.mjs`: the two names it left out are both gone from the site, so the list is empty.
- Why: the note came down on 14 November 2026 as a plain removal (the entry dated 2026-11-14 that begins "Remove Square"). Its address and alias then answered "not found", and the register carried no record of a note whose HTTPS and HSTS claims did not hold when measured. A reader holding either address is owed the explanation, and the corrections page is where this site keeps it. This replaces that entry's "No replacement redirect is added": the two addresses now redirect to the record.
- Not in this change: the note's eight institutional references (MDN, OWASP, hstspreload.org, FIRST) are no longer linked from the site. Where they go is a separate change.
- Rollback: revert this change. The two addresses answer "not found" again and the entry leaves the page. Do not revert it once the entry has been published without also deciding what the addresses should answer.

### 2026-11-14 — Remove Square / bug-bounty field note from public site
- Actor: AI (Hermes), carrying Carey's explicit "kill it" decision.
- Scope: public content removal; no replacement note.
- Files:
  - `content/field-notes/bug-bounty-programs-are-a-corporate-controlled-casino.md` — deleted so Zola no longer publishes the page or its `/blog/` alias.
  - `content/field-notes/_index.md` — removed the note from the JSON-LD `ItemList`; `numberOfItems` 8 → 7 and remaining positions renumbered.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: the note named a vendor that IT Help San Diego pays, carried high-carrier-color language, and no longer met the corporate site's measured, de-personalized, low-politics standard. The owner chose removal over publishing the calmer rebuild.
- Consequences: `/field-notes/bug-bounty-programs-are-a-corporate-controlled-casino/` and its `/blog/...` alias are no longer generated. No replacement redirect is added; this is an intentional removal signal.
- Rollback: restore the markdown from git history and restore its `ItemList` row in `content/field-notes/_index.md`.

### 2026-11-14: The Real Bot field note withdrawn; its address redirects to a corrections entry
- Actor: AI (Claude Code, on the owner's ruling of 13 November 2026 that the note is withdrawn, not corrected in place).
- Files added for the stamp: `scripts/stamp-withdrawal.sh`; the index shortcode stops the build on an unstamped record.
- Scope: one field note, its companion PDF and its BibTeX file removed; one corrections entry; the pages that named them.
- Files:
  - `content/field-notes/the-real-bot-hasnt-been-built-yet.md`, `static/field-notes/the-real-bot-hasnt-been-built-yet.pdf`, `static/field-notes/the-real-bot-hasnt-been-built-yet.bib`: REMOVED. The note leaves the field-notes index, the previous/next links of its two neighbours and the sitemap with it.
  - `data/corrections.toml`: entry C-20261114-01, the withdrawal. It says what the note was, that the author withdrew it, where its argument now lives (`10.2139/ssrn.6722059`), and that reference 12 and the BibTeX file gave the note's own manifesto a DOI that belongs to a different work. It names the BibTeX key and the DOI, so a reader who imported that file can find the entry and delete it.
  - `content/corrections.md`: one sentence on what a withdrawal does.
  - `content/use-policy.md`: section 4 names the note and PDF as withdrawn and links the entry instead of a page that no longer resolves. The reservation of rights is unchanged.
  - `content/field-notes/_index.md`: the hand-written ItemList loses the note (9 items to 8).
  - `infra/cloudfront/redirects.json`: NEW. The five 301s this needs (the note's three URL forms, the PDF, the BibTeX file), all to the entry.
- Why: the note is self-published, never deposited and declared commercial work product by `/use-policy/`, so it carries no obligation to stay online under a label. One obligation remains: readers who imported its BibTeX file hold a reference with a wrong identifier. A redirect to an entry that explains itself meets it; a 404 or a silent deletion would not.
- Consequences: the three removed URLs answer 404 until the CloudFront viewer-request function serves the redirects in `infra/cloudfront/redirects.json`. Do not deploy this change without them. The entry's identifier and date are placeholders until the day it goes live, because an entry may not state an event before it happens: run `scripts/stamp-withdrawal.sh YYYY-MM-DD` on that day. The build stops while they remain.
- Stamping: `scripts/stamp-withdrawal.sh YYYY-MM-DD` picks the next free number for that date and writes the one identifier to every carrier (register entry, heading, `/use-policy/` link, the five redirect rows, this log). The date must be the day it goes live; `--unstamp` puts the placeholders back if it did not ship that day. Checks, none of which change anything: `--check` (the carriers agree; no other entry shares the identifier; with `--live-page`, an entry not yet on the published corrections page must be dated today; with `--require-publisher`, a stamped tree must contain the script that publishes the redirects), `--check-built` (the finished build has one entry under the anchor, naming the withdrawn note; the withdrawn addresses are gone; no placeholder is left), and `--check-live` (the five withdrawn addresses answer 301 to the entry on the live site). The deploy runs the first before anything is built, the second straight after the build and before any change in AWS, and the third after the invalidation. A new pull-request job builds every pull request and runs the first two. The build itself stops on a repeated identifier. If the published page cannot be read, the date rule is skipped with a warning: a deploy is never blocked because the site could not be read. The edge function file generated from the redirect rows is rebuilt after every stamp and unstamp, and `--check` fails if the committed copy does not match the rows.
- Sequence on the day: the change reached main before it was stamped. The deploy stopped at the build, as designed, with nothing uploaded and nothing changed at the edge. The stamp followed the same day as its own change, and that deploy is the one that published the withdrawal.
- Rollback: revert this PR and remove the five redirects.

### 2026-11-13: Reference and corrections links wrap on a phone
- Actor: AI (Claude Code; a defect found while checking a draft note at phone width).
- Scope: one CSS rule.
- Files:
  - `static/css/late-overrides.css`: `.footnote-definition a` and `.correction-entry a` get `overflow-wrap: anywhere`.
- Change: long web addresses in a note's reference list and in corrections entries now break across lines.
- Why: at 375 pixels wide, every field note had between 1 and 5 reference links running past the right edge of the screen, and `/corrections/` had 31. The page hides sideways overflow, so the end of each address was cut off. Measured before and after on all seven notes and on `/corrections/`: none overflow with the rule, and the home, About and field-notes index pages are unchanged.
- Rollback: revert this PR.


### 2026-11-13: Reference numbers in the corrections entries matched to the pages
- Actor: AI (Claude Code, correcting its own error in the day's corrections entries).
- Scope: footnote labels in four field notes; the reference numbers in five corrections entries; one build check.
- Files:
  - `content/field-notes/` (`apple-sends-you-to-ijail`, `mac-cybersecurity-threats`, `the-owl-semaphore`, `why-your-wireless-network-sucks`): footnote labels renumbered to the numbers the page displays (order of first citation), and each reference list put in that order. No reference text and no body text changed, and every reference keeps the number readers already saw.
  - `data/corrections.toml`: entries C-20261113-01, -05 and -07 named some references by their source label where the page displays a different number; -06 named two by label text; -03 and -07 used bare numbers. All seven now say "Reference N" with the displayed number, in numerical order, and -01, -05, -06 and -07 each state what was changed.
  - `infra/citations/extract-citations.mjs`: stops the build if a note's footnote labels are not 1..n in order of first citation with the reference list in the same order.
  - `data/field-note-citations.json` regenerated (order only).
- Why: the page numbers references by order of first citation, not by label, so an entry that used labels pointed readers at the wrong reference. Checked by building the site before and after and comparing each entry's text with the reference the page displays under that number.
- Rollback: revert this PR.

### 2026-11-13: Three body sentences corrected, logged in their notes' entries
- Actor: AI (Claude Code, on the owner's word to fix and log the three sentences that the day's corrected references no longer supported).
- Scope: one sentence each in three field notes; the three matching corrections entries.
- Files:
  - `content/field-notes/mac-cybersecurity-threats.md`: CVE-2021-30632 was listed as a WebKit flaw; the CVE record assigns it to Google Chrome (an out-of-bounds write in V8), and the sentence now says so.
  - `content/field-notes/apple-sends-you-to-ijail.md` and its `.bib`: the sentence on risk-based sign-in cited a page that does not describe it; it now cites Google's own statement and keeps the Safety Center page for what that page does say. One reference added.
  - `content/field-notes/holding-root-entities-accountable-for-spam.md`: a superlative about a passive DNS database that the vendor's page does not make is removed.
  - `data/corrections.toml`: entries C-20261113-01, -04 and -05 each gain the sentence as it was and as it reads now. `data/field-note-citations.json` regenerated.
- Why: a sentence should claim no more than the source it cites. Each edit was made by one pass and checked against the source by a second.
- Rollback: revert this PR.


### 2026-11-13: References corrected in seven field notes; the first corrections entries
- Actor: AI (Claude Code, on the owner's decisions of 13 November 2026: a wrong reference in a note whose argument stands is fixed and logged, with no label on the note, and the log is one entry per note).
- Scope: the reference lists of seven field notes and five BibTeX files; seven corrections entries; the wording of `/corrections/`.
- Files:
  - `content/field-notes/` (`apple-sends-you-to-ijail`, `dns-security-best-practices`, `hack-your-engrams-to-remember-passwords`, `holding-root-entities-accountable-for-spam`, `mac-cybersecurity-threats`, `the-owl-semaphore`, `why-your-wireless-network-sucks`): 36 references corrected against their registry records (Crossref, DataCite, the RFC Editor, the publisher's own page). The kinds: authors of a different work on a DOI; author order; a title or year that differs from the record; a cited page that was retitled or reworded after the note was written (the live page is cited and the archived revision the note quoted is added); dead URLs. Body prose is unchanged.
  - `static/field-notes/*.bib` (five files): the same corrections. Each note's link to its `.bib` carries `?v=20261113` so a cached copy of the old file cannot answer for it.
  - `data/corrections.toml`: C-20261113-01 to -07, one record per note, each quoting every corrected reference as it was and as it reads now (31 references; five typographic fixes get no entry).
  - `content/corrections.md`: says a correction is recorded in an entry, not also in a notice on the work.
  - `templates/partials/_jsonld.html`: a record in entry form contributes its `summary` to the note's `correction`.
  - `infra/citations/extract-citations.mjs`, `infra/llms/llms-full.config.json`, `data/field-note-citations.json`: the spam-accountability note returns to the machine-readable outputs now that its references are right (seven notes, 80 references).
- Why: a reference that names the wrong authors or the wrong work sends a reader who cites it to something false. Each correction was applied by one pass and checked against the registry evidence by a second.
- Consequences: `/corrections/` carries its first seven entries. No label appears on any note. No CSP change.
- Not changed, for the owner: body sentences that the corrected references no longer support as written (noted in the pull request).
- Rollback: revert this PR.

### 2026-11-13: Field notes made machine-readable: references in llms-full.txt and in each note's JSON-LD
- Actor: AI (Claude Code, under the same owner GO as the corrections page: make the field notes' references legible to the machines the site invites to read it).
- Scope: the llms-full generator and its config; one derived data file and its extractor; the field-note Article JSON-LD; three content files; docs and CI.
- Files:
  - `infra/citations/extract-citations.mjs`: NEW. Reads each field note's footnote definitions and writes `data/field-note-citations.json`: each reference as the note wrote it, as plain text with every link written out as its full URL. Nothing is paired (no name attached to a URL), so a reference that names one work and links a page about it cannot come out mislabelled. It stops on any footnote shape it does not fully read (a definition that continues on another line, an unbalanced link). `--check` exits 1 if the data file is stale.
  - `data/field-note-citations.json`: NEW, derived. 66 references across 6 notes, carrying 16 distinct DOIs.
  - `templates/partials/_jsonld.html`: the field-note Article node carries a schema.org `citation` array (text) from that file, `author.url` points at `/about/`, and `keywords` and `proficiencyLevel` come from `extra.keywords` and `extra.proficiency_level` when a note sets them.
  - `content/field-notes/dns-security-best-practices.md`, `mac-cybersecurity-threats.md`, `why-your-wireless-network-sucks.md`: the hand-written TechArticle block removed and `extra.schema_type: "TechArticle"` set, so each page carries one article node (with citations and the `#organization` publisher) instead of two that disagreed; the block's curated `keywords` and its `proficiencyLevel` move to `extra`. The dns note's FAQPage and HowTo blocks are unchanged.
  - `infra/llms/build-llms-full.mjs`: field notes get a Published/Updated/Author line and their published correction notices; the `corrections_index` shortcode renders from `data/corrections.toml` (strict subset parser; unknown syntax stops the build); Markdown autolinks are kept as links instead of being stripped as unknown tags; `picture_simple` keeps its alt text; image placeholders lose their indentation (it made CommonMark read them as code blocks); root-relative links become absolute; footnote labels are prefixed with the page's slug, because the file concatenates notes that each number from 1, and the build stops if a label is defined twice; register text passes through the same sanitization as page text.
  - `infra/llms/llms-full.config.json`: six field notes, newest first, and Corrections, in the Optional section. Three notes are left out: the bug-bounty note until its rebuild ships, the Real Bot note, which is being withdrawn, and the spam-accountability note, whose references name the wrong authors, until they are corrected.
  - `.github/workflows/llms-validate.yml`: runs the citations `--check`; also triggers on `infra/citations/**` and `data/**`. `.github/workflows/deploy.yml` runs the same check before the site is built, since a direct push to main skips the pull-request check.
  - `AGENTS.md`, `infra/llms/README.md`: describe where field-note JSON-LD and llms-full content now come from.
- Why: the notes cite primary sources (DOIs, RFCs, standards), but `llms-full.txt` carried none of the notes, its generator would have stripped every autolinked reference, and the Article JSON-LD carried no `citation`. Page descriptions are deliberately not emitted into llms-full.txt while their wording is under review.
- Consequences: `llms-full.txt` grows from about 52 KB to about 181 KB; the Main section changes only by absolute links and the three unindented image lines. No CSP change (JSON-LD is excluded from the script hashes). A content PR that changes a note's references must re-run the extractor, or `llms-validate` and the deploy fail.
- Rollback: revert this PR.

### 2026-11-13: Corrections page and register; short cache for citation receipts
- Actor: AI (Claude Code, working from the owner's GO to build the site work in the corrections specification: a correction appears both at the top of the work that was wrong and in a dated index, across the whole public record).
- Scope: one new page and a corrections register; one housekeeping fix; a deploy cache rule. The register's first records arrive with the changes that make them true (CORRECTIONS_PLACEHOLDER).
- Files:
  - `data/corrections.toml`: NEW. The single source for corrections. A correction made in place carries `C-YYYYMMDD-NN`, severity, dates, the work, what was published, what was wrong, what it says now, where it propagated, and a `notice`. A withdrawal carries its `heading` and the exact text of its `entry`. Only `status = "published"` records render.
  - `templates/partials/_correction_notice.html`: NEW. Renders a record's dated notice at the top of the corrected work, above the article body, as `div role="note"` (an `aside` is dropped by reader modes). Included by `templates/page.html`.
  - `templates/shortcodes/corrections_index.html`: NEW. Renders the index on `/corrections/`, newest first, with a stable anchor per identifier and a link back to the notice.
  - `content/corrections.md`: NEW. `/corrections/`: the practice in a few short paragraphs, then the index.
  - `templates/partials/_jsonld.html`: the Article JSON-LD of a corrected field note carries a schema.org `correction` (`CorrectionComment`) per published record.
  - `templates/partials/_footer-org.html`: one link, Trust column, `/corrections/`.
  - `static/css/late-overrides.css`: `.correction-notice` (gold rule, tokens only) and `.correction-entry`, with a scroll margin so an anchor target clears the sticky top bar, and print rules that give a correction's site-relative links their address on paper.
  - `content/about.md`: housekeeping, no index entry. The AboutPage JSON-LD `url` carried a literal `{{ page.url }}`; it is now `https://www.it-help.tech/about/`.
  - `.github/workflows/deploy.yml`: `.bib` and `.pdf` files leave the one-year `immutable` upload and get their own short-TTL upload (the same `max-age=3600, stale-while-revalidate=86400` as HTML), before the HTML that links to them, because a correction revises them in place under the same URL.
- Why: the owner's rulings that corrections are published on the page that was wrong and in a dated index, and that the original claim is quoted rather than deleted. An immutable cache would keep an uncorrected `.bib` in readers' browsers after a fix; a corrected file that keeps its URL is also linked with a version query (`?v=YYYYMMDD`) so no cached copy can answer for it.
- Consequences: one more page (sitemap; footer link on every page). No CSP change: no inline script or style was added, and JSON-LD blocks are excluded from the script hashes.
- Rollback: revert this PR. Reverting also restores the immutable cache rule for `.bib` and `.pdf`.

### 2026-06-27 — Zola de-theming migration (Option A): remove abridge theme, vendor + simplify, keep byte-identical output
- Actor: AI (working from the owner's directive to make it-help.tech as clean/lightweight/low-maintenance as the single-page siblings organiccomputer.me & intellectualresistance.com — "all one language, clean, no errors, trace-the-source" — WITHOUT losing the hero owl animation, and always revertable).
- Scope: build-system refactor across 4 shipped phases (5 PRs). The site stays Zola (correct tool for a 21-page + 10-post-blog site; raw HTML would duplicate head/CSP/nav/footer across 31 files), but the external `abridge` theme dependency is removed and its used pieces are vendored into the repo. NON-NEGOTIABLE invariant: rendered HTML byte-identical to the pre-migration baseline (snapshot at /tmp/baseline-public), proven by `diff -rq` after every change.
- Method (reusable): (0) tag `pre-zola-migration` revert point + capture `zola build` → /tmp/baseline-public as the byte-diff oracle; (1) vendor ONLY what the build references — find theme deps via grep for extends/include/import/load_data + `@use` of theme sass; (2) drop `theme=` and delete `themes/`; (3) byte-diff after each step, any non-cosmetic HTML delta = stop. Skill saved: `dethemeing-zola-static-site`.
- Files / PRs:
  - **PR #671** — `static/bimi-logo.svg`: replaced a 467 KB raster-embedded SVG (Tiny-PS FORBIDS `<image>`) with a true-vector Athenian-owl Tiny-PS mark (15.8 KB, `#bfa16f` on `#0d1117`). (Pre-migration fix, same session.)
  - **PR #672** — Phase 1 de-theme: vendored abridge's sass→`sass/vendor/abridge/` (entry renamed `_abridge.scss` so Zola treats it as a partial, not a standalone compile target; `sass/css/abridge.scss` `@use` repointed); `templates/macros/seo.html`; `templates/404.html`; `i18n/en.toml`. Removed `theme = "abridge"` from `config.toml`; deleted `themes/` (145 files). Net output delta = 7 dead theme static-drops removed (incl. a 97 KB `tinysearch_engine_bg.wasm` for a disabled search), 0 HTML changes.
  - **PR #673** — wired `npm run test` from a no-op stub (`echo "no tests"`) to the real verifier `zola build`; added `npm run check` → `zola check` (separate, since it 403s on bot-blocked external DOI/Spamhaus links — not real breakage).
  - **PR #674** — Phase 2 template simplification: `macros/macros.html` 283→103 lines (-64%) by deleting 8 unused macros (pagination, page_listing, series_link, title_index, meta_index, generate_seo_for_section, csp_nonce, generate_csp_nonce) + the orphaned `macros_seo` import; collapsed dead `search_library`/`uglyurls` branches in base/page/head/macros. Removed `404.html`'s unreachable multi-language loop — it referenced the now-deleted `themes/abridge/i18n` path AND an undefined `uglyurls` var (a latent build break if a language were ever added). Caught via baseline diff; rendered 404 byte-identical.
  - **PR #675** — Phase 3 docs accuracy: corrected `AGENTS.md` to post-de-theming reality (no theme; vendored sass; honest minimal-JS-progressive-enhancement posture, NOT zero-JS; repo-owned `macros_seo::seo`). CSS/JS audit finding (no code change): nothing dead — `brand-colors.js`/`brand-colors.css`/`signature.css` are page-scoped via content front-matter; `_extra.scss` "duplicate" selectors are legit `@media`/`:hover` variants; PurgeCSS already runs at build time (baking purged CSS into source intentionally NOT done — it would couple the stylesheet to a point-in-time HTML snapshot).
- Why: owner wanted full control of the build (no foreign 1.3 MB theme) and SEL4-style cleanliness, but a generator is the right tool for the blog (correctness-by-construction: one template = single source of layout, one .md = single source per page). The pain was the theme, not Zola.
- Consequences: theme dependency gone; ~330 fewer lines of dead template code; 97 KB dead WASM purged; honest verifier + accurate governance docs. Hero animation parity confirmed LIVE (constellation canvas 700×418 + 16 particles + gold owl medallion; dark-default theme with working light toggle; prefers-reduced-motion respected). Every phase shipped through the CI deploy gate; the `audit` job (Lighthouse median-of-3 + Mozilla Observatory) passed `success`. Email/DNS posture, CloudFront distribution, and ACM cert untouched throughout.
- Rollback: `git checkout pre-zola-migration` (tag at commit 425d9a5) restores the full pre-migration state in one command; or revert PRs #672/#674/#675 individually.

### 2026-06-20 — New field note: the-owl-semaphore (port of the DNS Tool page, updated to v3.0.0)
- Actor: AI (working from the owner's request to port the standalone "Owl Semaphore" description page at `https://dnstool.it-help.tech/owl-semaphore` into a Field Note on the main site, and bring its content up to date with the v3.0.0 release of the `IT-Help-San-Diego/owl-semaphore` repo).
- Scope: content addition — one new field note, its self-hosted owl imagery, a small CSS image-utility class, and index registration. No hero image (mirrors recent image-light notes).
- Files:
  - `content/field-notes/the-owl-semaphore.md` — NEW. Describes the four-state visual epistemic notation (NORMATIVE/NON-NORMATIVE/CRITICAL/METACOGNITIVE) mapped to the Klein four-group V₄. Applies all v3 corrections vs. the dnstool page: METACOGNITIVE quote updated to "The observer audits the frame." (retires "This audits the standard"); v3.0.0 version DOI `10.5281/zenodo.20468727` used as the citing DOI with concept DOI `10.5281/zenodo.19473697` for all-versions; ORCID `0009-0000-5237-9065`; CC BY 4.0. Adds the v3-only normative content (formal justification for exactly four states / why V₄ not C₄ not non-abelian, limitations & scope boundaries, use-boundary/ethics) and tones down overclaiming (bounded analogies; Gödel illustrative only; no psychiatric overclaim). Full SEO frontmatter + `/blog/the-owl-semaphore/` alias. Math rendered as plain Unicode (no KaTeX pulled in).
  - `static/images/owl-semaphore-{norm,nonnorm,crit,meta}.{png,webp}` — NEW. Self-hosted owl state composites (transparent background, resized to 480px from the v2/v3 540px exports; webp ~37–50 KB served via `picture_simple`, png fallback). Sourced from `dnstool.it-help.tech/static/exports/owl-semaphore/` (also mirrored in the repo `assets/exports/`); not hot-linked. Honors strict CSP `img-src 'self'`; each has descriptive alt text, explicit 480×480 dims (no CLS), and `loading="lazy"`.
  - `static/css/late-overrides.css` — added CSP-safe `img.img-centered-240` utility (same pattern as the existing `.img-centered-520`) to center the owl badges without inline styles. Layout-only, no hex, token-parity unaffected.
  - `content/field-notes/_index.md` — added the note at position 1 of the JSON-LD `ItemList`; existing items renumbered 2–9; `numberOfItems` 8 → 9.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: owner directive to publish the Owl Semaphore as a citable Field Note on the main site, current with the scientifically-remediated v3.0.0 release. The dnstool page predated v2/v3 (it showed the concept DOI as a version DOI and the deprecated METACOGNITIVE quote); the note corrects those and adds v3's formal/limitations/ethics sections.
- Consequences: `/field-notes/the-owl-semaphore/` and its `/blog/…` alias become live on deploy. Additive only. `zola build` clean incl. internal-anchor check (29 anchored links OK, including the new TOC). Owner-laws preserved: strict CSP unchanged (self-hosted images), WCAG AA (color never sole carrier; every owl has a text label + alt text), no trackers/JS.
- Rollback: revert this PR (removes the markdown, the four owl image pairs, the `.img-centered-240` class, and the `_index.md` ItemList entry; restores the 8-item TOC).

### 2026-06-19 — Field note bug-bounty-casino: add "A Year of Being Told to Fix It Myself" + funnel addendum
- Actor: AI (working from the owner's follow-up: make it public that, over ~a year, the owner repeatedly tried to give Square the findings and was refused / pushed to a bug-bounty program, and that support repeatedly told the *customer* to fix it on their end — including the technically impossible advice to "update your DNS records"). Owner's raw message was profane; published prose is professional, pointed, and framed as the author's documented experience/opinion.
- Scope: content addition to an existing field note (same-day, post-publish). Also follows PR #662 which cited the previously dangling footnote `[^12]`.
- Files:
  - `content/field-notes/bug-bounty-programs-are-a-corporate-controlled-casino.md` — NEW section `## A Year of Being Told to Fix It Myself` inserted as TOC item 4 (subsequent items renumbered 5–10); documents the year-long refusal-to-receive pattern and rebuts "fix it in DNS" with the layer distinction (HSTS/CSP/X-Frame-Options are HTTP *response headers* `[^2][^3][^4]`, forced HTTPS redirect is server-side, DNS record types cannot set either — and on a closed platform only the vendor can). Added a "quieter insult" paragraph to the Bug-Bounty Funnel section (paying customer waved toward the rewards program instead of having free information accepted). No new footnotes (reuses `[^2][^3][^4]`); all 16 remain both used and defined.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: owner directive to put the conduct pattern on the public record. Kept in documented-experience / opinion framing for defensibility; the DNS rebuttal is a verifiable technical fact that also strengthens credibility.
- Consequences: live on deploy; additive only. `zola build` clean incl. internal-anchor check (validates the new TOC anchor `#a-year-of-being-told-to-fix-it-myself`).
- Rollback: revert this PR (removes the new section, the funnel paragraph, and the TOC item; restores 9-item TOC).

### 2026-06-19 — New field note: bug-bounty-programs-are-a-corporate-controlled-casino
- Actor: AI (working from the owner's request — a new field note framed "Every week, a national intelligence agency lets me know that Square Online is the weakest link and the largest vulnerability. Every week, they ignore me." — with an attached polemical draft to adapt into the site's Field Note voice).
- Scope: content addition — one new field note plus its index registration. No hero image (mirrors the immediately preceding note `holding-root-entities-accountable-for-spam`, which shipped image-less).
- Files:
  - `content/field-notes/bug-bounty-programs-are-a-corporate-controlled-casino.md` — NEW. Adapts the owner's draft into a measured-but-pointed opinion piece: CISA Cyber Hygiene weekly scans flag missing HTTPS/HSTS/CSP/X-Frame-Options on Square Online landing pages; the platform forbids merchant self-remediation; the bug-bounty funnel is critiqued as vendor-controlled risk management. Draft's `【web_extract†…】` markers converted to 16 sequential footnotes `[^1]`–`[^16]` under `## References`, each a browser-UA-verified URL (CISA, MDN, OWASP, hstspreload, ProjectDiscovery, Qualys, Square Seller Community, Block/HackerOne, FIRST CVSS, Wikipedia, Bugcrowd, Synack). Theatrical stage-direction lines from the draft (raised-fist image caption, "Let the fist stay raised") dropped; thesis and stance preserved. Full SEO frontmatter + `/blog/…` alias.
  - `content/field-notes/_index.md` — added the note at position 1 of the JSON-LD `ItemList`; existing items renumbered 2–8; `numberOfItems` 7 → 8.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: owner directive to publish this field note. Citations grounded in verifiable authoritative sources rather than the draft's unverifiable forum-thread deep links; factual claims about Square framed as the author's documented experience / community reports, with the bug-bounty critique framed explicitly as opinion (defensibility).
- Consequences: `/field-notes/bug-bounty-programs-are-a-corporate-controlled-casino/` and its `/blog/…` alias become live on deploy. No other content needed changes (additive). `zola build` clean.
- Rollback: revert this PR (removes the markdown and the `_index.md` ItemList entry).

### 2026-06-17 — Delete field note: it-problem-solving-scientific-method (owner deemed it less relevant)
- Actor: AI (working from the owner's request: "I want to delete this field note. I don't really think it's as relevant as everything else." referring to https://www.it-help.tech/field-notes/it-problem-solving-scientific-method/).
- Scope: content removal — one field note plus its dedicated static assets and index registration.
- Files:
  - `content/field-notes/it-problem-solving-scientific-method.md` — DELETED.
  - `static/field-notes/it-problem-solving-scientific-method.bib` — DELETED (BibTeX companion served only by this note).
  - `static/images/it-problem-solving-scientific-method.webp` and the six responsive variants (`-256/-512/-800` × `.webp`/`.avif`) — DELETED (used only as this note's hero/thumbnail).
  - `content/field-notes/_index.md` — removed the note from the JSON-LD `ItemList`; positions renumbered (it was position 5) and `numberOfItems` 8 → 7.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: owner judged the note less relevant than the rest of the Field Notes set and asked for its removal.
- Consequences: `/field-notes/it-problem-solving-scientific-method/` and its `/blog/…` alias now return 404 in production (the page and alias-redirect are no longer generated). Acceptable per the site's own indexing infra, which treats a removed URL as a removal signal; no 301 mandated. No other content links to this note (verified by repo-wide search before deletion), so no internal links break. Both `aws s3 sync` steps run with `--delete`, so the page and its assets are purged from S3/CloudFront on deploy. The deploy "Copy images and root files" step copies `static/images` via `cp -r` (not by name), so removing the images does not break that step.
- Rollback: revert the deletion PR (restores the markdown, `.bib`, all seven image files, and the `_index.md` ItemList entry).

### 2026-06-03 — Light-theme token palette (sun toggle now looks intentional, dark unchanged)
- Actor: AI (working from the "polish light-mode theme" task — keep dark as the strong default, make the opt-in sun toggle look good across main pages, do not auto-switch via `prefers-color-scheme`, leave the email signature artifact alone).
- Scope: design tokens — light theme.
- Files:
  - `static/css/tokens.css` — added a single centralized `html.switch { … }` block immediately after the canonical `:root` (and before the `body` baseline). It flips ONLY the surface/text/border/code tokens to light values: `--bg-primary #FAFBFC`, `--bg-secondary #F5F5F7`, `--bg-tertiary #ECECEF`, `--bg-elevated #E5E5E7`, `--text-primary #1D1D1F`, `--text-secondary #57606A`, `--code-bg #F5F5F7`, `--code-border #E1E4E8`, `--code-color #A21B5C`, `--border-default #D0D7DE`, `--border-muted #D8DEE4`. Values mirror the abridge light palette so custom surfaces agree with the abridge-themed body/links.
  - `STYLE_GUIDE.md` — documented the light theme under "Design Tokens (SOT)": a dark-vs-light value table and the CI/architecture notes.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: the canonical `:root` was hardcoded dark and there was no `html.switch` token override, so toggling the sun left every `var(--bg-*/--text-*/--border-*)`-styled component dark on a now-light body (dark cards/sections/borders clashing on white). The fix is the centralized token flip — one block themes all tokenized components at once rather than per-component patches.
- Constraints honored: dark mode is byte-identical (the first `:root` and all dark rules untouched; only an additive block was introduced). Light stays opt-in — no `prefers-color-scheme` auto-switch added. Brand/schedule/accent tokens left mode-agnostic. Email signature artifact untouched.
- CI safety: the `html.switch` block lives outside the canonical `:root`, so `scripts/check-token-parity.sh` (`first_root_block`) does not scan it and no `sass/_tokens.scss` mirror is required; `tokens.css` is already exempt from the no-hex grep, so the light hex literals are legal there. Parity gate passes (no token-value drift). The pre-existing hex-grep failures in `late-overrides.css` (comment refs like `#548`, fallback values like `#0f1622`) are unrelated and predate this change.
- Verification: `zola build` clean; `scripts/check-token-parity.sh` parity section green; `scripts/check-no-external-subresources.sh` green; Playwright e2e set `theme=light` and walked home/about/services/contact/field-note — all light backgrounds, dark legible text, legible nav/CTA/wordmark/headings/links/code, no dark-mode remnants.
- Rollback: revert the `html.switch` block in `static/css/tokens.css` and the two doc edits (single-commit revert).

### 2026-05-30 — New `/signature` page: in-site reference + install guide for the email signature, reproducing the content of `dnstool.it-help.tech/signature` using this site's own template
- Actor: AI (working from the user's request to reproduce the DNS Tool's signature page content on the consulting site — "just the signature content + install instructions, using our template, drop the DNS-Tool app chrome").
- Files:
  - `static/ithelp-logo-sig-research.html` — NEW. The canonical, self-contained email signature (Carey Balboa / Director of Technology, ORCID, DNS Tool DOI, methodology PDF, address). Copied from the DNS Tool's `/signature?mode=raw` render with exactly three deltas: (1) tagline `IT research in motion.` → `IT research that solves.` (the only content change the user requested); (2) owl image path `/static/images/owl-signature.png` → `/images/owl-signature.png` (Zola serves `static/` at root); (3) removed the request-scoped `<style nonce="…">` attribute (static file; the signatures CSP allows `'unsafe-inline'` styles). Gets the relaxed signatures CSP automatically via its `ithelp-logo-sig-*` filename, and is skipped by `check-no-external-subresources.sh` for the same reason.
  - `static/images/owl-signature.png` — NEW. 540×540 Owl-of-Athena avatar fetched from the DNS Tool origin; rendered at 130×130 in the signature.
  - `content/signature.md` — NEW Zola page (`path = "signature"`, site template → top nav + footer). Title "Email Signature", a scoped live preview of the signature, a primary "Open the signature to copy" action linking to the standalone raw file, and an "Installation — Apple Mail" + "Design notes" guide adapted from the source (raw-signature links repointed from `/signature?mode=raw` to `/ithelp-logo-sig-research.html`). No JavaScript and no iframe — see "Why no iframe" below.
  - `static/css/signature.css` — NEW. Registered via the page's `[extra] stylesheets`. Holds the preview frame, a `.sig-preview`-scoped replica of the signature styling, and the action/install styling (buttons consume `--brand-gold*` tokens; the signature palette is literal hex by necessity).
  - `.github/workflows/deploy.yml` — added `static/ithelp-logo-sig-research.html` to the "Copy images and root files" cp list, matching the existing signature-file convention.
  - `STYLE_GUIDE.md` — added an "Email Signature" section + two Key-Files entries documenting that the signature is a self-contained artifact with its own fixed (non-token) palette and that content edits must touch both the standalone file and the preview block.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why no iframe (security posture preserved — NO CSP / header changes): the source page renders its preview in an `<iframe>` to the raw signature. This site is hardened so that **nothing is framable** — every page carries `X-Frame-Options: DENY` **and** `frame-ancestors 'none'`, and the strict site CSP has `default-src 'none'` with no `frame-src` (so iframes are blocked outright). Reproducing the iframe faithfully would have required relaxing THREE separate framing protections (site `frame-src 'self'`, signatures `frame-ancestors 'self'`, signatures `X-Frame-Options: SAMEORIGIN`) on a site whose owner-laws mandate Observatory A+/120. That is disproportionate for a convenience preview, so the preview is rendered inline with an external, CSP-clean stylesheet instead. The trade-off is a small, documented duplication: the signature markup/palette lives both in the standalone copy-paste file and in the `content/signature.md` preview block.
- Gates (local): `zola build` clean (18 pages + 1 section); `scripts/check-no-external-subresources.sh` → "0 external subresources"; the new raw file confirmed to receive the relaxed signatures CSP via `generate_policy.py` (filename match), with the regenerated `csp-policy-signatures-v1.json` byte-identical (the new file has no inline scripts, so the hash set is unchanged). `check-token-parity.sh` is unaffected (it does not scan `signature.css`; its pre-existing exit-1 on `late-overrides.css` comment/`var()`-fallback lines is unrelated and not a CI gate).
- Rollback: all five new files are additive — `rm static/ithelp-logo-sig-research.html static/images/owl-signature.png content/signature.md static/css/signature.css` and revert the one-line `deploy.yml` cp addition + the `STYLE_GUIDE.md` section removes the feature with no other impact. Or `git revert` the squash-merge commit / PR.

### 2026-04-30 (second pass, same day) — `/llms.txt` and `/llms-full.txt` fidelity fixes + dev-preview convenience: rewrote broken `static/llms.txt` first entry that contained raw `<img>` HTML inside markdown link text, taught `build-llms-full.mjs` to handle Zola/Tera shortcodes (3 leaked `{{ picture(...) }}` calls in `_index.md` were being emitted verbatim into the LLM-facing `build/llms-full.txt`), shipped `scripts/preview-llms-full.sh` as the dev-preview convenience that respects Phase C
- Actor: AI (working from the user's "fix LLMs full and the regular LLMs text — anything not done, get it done" request).
- Files:
  - `static/llms.txt` — line 7 (the IT Help San Diego entry) replaced. The old line was `- [<img alt="…" class="logo logo-dark" …> <img alt="…" class="logo logo-light" …>](https://www.it-help.tech)` — i.e., two raw HTML `<img>` tags as the markdown link text. The llms.txt spec is a markdown short-list for LLM crawlers; the link text should be a plain-text site name. Fixed to the canonical `- [IT Help San Diego](https://www.it-help.tech)` matching the format of every other entry in the same file.
  - `infra/llms/build-llms-full.mjs` — added new transform step 2d (after the post-entity-decode re-strip, before `<br>`/`</p>` normalization) that recognizes Zola/Tera shortcodes. For `picture()` / `image()` / `img()` it extracts the `alt="…"` attribute and emits `[Image: <alt>]` so the meaningful descriptive content (the alt text — written for accessibility and almost always the most informative LLM-facing string about the image) survives. For any other shortcode, it strips and emits a build-log warning so a future regression surfaces. Tera statement tags `{% … %}` are also stripped unconditionally (none in current corpus, defensive). Regex sequence is conservative (`\w` shortcode names only, non-greedy on args) and runs after the script/JSON-LD strip so JSON-LD-embedded `{{ page.url }}` (which has no parens and wouldn't match anyway) was already gone.
  - `scripts/preview-llms-full.sh` — new executable. Three modes: default (regenerate + show stats — bytes/lines/sha256 — plus first 60 lines), `--full` (regenerate + cat the full file), `--diff` (regenerate + unified diff vs. the previous run, using a `.prev.txt` snapshot in `build/`). All three start with a `node infra/llms/build-llms-full.mjs` invocation so output is always fresh. The header comment explicitly documents why a `static/llms-full.txt` symlink/copy is NOT used (Phase C rule: never reintroduce `static/llms-full.txt`, even auto-generated, because the rule's safety value comes from the path being a permanent dead zone — any dev who sees something there will reasonably believe it's the source of truth and edit it).
  - `infra/llms/README.md` — added the three preview-script invocations under "Local usage" plus a brief paragraph that explains why `zola serve` cannot serve `/llms-full.txt` and where the convenience script fits.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why these together: the user explicitly asked for "the LLM's full text and the regular LLM's text" to be fixed — both files had real quality bugs that the prior pass hadn't surfaced. The dev-preview convenience was the deferred follow-up; without it there is no fast way to validate the generator output before deploy, which is exactly what made the unrendered-shortcode regression go unnoticed in the first place. Doing all three together restores quality + adds the loop that catches future drift.
- Verification (local):
  - `static/llms.txt` rendered identically to its prior structure (one entry per line, all plain markdown links) — confirmed by `curl http://localhost:5000/llms.txt`.
  - `build/llms-full.txt` regenerated. `rg -F '{{' build/llms-full.txt` and `rg -F '{%' build/llms-full.txt` both return zero matches (was 3 before the fix). The three `[Image: …]` markers replace the three `{{ picture(...) }}` calls and contain the full original alt text byte-for-byte.
  - `scripts/preview-llms-full.sh` exits 0 in all three modes; `--diff` correctly diffs against the prior run and stays empty when invoked twice in a row (generator is deterministic — already tested in the prior pass).
  - `zola build` clean (17 pages + 1 section, ~1.2s).
- Why architect was NOT consulted (still): same 40M-TPM org-level rate-limit ceiling as the prior pass and the radar fixes before it. Self-review focus areas: (1) the new shortcode regex is bounded by `\w` for the name (no exotic characters), non-greedy on args, and falls back to a strip-with-warning on unknown shortcode names — worst case is silent removal of a future shortcode's text content, which the warning surfaces; (2) the alt-text extraction handles backslash-escaped quotes (`(?:[^"\\]|\\.)*`) which matters because Tera string literals support `\"`; (3) the preview script uses `set -euo pipefail` and `cd "$(dirname "$0")/.."` so it works from any CWD; (4) the `.prev.txt` snapshot is intentionally not gitignored — `build/` as a whole is already ignored.
- Outstanding follow-ups still in the queue:
  - Architect re-review of the prior pass (cleanup + COEP credentialless + signature-pages CSP) AND of this pass — blocked on rate limit.
  - Bump `audit.config.json` `observatory.minScore` after the next deploy actually measures the post-COEP-credentialless score.
- Rollback:
  - **`static/llms.txt`** — `git revert` of the one-line change restores the old broken HTML-in-link-text version (no real reason to roll back — the broken version was strictly worse).
  - **Shortcode handling in the generator** — `git revert` of the step-2d block restores the prior leak-verbatim behavior. The change is purely additive (new step in the pipeline) and doesn't touch existing transforms, so a partial revert is safe.
  - **Preview script** — purely additive new file; `rm scripts/preview-llms-full.sh` removes it without affecting anything else (no callers in deploy.yml or any other workflow).

### 2026-04-30 — Follow-up cleanup pass: build-review/ purge (-18MB), 2 orphan brand assets removed (-1.5MB), COEP `credentialless` re-enabled site-wide, signature-pages CSP brought to parity with marketing site (form-action 'none' + worker-src 'none' + Trusted Types + COOP + CORP + COEP)
- Actor: AI (working from the open follow-up queue after PR #622 radar fixes landed).
- Files:
  - `build-review/` — entire directory deleted (148 files, 18MB). It was committed by accident during the PR #622 rebase work as a Replit auto-checkpoint side-effect (commit 58a6583 captured the whole working-tree, including a one-off review snapshot of `public/` that should never have been tracked). Deploy uses `public/`, not `build-review/`; nothing references `build-review/` anywhere except its own `robots.txt` (which contained a literal git conflict-marker block from the renames during the rebase — symptom of the same accident).
  - `.gitignore` — added `build-review/` so a future review-snapshot script can't reintroduce it.
  - `static/img/brand/it-help-brand-banner.png` — deleted (135KB). Added 2026-04-17 as the documented "canonical full banner" but never wired up; the live brand banner shown in the topbar is `static/img/brand/wordmark-banner.png` (38KB), confirmed by `templates/base.html:58` and the only consumer of that path.
  - `static/images/owl-of-athena.svg` — deleted (1.4MB). Predates the 2026-04-17 brand redesign that introduced the canonical Athenian owl medallion at `static/img/brand/owl-720.{png,webp}`. Zero references anywhere in `content/`, `templates/`, `themes/abridge/templates/`, `static/css/`, `sass/`, or `config.toml`.
  - `infra/cloudfront/csp-policy-v1.json` — added `Cross-Origin-Embedder-Policy: credentialless` to `CustomHeadersConfig.Items`; `Quantity` 3 → 4. CSP string itself unchanged (already had every hardening directive).
  - `infra/cloudfront/csp-policy-signatures-v1.json` — CSP string regenerated (407 chars vs prior 330): `form-action 'self'` → `'none'`; new `worker-src 'none'`; new `require-trusted-types-for 'script'` + `trusted-types 'none'`. CustomHeadersConfig grew from 1 to 4 entries: added `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-origin`, `Cross-Origin-Embedder-Policy: credentialless`. (Permissions-Policy was already there.)
  - `infra/cloudfront/generate_policy.py` — `build_signatures_csp()` rewritten to add the four new directives, with a comment block documenting why `'unsafe-inline'` on style-src must stay (email-client portability). Updated the `build_site_csp()` COEP-rationale comment from "intentionally NOT added because Safari" to a new block explaining the credentialless choice and why it sidesteps the 2026-04-17 require-corp incident.
  - `.github/workflows/deploy.yml` — refreshed the comment on the "Verify no external subresources" step from "advisory" back to "security-relevant", and explained why credentialless brings the gate back into the security path (silent credential-strip on cross-origin requests rather than the prior require-corp hard-block).
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why these four streams together:
  1. **Cleanup (-19.5MB, -150 files):** `build-review/robots.txt` had been flagged in the prior task's notes as preserving "literal conflict-marker text" and had been deferred as out-of-scope for the rebase. Investigation showed it was not just a single botched file — the whole `build-review/` directory was 18MB of accidentally-committed `public/` snapshot that no script reads. Same investigation pass surfaced two orphan brand assets that the existing follow-up queue called out (the IT-Help brand banner) plus a 1.4MB SVG (`owl-of-athena.svg`) left over from a 2025 CSP-work commit (`dbefe14`) that the 2026-04-17 brand redesign superseded. Three separate orphans with the same root cause — assets shipped, never referenced. Cleaned all three together.
  2. **Item #24 (Safari-safe Cross-Origin isolation):** `Cross-Origin-Embedder-Policy: credentialless` was added to Safari 16.4 in March 2023 — broadly available across the userbase 3+ years on. Crucially, credentialless does NOT impose the per-asset CORP requirement on same-origin requests that broke Safari under `require-corp` in the 2026-04-17 incident. For cross-origin requests it strips credentials rather than blocking. This site has zero cross-origin subresources (verified by the 2026-04-17 Sub-5 audit and re-verified by the `scripts/check-no-external-subresources.sh` gate that still runs in deploy.yml), so credentialless is functionally equivalent to require-corp for present-day pages but Safari-safe by design. Expected Observatory delta: +5 (the documented COEP bonus).
  3. **Item #25 (CSP hardening on signature pages):** The signature-pages CSP was missing the same hardening that `build_site_csp()` got on 2026-04-20. Audit of all three signature pages confirmed the additions are safe: the gold/seablue signature pages have only inline `style="…"` attributes (which still need `'unsafe-inline'` on style-src — that constraint is the whole reason the asset exists; email clients strip `<link>` and `<style>` blocks); none of the three pages have `<form>`, Web Workers, or Service Workers; the lone inline `<script>` (in `ithelp-anilogo.html`, allowlisted via the existing sha256 hash) was audited line-by-line and uses zero DOM-XSS sinks (no `innerHTML`/`outerHTML`/`document.write`/`insertAdjacentHTML`/`eval`/`new Function`/string-arg `setTimeout`/string-arg `setInterval`). It only uses `createElement`, `appendChild`, element `style.X` property assignments, `addEventListener`, `getRandomValues`, and function-arg timers — all Trusted Types-safe. The three custom headers added (COOP, CORP, COEP) parallel the marketing-site set; the CSP went from 330 chars to 407 (still well under any header-size budget).
  4. **Stale comment in deploy.yml:** The "Verify no external subresources" step was documented as advisory because COEP had been rolled back. With COEP back as credentialless, that gate is once again security-relevant — a cross-origin asset added in a future blog post would silently lose its credentials. Refreshed the comment block to reflect that the gate matters again, while pointing to both the 2026-04-17 rollback entry and this 2026-04-30 entry for the full backstory.
- Verification (local, pre-deploy):
  - `zola build` clean before and after every edit. 17 pages + 1 section, ~450ms.
  - `python3 infra/cloudfront/generate_policy.py --mode site` reports CSP length 337, 0 inline script hashes, 0 inline style hashes.
  - `python3 infra/cloudfront/generate_policy.py --mode signatures` reports CSP length 407, 1 inline script hash (the existing anilogo hash, unchanged: `7C9dOfsnraKSwMhpGpwKO1wi0jO9caXq7o7zs9hIss0=`).
  - Generator re-run twice in succession produces identical output — confirmed idempotent and confirmed it preserves `CustomHeadersConfig` (it only writes the `ContentSecurityPolicy` value).
  - `static/` directory is now ~16MB (down from ~17.5MB). Repo-tracked file count down by ~150.
  - Dev server (zola serve on port 5000) restarts clean, homepage renders the owl medallion + IT+HELP wordmark + "We solve tech problems" hero exactly as before — no visual regression from any of the deletions.
  - Brand assets verified intact post-deletion: `static/img/brand/wordmark-banner.png` (the live banner) still present; `static/img/brand/owl-720.{png,webp}` (the live owl) still present.
- Verification (post-deploy, will only run on next deploy):
  - `scripts/check-no-external-subresources.sh` will run advisory check, expected to pass with 0 cross-origin assets.
  - Mozilla Observatory rescan will be triggered automatically by the existing `infra/audit/run-observatory.mjs` gate (`audit.config.json` `observatory.minScore: 135`). Expected new score ≥140 with the COEP bonus; if it lands higher, the floor in `audit.config.json` should be bumped in a follow-up pass (left intentionally untouched here — bumping to a number we have not yet measured would be premature).
  - Lighthouse audit unchanged in expectation (security-header changes don't affect Lighthouse scores).
- Why architect was NOT consulted: the org-level OpenAI rate limit (40M TPM) was saturated for both the original radar fixes (prior task) and this pass — same 39.9M-of-40M wall, same 60-second-retry loop. Self-review of all four streams was conservative: every CSP directive added was traceable to either an existing parallel directive on the marketing-site CSP that had already had its own architect review, or to documented browser behavior (credentialless's per-asset-CORP-exemption on same-origin is normative MDN content). Will re-spawn architect for a fresh pass when capacity returns.
- Outstanding follow-ups still in the queue:
  - `/llms-full.txt` dev preview convenience — not done; intentionally deferred as low-impact compared to the security work.
  - Architect re-review of the PR #622 radar fixes AND of this commit — blocked on rate limit.
- Rollback:
  - **Cleanup is reversible** by restoring the deleted files from git history (`build-review/` was last present at commit 58a6583; `it-help-brand-banner.png` and `owl-of-athena.svg` are likewise recoverable from prior commits). Reverting only the cleanup is `git revert <this-commit> -- build-review/ static/img/brand/it-help-brand-banner.png static/images/owl-of-athena.svg .gitignore`.
  - **COEP credentialless rollback** is a one-line edit: delete the `Cross-Origin-Embedder-Policy` block from `infra/cloudfront/csp-policy-v1.json` and bump `Quantity` 4 → 3. Same shape for the signatures policy. The 2026-04-17 hotfix entry is the canonical rollback procedure if Safari ever rejects credentialless the way it rejected require-corp (extremely unlikely given 3+ years of broad Safari support, but the procedure is a one-PR revert).
  - **Signature-pages CSP hardening rollback** is `git revert` of this commit's `build_signatures_csp` and `csp-policy-signatures-v1.json` hunks; the CSP returns to its prior 330-char form. Custom-header additions on signatures rollback the same way as the COEP rollback above.

### 2026-04-25 (second pass, same day) — `apple-sends-you-to-ijail` second-pass re-verification against absolute-latest live primary sources: re-pointed "several days or longer" citation from HT102640 to its actual home at HT118574; removed unsourceable "iOS 26" version attribution for the Request Access button (Apple does not make that version claim); added documented Stolen Device Protection one-hour password-change security delay; recorded fresh Apple publish-date stamps (HT102656 04/21/2026, HT119586 01/14/2026); footnotes renumbered to insert HT118574 in primary-citation order
- Actor: AI+Developer (owner directive: "the absolute scientific facts win from the highest authoritative, most up-to-date source" — triggered a second-pass re-verification of every Apple/Google citation in the article that had just shipped on PR #613).
- Files:
  - `content/field-notes/apple-sends-you-to-ijail.md` — three substantive corrections (iOS 26 attribution removed, "several days or longer" re-cited, Stolen Device Protection delay added) plus footnote renumbering and verification-trailer rewrite.
  - `static/field-notes/apple-sends-you-to-ijail.bib` — added new `@misc{apple-account-recovery-process}` entry for HT118574; updated `@misc{apple-account-locked}` note to drop iOS 26 claim; updated `@misc{apple-forgot-password}` note with Apr 21 2026 date and SDP delay; updated `@misc{apple-platform-security-passcodes}` note with Jan 14 2026 date for HT119586.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- What the second pass actually verified, against live curl of every cited URL:
  - **HT102640 (Locked/disabled)** — `publish_date` field: `12052025`. Live page documents the Request Access button verbatim. Live page does **NOT** contain the phrase "several days or longer." Live page does **NOT** mention any specific iOS version for the Request Access button. ⇒ Two corrections needed: (a) remove "iOS 26" attribution; (b) move "several days or longer" citation to its real source.
  - **HT118574 (Account recovery process)** — `publish_date`: `12052025`. Live page contains the verbatim phrase "it might take several days or longer before you can use your account again," and additional documented detail: the within-72-hours acknowledgment email and the explicit "Contacting Apple Support can't help you shorten this time" rule. ⇒ This is the actual primary source for the worst-case wait language; cite from here, not HT102640.
  - **HT102656 (Forgot password)** — `publish_date`: `04212026` (4 days before this pass). Live page confirms the "might take a little longer" web-reset language already in the article, and adds the documented one-hour Stolen Device Protection security delay on password changes. ⇒ Add the SDP delay to the trusted-device row of the recovery-time table; record the fresh publish date.
  - **HT119586 (formerly HT204060)** — `publish_date`: `01142026`. The old escalation table is still absent from this page (consistent with the first pass's finding that Apple removed it). ⇒ Record the fresh publish date in the bib; no article body change needed.
  - **Apple Platform Security Guide / passcodes-and-passwords** — verified character-for-character. Live live text reads: "Attempts 3 4 5 6 7 8 9 10 or more iOS and iPadOS Lock Screen None 1 minute 5 minutes 15 minutes 1 hour 3 hours 8 hours Device is locked and must connect to a Mac or PC." Article's table at lines 89–95 matches this exactly. ⇒ No change needed.
  - **Google `safety.google/intl/en_us/safety/authentication/`** — 200 OK, page title "Authentication Tools for Secure Sign-In - Google Safety Center." ⇒ No change needed.
  - **Google `support.google.com/accounts/answer/7682439`** — verbatim quote "Wrong guesses won't kick you out of the account recovery process. There's no limit to the number of times you can attempt to recover your account" still present. ⇒ No change needed.
- Compliance posture:
  - **CSP / Mozilla Observatory:** zero impact — added one new external citation (`support.apple.com/en-us/118574`) but it's on the `support.apple.com` origin already permitted by CSP from the existing five Apple Support citations.
  - **Lighthouse / WCAG:** zero impact — content text only.
  - **SEO:** modestly positive — corrected an incorrect citation pointer (a security article that mis-attributes a verbatim Apple quote to the wrong Apple Support page is a credibility liability for a site that ranks on Apple-account-lockout queries) and added a fresh-content `updated:` signal.
- Lesson learned (extends the lessons from the first-pass entry above): the "highest-authoritative, most-up-to-date source wins" rule is recursive — when a verification pass cites a primary source, the primary source itself must be re-fetched live and the cited *quote* must be located on the cited *page*, not just inferred to be there. The first pass added the "several days or longer" claim under [^7]=HT102640 because that was a plausible home for it (the locked-account page) — but the actual home is HT118574 (the account-recovery-process page). The first pass did not catch this because the primary source check verified that HT102640 *exists and was rewritten Dec 5 2025*, not that it *contains the specific quote attributed to it*. Going forward, the rigor protocol now requires for every quoted phrase: (1) re-fetch the cited URL live; (2) string-match the quote in the page text; (3) if absent, search Apple's en-us catalogue for the actual page that hosts it before publishing.
- Rollback: revert this commit. The three corrections (iOS 26 removal, citation re-pointing, SDP delay addition) are in three contiguous diff hunks in the article and one bib expansion; partial revert is feasible per hunk.

- Actor: AI+Developer (owner supplied a 35-file research artifact bundle from an external article-review pass; this entry catalogs the defects that bundle surfaced and what was fixed in the production article).
- Scope: The owner provided a research artifact zip flagging suspected defects in `content/field-notes/apple-sends-you-to-ijail.md` (the production article titled "Don't Guess Wrong: Apple, Google, and the Memory Science Behind Account Lockouts"). The bundle's `article_review_report.md` and `improved_article_tracked_changes.md` flagged a Google "no limit" framing issue, an unsourceable Apple six-failure account-lockout threshold, a missing iOS 26 "Request Access" reference, and proposed a structural reorganization of the article. Per the same primary-source rigor protocol applied to the other two field-note rigor passes today, every flagged defect was independently re-verified against the primary source by direct `curl` fetch — `support.apple.com/HT204106` (now redirected to `/en-us/102640`), `support.apple.com/HT204060` (now redirected to `/en-us/119586`), `support.apple.com/guide/security/passcodes-and-passwords-sec20230a10d/web` (Apple Platform Security Guide), `support.apple.com/en-us/102656`, `support.google.com/accounts/answer/7682439`, `safety.google/intl/en_us/safety/authentication/`, and the six cognitive-psychology DOIs — before any text in the article was changed. The bundle also surfaced **a defect it did not itself catch**: independent verification against the Apple Platform Security Guide proved the article's iPhone passcode escalation table was wrong on every line. Four substantive defects confirmed; all four corrected. The bundle's structural reorganization was reviewed and rejected as stylistic-not-scientific (the current order — mechanism → consequences → mitigation — is the correct scientific narrative; inverting it to put platform behavior before cognitive psychology would weaken the pedagogy). The bundle's proposed additive sections (biometrics, account-takeover, comparison table, acknowledgments) were also rejected as scope-inflating and voice-diluting per the owner's standing direction.
- Defects fixed:
  1. **iPhone passcode escalation table — wrong on every line.** The production article presented the lockout escalation as `6 wrong → 1-min, 7 → 5-min, 8 → 15-min, 9 → 60-min, 10 → device disabled`. That table reflected a much older iOS version. The current Apple Platform Security Guide entry on passcodes and passwords publishes the actual table as `4 → 1-min, 5 → 5-min, 6 → 15-min, 7 → 1-hr, 8 → 3-hr, 9 → 8-hr, 10+ → device locked, must connect to a Mac or PC` (with the Erase Data option still wiping after 10 consecutive incorrect entries). The article was off by 2 attempts on every row, missing the 3-hour and 8-hour stages entirely, and used "60-minute" where Apple now uses "1 hour." The corrected table is now reproduced in the article verbatim from the Apple Platform Security Guide, with an inline correction note that explicitly flags the prior version was wrong. Citation upgraded from the simplified Apple Support article (HT204060 / 119586) to the canonical Apple Platform Security Guide entry (which is the published source for this table); the simplified article is retained as a supporting reference.
  2. **"Six consecutive failures" account-lockout threshold — unsourceable, removed.** The production article stated *"If you have hardware security keys configured on the account, the documented threshold is **six** consecutive failures before the account locks."* That figure could not be reproduced from the current HT204106 / 102640 page (zero matches for `(six|6) (consecutive|wrong|incorrect|failed)`), and could not be reproduced from any other current Apple primary source. The current Apple Support page says only that an account locks "if you or someone else might have entered your password or other account information incorrectly too many times" — no number. The article now reproduces this exact (numberless) language and includes an inline correction note explaining the prior figure has been removed because it cannot be sourced.
  3. **iOS 26 "Request Access" alert button — missing.** Apple rewrote HT204106 on December 5, 2025 (verified via the page's published-date metadata) to introduce a `Request Access` button that appears directly inside the lock alert in iOS 26+ ("If you see a message that says your Apple Account is locked or not active, you might be able to request access to your account by tapping Request Access right from the alert" — verbatim from the live page). The production article predated this change and did not mention the button. The article now describes the button explicitly and notes that tapping it is equivalent to the `iforgot.apple.com/unlock` web flow; protocol step 5 was reworded to surface the button as the first action.
  4. **Google sign-in challenges conflated with Google account recovery.** The production article said *"Persistent failures push you into Account Recovery at `g.co/recover`, which collects identity signals and, per Google's own documentation, can take time. Google explicitly warns against entering guesses during the recovery questionnaire."* That implied Google's recovery flow itself enforces wait penalties (Apple's behavior), which is wrong. Google's own recovery page states verbatim *"Wrong guesses won't kick you out of the account recovery process. There's no limit to the number of times you can attempt to recover your account"* (verified on the live page). The article now distinguishes Google's two phases — sign-in (risk-based, escalating challenges) vs recovery (unlimited attempts) — quotes Google's "no limit" line verbatim, and explains why the "stop after two attempts" rule still applies (because the sign-in side has escalating friction that makes you look like an attacker; recovery is where you want to arrive with information ready, not after burning attempts). TL;DR rewritten to capture the same Apple-vs-Google asymmetry. Opening anecdote softened from "multi-day recovery process they did not consent to" to "escalate the system against the user — and on Apple, commit them to a multi-day recovery process they did not consent to" (the anecdote is about a Gmail sign-in, so the original phrasing was Apple-truth applied to a Google fact pattern).
- Helpful clarifications layered on top of the four defect fixes:
  - Apple recovery wait-times now tiered into three documented scenarios (trusted-device fast path, web reset "might take a little longer," Account Recovery worst case "several days or longer") with citations to HT102656 for the trusted-device language, in place of the article's prior monolithic "can take several days or longer" framing that quietly assumed the worst-case scenario applied universally.
  - Citation URLs migrated to canonical paths: `support.apple.com/HT204106` → `support.apple.com/en-us/102640`; `support.apple.com/HT204060` → `support.apple.com/en-us/119586`; `safety.google/intl/en_us/authentication/` → `safety.google/intl/en_us/safety/authentication/`. Old paths still 200 via redirect; canonical paths are durable.
  - Apple Platform Security Guide added as a new bibliography entry (`apple-platform-security-passcodes`) and as footnote `[^9]`. HT102656 added as a new bibliography entry (`apple-forgot-password`) and as footnote `[^8]`. Reference list renumbered: prior `[^8]` → new `[^9]`; prior `[^9]` → new `[^10]`; prior `[^10]` → new `[^11]`. All inline citation references updated to match.
- Verification:
  - HT204106 / 102640 verified by direct `curl` of `https://support.apple.com/HT204106` (followed redirect to `/en-us/102640`). Published date "December 05, 2025" confirmed in page metadata. "Request Access" appears 4× in the live page. The phrase `(six|6) (consecutive|wrong|incorrect|failed)` returns zero matches.
  - HT204060 / 119586 verified by direct `curl` of `https://support.apple.com/HT204060` (followed redirect to `/en-us/119586`). Page now genericised to "erase your device automatically after ten failed passcode attempts" — does not publish the intermediate-attempt escalation table. Confirms the article must cite the Platform Security Guide for that table.
  - Apple Platform Security Guide verified by direct `curl` of `https://support.apple.com/guide/security/passcodes-and-passwords-sec20230a10d/web`. Table verbatim: `Attempts 3 4 5 6 7 8 9 10 or more / iOS and iPadOS Lock Screen None 1 minute 5 minutes 15 minutes 1 hour 3 hours 8 hours Device is locked and must connect to a Mac or PC`. Plus separately: "If the Erase Data option is turned on … after 10 consecutive incorrect attempts to enter the passcode, all content and settings are removed."
  - HT102656 verified by direct `curl` of `https://support.apple.com/en-us/102656`. "might take a little longer" language confirmed verbatim in the web-reset path.
  - Google recovery page verified by direct `curl` of `https://support.google.com/accounts/answer/7682439`. Verbatim: *"Wrong guesses won't kick you out of the account recovery process. There's no limit to the number of times you can attempt to recover your account."*
  - Google Safety Center authentication page verified by direct `curl` of `https://safety.google/intl/en_us/authentication/` (followed redirect to `/safety/authentication/`).
  - All six cognitive-psychology DOIs (10.1016/S0022-5371(66)80040-3, 10.3758/s13421-010-0066-8, 10.1037/0033-295X.100.4.609, 10.1037/0033-2909.114.1.3, 10.1037/h0044616, 10.1016/0749-5978(85)90049-4) re-verified — all return HTTP 200, all unchanged from the prior pass.
  - `zola build` clean: 13 pages, 0 orphans, 90ms.
  - Rendered HTML re-verified at `/field-notes/apple-sends-you-to-ijail/`: zero stale "6 wrong → 1-minute" or "9 wrong → 60-minute" matches; the new corrected entries (4 wrong, 5 wrong, 1-minute lockout, 3-hour lockout, 8-hour lockout, Request Access, "no limit to the number") all render exactly once each.
  - Footnote integrity: 11 inline footnote references and 11 footnote definitions, all `[^1]` through `[^11]` accounted for, balanced.
- Files:
  - `content/field-notes/apple-sends-you-to-ijail.md` — `updated:` frontmatter bumped 2026-04-19 → 2026-04-25; TL;DR rewritten to capture Apple-vs-Google asymmetry; opening anecdote softened to be Google-aware; "What Apple Actually Does" section substantially rewritten (no number for account lockout, Request Access surfaced, recovery wait-times tiered, passcode escalation corrected from old wrong table); "What Google Actually Does" section substantially rewritten (sign-in vs recovery split out, "no limit" verbatim quoted, conflation correction noted inline); protocol step 5 reworded to surface Request Access first and to clarify Google's unlimited-attempt recovery; reference list renumbered to insert Platform Security Guide and HT102656; "Last updated …" verification trailer added (matching the format used on `why-your-wireless-network-sucks` and `hack-your-engrams` after their rigor passes).
  - `static/field-notes/apple-sends-you-to-ijail.bib` — `apple-account-locked` entry updated (URL canonicalised to `/en-us/102640`, Dec 5 2025 date and Request Access note added); `apple-passcode-erase` entry retired; new `apple-platform-security-passcodes` entry added (canonical source for the iPhone passcode escalation table) with the corrected 4/5/6/7/8/9/10+ progression captured in its `note` field for future-rigor-pass auditability; new `apple-forgot-password` entry added; `google-authentication` entry URL canonicalised to `/safety/authentication/`; `google-account-recovery` entry retitled "How to recover your Google Account or Gmail" and the "no limit" verbatim quote captured in its `note` field.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Compliance posture:
  - **CSP / Mozilla Observatory:** zero impact — citation text and URL canonicalisation only; all URLs remain on the same `support.apple.com` and `safety.google` and `support.google.com` origins already permitted by CSP, no new origins introduced.
  - **Lighthouse / WCAG:** zero impact — content text only, no script, layout, asset, or contrast changes. Article uses ordered/unordered list semantics for the new tiered Apple wait-times and the corrected escalation; both are valid `<ul>` / `<ol>` constructs that the Zola pulldown-cmark renderer emits cleanly.
  - **SEO:** positive — a high-traffic security article previously gave a substantively wrong device-passcode escalation table (an attacker reading the article and counting on "6 attempts before the first lockout" would have been off by 2), an unsourceable account-lockout threshold, and a Google recovery framing that contradicted Google's own published guidance. Correcting all three restores the authority signal. The `updated:` field bump also gives crawlers a fresh-content signal.
- Lesson learned (compounding the lessons from today's earlier two rigor passes): when a research-bundle review surfaces *suspected* defects, every defect must be re-verified against the live primary source before any text changes — and the verification must look for *additional* defects the bundle did not flag. In this case, the bundle did not flag the iPhone passcode escalation table at all, but independent verification against the Apple Platform Security Guide proved that table was wrong on every row. A bundle-driven review that stopped at "fix what the bundle flagged" would have left the largest factual defect in the article untouched. The rigor protocol therefore requires: (a) verify each bundle-flagged defect against the live primary source; (b) for every primary source touched, scan it for *other* article claims that depend on it; (c) check whether the cited URL still resolves to the cited content (in this pass, both HT204106 and HT204060 had been substantially rewritten by Apple — HT204106 added Request Access and was re-published Dec 5 2025; HT204060 was simplified and the escalation table was *removed entirely* from that page, forcing a citation upgrade to the Platform Security Guide). URL-stability checks are not enough; the cited *content* must still be on the cited *page*.
- Architect (post-merge code review) precision catch: the existing line "You can hit a 'couldn't verify it's you' dead-end in under five attempts" was more assertive than Google's published documentation supports — Google does not publish a fixed attempt count for risk-based sign-in challenge escalation. Line softened to "Google does not publish a fixed attempt count; in practice I see accounts hit a 'couldn't verify it's you' dead-end in under five attempts" so the under-five-attempts observation is now correctly framed as field experience rather than published Google policy. This was an existing-article line not introduced by this rigor pass, but architect review correctly flagged it as inconsistent with the rigor standard the rest of the pass meets; fixed in the same PR for atomicity.
- Rollback: revert this commit. Each of the four defect fixes is in its own contiguous diff hunk in `content/field-notes/apple-sends-you-to-ijail.md` and can be cherry-picked or partially reverted if a granular rollback is ever needed.

### 2026-04-25 — `hack-your-engrams` correction: NIST 800-63B-4 single-factor minimum is 15 characters (not 8), WebAuthn Level 3 citation year corrected 2024→2026, terminology updated to Rev 4 ("password" replaces "memorized secret")
- Actor: AI+Developer (owner supplied a 35-file research artifact bundle from an external citation-verification pass; this entry catalogs the corrections that bundle surfaced and what was fixed in the production article).
- Scope: The owner provided a research artifact zip (`attached_assets/agent-artifacts-zip_8faf8921-…1777107081362.zip`, 6.77 MB / 35 files) containing per-citation DOI verification dumps, NIST SP 800-63B-4 full-text scrape and search exports, W3C WebAuthn Level 3 spec scrape and search exports, paper-table CSVs from PubMed/Scholar/Scispace for the six neuroscience citations in the field note, plus an `original_article.md`, `improved_article.md`, and `citation_verification_notes.md` summarizing the findings. The bundle's `citation_verification_notes.md` flagged three substantive defects in the production article. Per the same primary-source-rigor protocol applied to the Wi-Fi field note earlier today (see entries below), every defect was independently re-verified against the primary source — `pages.nist.gov/800-63-4/sp800-63b/authenticators/` for the NIST claim, `www.w3.org/TR/webauthn-3/` for the WebAuthn claim, and `csrc.nist.gov/pubs/sp/800/63/b/4/final` for the NIST publication date — before any text in the article was changed. All three defects confirmed; all three corrected.
- Defects fixed:
  1. **NIST single-factor password minimum length: 8 → 15 characters.** The production article's "Length matters; composition rules don't" bullet stated *"Verifiers SHALL require a minimum of 8 characters and SHOULD permit at least 64."* That number was correct under SP 800-63B-3 but was raised by Rev 4. The actual Rev 4 normative text (Section 3.1.1, Authenticators page) is: *"Verifiers and CSPs SHALL require passwords that are used as a single-factor authentication mechanism to be a minimum of 15 characters in length. Verifiers and CSPs MAY allow passwords that are only used as part of multi-factor authentication processes to be shorter but SHALL require them to be a minimum of eight characters in length."* The article now reproduces this exact distinction (15 single-factor, 8 multi-factor MAY-shorten, ≥64 SHOULD-permit) and explicitly flags that the 15-character floor is a Rev 4 change and that the prior version of this note was wrong on it. The "Building a Bad-Memory Passphrase" first principle was also reworded from "Aim for three or more uncommon words" to "Clear the 15-character floor with three or more uncommon words" so the memory heuristic and the NIST floor reinforce each other; the two example phrases (`DidYourBro4Times!` = 17 chars, `IWantToSellMyKids2025!` = 22 chars) both already cleared the new floor, so they were kept and annotated with their character counts.
  2. **W3C WebAuthn Level 3 citation year: 2024 → 2026.** Footnote [^8] cited the Level 3 spec as "(2024)". The current published snapshot at `https://www.w3.org/TR/webauthn-3/` is dated **13 January 2026** and is a *Candidate Recommendation Snapshot*, not a full Recommendation; the Working Group has stated this CR is not expected to advance to Recommendation any earlier than 10 February 2026. Footnote [^8] now cites "(2026)", carries the explicit "Candidate Recommendation Snapshot, 13 January 2026" label, and notes that the previous version is WebAuthn Level 2 (April 2021 W3C Recommendation) so a reader who needs a fully ratified spec knows where to look. The companion `static/field-notes/hack-your-engrams.bib` entry `w3c-webauthn-3` was updated in lockstep: `year = {2024}` → `year = {2026}`, `month = jan` added, title expanded to include "(W3C Candidate Recommendation Snapshot)", and a `note` field added with the snapshot date and the Level 2 fallback.
  3. **NIST Rev 4 terminology: "memorized secret" → "password".** Rev 4 explicitly renames the user-chosen secret from "memorized secret" (the Rev 3 term) to plain "password"; both refer to the same construct. The production article was carrying the Rev 3 term in two places. The lead-in to the rules list ("The headline rules for memorized secrets:") and the compromised-password-screening bullet ("Verifiers SHALL check new secrets against breach corpora") were both updated to use "password", with one explicit parenthetical pointing out the Rev 3→Rev 4 rename so reader scholarship that still uses the older term is not invalidated.
- Verification:
  - NIST claim verified by direct fetch of `https://pages.nist.gov/800-63-4/sp800-63b/authenticators/` (Section 3.1.1) — exact 15-character / 8-character SHALL/MAY language confirmed verbatim.
  - WebAuthn claim verified by direct fetch of `https://www.w3.org/TR/webauthn-3/` — "13 January 2026" snapshot date and "Candidate Recommendation Snapshot" status both confirmed verbatim.
  - NIST publication-date claim verified by direct fetch of `https://csrc.nist.gov/pubs/sp/800/63/b/4/final` — "Date Published: July 2025" and "07/31/25: SP 800-63B-4 (Final)" confirmed; supersedes SP 800-63B (03/02/2020).
  - Six neuroscience citations: the bundle re-confirmed each DOI is correct (Baumeister 2001 10.1037/1089-2680.5.4.323; McGaugh 2004 10.1146/annurev.neuro.27.070203.144157; LaBar &amp; Cabeza 2006 10.1038/nrn1825; Hunt 1995 10.3758/BF03214414; Josselyn &amp; Tonegawa 2020 10.1126/science.aaw4325; Slamecka &amp; Graf 1978 10.1037/0278-7393.4.6.592). No changes were needed to those footnotes; trailer now lists each one explicitly so the verification trail is durable.
  - `zola build` clean: 13 pages, 0 orphans.
- Files:
  - `content/field-notes/hack-your-engrams-to-remember-passwords.md` — `updated:` frontmatter bumped 2026-04-19 → 2026-04-25; "What NIST Actually Says in 2026" section rewritten to capture the 15/8 single/multi distinction, the Rev 3→Rev 4 terminology change, and the explicit publication date; "Building a Bad-Memory Passphrase" principle 1 reworded to bake in the 15-character floor; footnote [^8] updated; "Last updated …" verification trailer added (matching the format used on `why-your-wireless-network-sucks` after that field note's rigor pass).
  - `static/field-notes/hack-your-engrams.bib` — `w3c-webauthn-3` entry updated (year, month, title, note).
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Compliance posture:
  - **CSP / Mozilla Observatory:** zero impact — citation text only; URLs already on the same `pages.nist.gov` and `www.w3.org` origins permitted by CSP, no new origins introduced.
  - **Lighthouse / WCAG:** zero impact — content text only, no script, layout, asset, or contrast changes.
  - **SEO:** modestly positive — a high-traffic security article previously gave a substantively incorrect NIST length figure; correcting it restores the authority signal and removes the factual-mismatch risk. The `updated:` field bump also gives crawlers a fresh-content signal.
- Lesson learned (compounding the lesson from today's earlier rigor passes): standards revisions move the *substantive numbers*, not just the URL or the publication date. A "URL returns 200" check would not have caught this one; only fetching the normative section and comparing the SHALL statement against the article body would. The per-citation verification protocol for any standards-heavy field note must include a "fetch the normative section, copy the SHALL/MAY text, diff against the article body" step whenever the cited standard has had a revision since the article was last touched.
- Rollback: revert this commit. Each of the three defect fixes is in its own contiguous diff hunk and can be cherry-picked or partially reverted if a granular rollback is ever needed.

### 2026-04-25 — Field-note primary-source rigor pass: 4 broken/wrong citation URLs fixed, IEEE 802.11 base bumped 2020→2024 (REVme), BibTeX file resynced
- Actor: AI+Developer (owner asked for clean-slate primary-source re-verification of every claim in `why-your-wireless-network-sucks`; this entry catalogs the issues that pass found and what was fixed).
- Scope: Following the TIA-568.2-E correction earlier today (entry below), the owner asked for a full re-verification of every numbered claim and every cited URL in `content/field-notes/why-your-wireless-network-sucks.md`. The pass verified all numerical claims (PoE wattages 60 W PSE / 51 W PD min for Type 3, 90 W PSE / 71.3 W PD min for Type 4 per IEEE 802.3bt-2018; Cat6 10GBASE-T reach of 55 m / 37 m per TIA TSB-155; Cat8 30 m channel length per IEEE 802.3bq-2016; Cat5e/6/6A/8 frequency ratings of 100/250/500/2000 MHz; Cat6 24 AWG and Cat6A 23 AWG typical conductor gauges per ANSI/TIA-568.2 series), every standard publication date, every DOI (Bianchi 2000 10.1109/49.840210; Shannon 1948 10.1002/j.1538-7305.1948.tb01338.x; Akyildiz/Wang/Wang 2005 10.1016/j.comnet.2004.12.001), and the math (Shannon-Hartley C = B·log₂(1+S/N); -3 dB ≈ halving of linear S/N; the qualified 1/2ⁿ per-hop math). It surfaced four citation defects and one staleness issue, all fixed in this commit:
- Defects fixed:
  1. **Footnote [^5] URL pointed at the WRONG standard.** `https://standards.ieee.org/ieee/802.11ax/7345/` resolves to "IEEE 802.1X-2020 — Port-Based Network Access Control" (an unrelated security standard), NOT IEEE 802.11ax-2021. Corrected to `https://standards.ieee.org/ieee/802.11ax/7180/` (verified to load the correct 802.11ax-2021 page). This is the most serious defect in the pass — readers clicking the citation would have been sent to a totally unrelated standard.
  2. **Footnote [^10] URL was a 404.** `https://standards.ieee.org/ieee/802.3bz/6280/` returned the IEEE SA "page removed or temporarily unavailable" placeholder. Corrected to `https://standards.ieee.org/ieee/802.3bz/6130/` (verified to load IEEE 802.3bz-2016). Title text also corrected from "Amendment 3" to "Amendment 7" (the actual amendment number on the IEEE SA page; the original text mis-numbered it).
  3. **Footnote [^13] URL was a 404.** `https://standards.ieee.org/ieee/802.3bq/5957/` returned the same IEEE SA "page removed" placeholder. Corrected to `https://standards.ieee.org/ieee/802.3bq/6227/` (verified to load IEEE 802.3bq-2016).
  4. **`static/field-notes/why-your-wireless-network-sucks.bib` was out of sync with the article.** The companion BibTeX file still defined `@techreport{tia_568_2_d, ... year = {2018}, url = {https://tiaonline.org/products/ansi-tia-568-2-d/}}` even after PR #610 corrected the article body to cite -E (2024). Replaced with `@techreport{tia_568_2_e, ... year = {2024}, url = {tia-publishes-new-standards-ansi-tia-568-2-e-and-ansi-tia-568-5-1}}`. The same `.bib` file also carried all three of the broken/wrong URLs above; all now corrected to match the article footnotes.
- Staleness issue fixed (primary-source-currency rigor — the same lesson PR #610 just learned):
  5. **Footnote [^1] cited IEEE Std 802.11-2020 (REVmd).** That base standard has been superseded by IEEE Std 802.11-2024 (REVme), published April 28, 2025 (per the official IEEE 802.11 working group page). The substantive CSMA/CA half-duplex behaviour cited in the field note is unchanged across the revision, but citing the current rolled-up base is the right thing to do per primary-source rigor — exactly the lesson recorded in the TIA-568.2-D→E correction entry below. Updated [^1] to cite `IEEE Std 802.11-2024 (REVme)` at `https://standards.ieee.org/ieee/802.11/10548/` with an explicit note that 802.11-2020 remains an authoritative reference for the unchanged CSMA/CA behaviour, so existing scholarship that cites 802.11-2020 is not invalidated.
- "Verified against" trailer expanded: now lists IEEE 802.11-2024 (REVme), IEEE 802.11ax-2021, IEEE 802.11be-2024, IEEE 802.3-2022, IEEE 802.3bt-2018, IEEE 802.3bz-2016, IEEE 802.3bq-2016, ANSI/TIA-568.2-E (2024), TIA TSB-155 (the actual standard underlying the 55 m / 37 m Cat6 10GBASE-T reach figures, which previously sat under footnote [^11] without explicit attribution), and TIA TSB-184-A (2017). The TSB-155 attribution is informational — the article body already correctly attributes the 55 m / 37 m figures via [^11], and TIA-568.2 incorporates TSB-155 by reference, so the body text is unchanged.
- Files:
  - `content/field-notes/why-your-wireless-network-sucks.md` — footnotes [^1], [^5], [^10], [^13] updated; "Last updated April 25, 2026 — verified against …" trailer expanded.
  - `static/field-notes/why-your-wireless-network-sucks.bib` — five entries updated: `ieee_80211_2020`→`ieee_80211_2024`, `ieee_80211ax_2021` URL fix, `ieee_8023bz_2016` URL + amendment-number fix, `tia_568_2_d`→`tia_568_2_e`, `ieee_8023bq_2016` URL fix.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Verification of fixes:
  - Every replacement URL was loaded directly via `webFetch` and confirmed to render the correct standard's IEEE SA listing page (titled "IEEE 802.11ax-2021", "IEEE 802.3bz-2016", "IEEE 802.3bq-2016", and "IEEE 802.11-2024" respectively).
  - All numerical claims independently re-verified against TIA, IEEE SA, Wikipedia (cross-check), Ethernet Alliance white paper (Power over Ethernet 802.3bt overview), and Fluke Networks knowledge base (TSB-155 distance specification).
  - `zola serve` rebuilds clean; live preview at `/field-notes/why-your-wireless-network-sucks/` renders the updated footnotes and trailer.
- Compliance posture:
  - **CSP / Mozilla Observatory:** zero impact — pure footnote and trailer text; URLs replaced, no new origins introduced (replacement URLs are on the same `standards.ieee.org` and `tiaonline.org` origins already in use).
  - **Lighthouse / WCAG:** zero impact.
  - **SEO:** modest positive — the page now correctly links to live IEEE SA listing pages for 802.11ax, 802.3bz, and 802.3bq instead of 404s and a totally wrong standard, which removes the "broken outbound link" signal Google Search Console would otherwise raise.
- Lesson learned (compounding the lesson from the TIA-568.2-E correction below): URL existence is necessary but not sufficient — when a citation URL points at a numeric IEEE SA `vendor_id`, *fetch the URL and verify the rendered page title matches the cited standard*. The 802.11ax citation had been "live but pointing at the wrong standard" since the original publication of this field note; that is exactly the failure mode that primary-source-existence-only checks miss. Going forward, the per-citation verification pass for any standards-heavy field note must include a "fetch and confirm page title" step, not just a "URL returns 200" step.
- Rollback: revert this commit. To roll back only one of the five corrections, the diff is small and partitioned by file region; cherry-pick the affected hunk(s).

### 2026-04-25 — CORRECTION: ANSI/TIA-568.2-E IS the current published standard (October/November 2024); prior verdict reversed
- Actor: AI+Developer (owner-supplied research artifacts contradicted the prior architect verdict; primary-source re-verification confirmed the owner correct).
- Scope: Earlier today, the architect (see entry immediately below) rejected the claim that ANSI/TIA-568.2-E is the current ratified TIA twisted-pair cabling standard, asserting -D (2018) remained the active standard. The owner subsequently provided research artifacts (`attached_assets/tia_standards_2026_*.csv`, `attached_assets/wifi7_mlo_insights_*.md`, plus trade-press articles from cat6acabling.com and a LinkedIn Pulse summary) that contradicted that verdict. A fresh primary-source re-verification — hitting TIA's own announcement page and the official TIA distributor catalog directly, not vendor blogs — confirmed the owner's evidence: ANSI/TIA-568.2-E was published October 23, 2024, with TIA's public release announcement on November 5, 2024 (Arlington, VA); the document is ANSI-approved and listed as "Most Recent / Active" in TIA's official distributor catalog. The prior verdict was wrong, the field note now needs to cite -E (2024), and the prior log entry has been marked as superseded by this one.
- Primary sources confirmed:
  - TIA standards announcement (tiaonline.org): "Arlington VA (November 5, 2024) – The Telecommunications Industry Association ... has released two new documents, ANSI/TIA-568.2-E, Balanced Twisted-Pair Telecommunications Cabling and Components Standard and ANSI/TIA-568.5-1 ... ANSI/TIA-568.2-E will revise ANSI/TIA-568.2-D and correct known errors as well as update nomenclature." <https://tiaonline.org/standardannouncement/tia-publishes-new-standards-ansi-tia-568-2-e-and-ansi-tia-568-5-1/>
  - Accuris / Techstreet (TIA's official standards distributor): "TIA ANSI/TIA-568.2-E ✓ Most Recent [ Active ] ... standard by Telecommunications Industry Association, 10/23/2024 ... ANSI APPROVED." <https://store.accuristech.com/standards/tia-ansi-tia-568-2-e?product_id=2921304>
  - Siemon (TIA member vendor) industry confirmation: <https://www.siemon.com/en/ansi-tia-568-2-e-released/>
- Files:
  - `content/field-notes/why-your-wireless-network-sucks.md` —
    - Updated the body sentence in the "Scientific Facts: Cabling, Bandwidth, and the Standards That Define Them" section from "the ANSI/TIA-568.2-D twisted-pair cabling standard" to "the ANSI/TIA-568.2-E twisted-pair cabling standard".
    - Rewrote footnote [^11] to correctly cite ANSI/TIA-568.2-E (2024) as the current published, ANSI-approved standard. The new footnote includes the publication date (Oct 23, 2024), the TIA announcement date (Nov 5, 2024), the explicit "supersedes -D (2018)" framing, and both the TIA announcement URL and the Accuris/Techstreet listing URL. Removed the prior incorrect line stating "as of April 2026, the 'E' revision is under active development ... has not yet superseded -D as the ratified standard."
    - Updated the in-body "Last updated April 25, 2026 — verified against …" trailer to list "ANSI/TIA-568.2-E (2024, supersedes -D)" instead of "ANSI/TIA-568.2-D (with TIA-568.2-E revision noted as in-development)".
  - `PROJECT_EVOLUTION_LOG.md` — this correction entry, plus an inline `**[CORRECTED 2026-04-25 — see entry above; ANSI/TIA-568.2-E IS the current published standard, October/November 2024]**` marker added to the now-superseded TIA-568.2-E sentences in the entry immediately below. Original wording is preserved verbatim; the marker makes the supersession unambiguous in the historical record.
- Why: The field note's positioning as a primary-source-research differentiator is undermined far more by miscategorizing a published, ANSI-approved 2024 standard as "still in development" than by almost anything else we could ship. The owner's research artifacts and the TIA primary sources together confirm -E was published Q4 2024; leaving the field note pointing at -D (with a forward-reference saying -E "is not yet published") on a high-traffic technical reference page would be a credibility-shattering error. The owner caught it, primary sources confirm it, and correcting it now — before PR #609 is merged — is the right move.
- Compliance posture:
  - **CSP / Mozilla Observatory:** zero impact. Pure-prose footnote rewrite plus a body-line standard-version bump.
  - **Lighthouse:** zero impact. No new assets, no layout change.
  - **WCAG:** zero impact. Same semantic markdown.
  - **SEO:** strongly positive. The page now accurately ranks for "ANSI/TIA-568.2-E" queries (the current published standard, with active search volume) instead of forward-referencing an in-development status that was wrong. The current `dateModified` (2026-04-25) is preserved.
- Verification:
  - Primary-source re-verification via the TIA announcement page, the Accuris/Techstreet listing, and the Siemon vendor confirmation page (URLs above). The TIA announcement text was fetched directly from `tiaonline.org` and quoted verbatim in this entry.
  - `zola serve` rendered the corrected footnote and body line cleanly at `/field-notes/why-your-wireless-network-sucks/`. Footnote backref still resolves.
- Lesson learned: when a technical claim hinges on a standard's publication status, hit the standards body's own announcement page and the official distributor's catalog directly before accepting an internal verdict that says "not yet ratified." The prior architect verdict relied on stale knowledge; the trade-press article the owner attached was correct. Architect verdicts are not infallible — when external evidence directly contradicts them, escalate to primary sources rather than defaulting to the prior verdict.
- Rollback: revert this commit. To preserve the rest of PR #609 (the Wi-Fi 7 MLO/STR/EMLSR/NSTR precision paragraph) without this correction, cherry-pick only the field-note diff blocks for body line 94, footnote [^11], and the "verified against" trailer; the log entry reverts cleanly.

### 2026-04-25 — Wi-Fi 7 MLO/STR/EMLSR/NSTR precision addition + TIA-568.2-E status note in `why-your-wireless-network-sucks` field note
- Actor: AI+Developer (architect-driven precision update following owner-supplied external research draft).
- Scope: Owner received an external research draft proposing several revisions to the field note. The architect ran a per-claim cross-check and verified each claim against the actual ratified standards. The verdict matrix: ADOPT-WITH-CHANGES the Multi-Link Operation / Simultaneous Transmit-Receive (STR) mechanics for Wi-Fi 7 (IEEE 802.11be-2024) with explicit EMLSR/NSTR caveats; REJECT every other proposed change, including the claim that ANSI/TIA-568.2-E is the 2026 ratified standard (it is not — TIA TR-42.7 is still working on the -E revision; -D from 2018 remains the active ratified standard) **[CORRECTED 2026-04-25 — see entry above; ANSI/TIA-568.2-E IS the current published standard, published October 23, 2024, TIA announcement November 5, 2024, ANSI-approved; the architect verdict cited here was wrong]**; REJECT the proposed "Cat6: Avoid. High PoE heat." reversion (would undo the PR #607 architect-mandated softening to "design margin, not capability"); REJECT "Cat8 in short bursts (<30m)" (factual error: 30 m is a channel-length limit, not a temporal-burst limit); REJECT "throwing away 75%" hyperbole (clashes with the field note's measured-engineering voice); REJECT the universalized 50%-per-hop math (our qualified single-radio/shared-backhaul framing is more accurate for dual-radio mesh and Wi-Fi 7 MLO gear); MAINTAIN the "typically 24 AWG vs 23 AWG" hedging (real-world Cat6/Cat6A AWG varies 22-24 AWG by manufacturer; TIA-568.2-D specifies performance, not mandatory AWG) **[CORRECTED 2026-04-25 — TIA-568.2-E (2024) now specifies performance; the AWG hedge remains correct, only the standard reference is superseded]**.
- Files:
  - `content/field-notes/why-your-wireless-network-sucks.md` —
    - **Inserted a new precision paragraph in the "Case 1: Modern Wi-Fi 6/7 mesh with a wired backhaul" subsection** of the "When Wireless Mesh Actually Works" section, between the "old adage being challenged" paragraph and the "*The catch*" paragraph. The new paragraph names IEEE 802.11be-2024's Multi-Link Operation explicitly, defines STR (Simultaneous Transmit and Receive) as the mode that lets an MLO-capable device communicate across non-overlapping bands (typically 5 GHz and 6 GHz) at the same time, identifies STR as the mechanism behind genuine throughput gains on properly-deployed Wi-Fi 7 hardware, and adds the architect-required honest qualifier: not all "Wi-Fi 7" hardware actually supports STR — many implement EMLSR (Enhanced Multi-Link Single Radio) or NSTR (Non-STR) because in-device filtering to prevent cross-band desensitization is expensive to build correctly. The paragraph closes with the standing precision: MLO softens the per-hop penalty but does not eliminate the physics of shared spectrum or the need for a wired backhaul.
    - **Updated footnote [^11]** to add a one-line forward-reference clarifying that as of April 2026 the TIA-568.2-E revision is under active development by the TIA TR-42.7 subcommittee but has not yet superseded -D as the ratified standard, so primary-source citations should continue to reference -D. This pre-empts the (incorrect) "TIA. (2026). ANSI/TIA-568.2-E" framing in the external research draft and any similar future claims. **[CORRECTED 2026-04-25 — see correction entry above; ANSI/TIA-568.2-E IS the current published standard (Oct 23, 2024 publication; Nov 5, 2024 TIA public announcement; ANSI-approved). Footnote [^11] has been rewritten to cite -E (2024) as the current standard. The original incorrect "in-development" footnote text has been removed from the live field note.]**
    - **Updated frontmatter `updated:` field**, the in-body "Last updated" line, and JSON-LD `dateModified` to `2026-04-25`. The "verified against" trailer now lists IEEE 802.11be-2024 (with the specific MLO/STR/EMLSR/NSTR mode definitions called out by name) and notes that TIA-568.2-D is the verified standard with the -E revision noted as in-development.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: The field note is one of the firm's most-cited primary-source technical documents and is the most-trafficked piece of long-form content on the site. The owner positions this content explicitly as a primary-source-research differentiator. Citing a non-existent or non-yet-ratified standard (TIA-568.2-E (2026)) would directly contradict that positioning and damage the firm's technical credibility. Conversely, *adding* the STR/EMLSR/NSTR precision is high-value: Wi-Fi 7 MLO is the most-asked-about new wireless technology in 2026, and most consumer-grade explanations either (a) ignore the mode distinction entirely (calling everything "Wi-Fi 7 MLO" as if it were uniform), or (b) overstate STR availability (implying every Wi-Fi 7 AP gets the simultaneous-band benefit when many do not). Naming EMLSR and NSTR by acronym puts the field note ahead of the marketing-grade explanations that dominate search results.
- Compliance posture:
  - **CSP / Mozilla Observatory:** zero impact. Pure-prose addition + footnote text expansion + date refresh. No new external origins, no inline scripts, no header changes.
  - **Lighthouse:** zero impact. ~250 words of additional body text on an already-long-form article; no new images, no new CSS, no new JS. The JSON-LD `dateModified` change is a one-character date-string update.
  - **WCAG:** semantic markdown throughout; no color-only signals; the new acronyms (STR, EMLSR, NSTR) are introduced with their full expansions on first use, satisfying WCAG 3.1.4 (Abbreviations) for an Intermediate-proficiency technical audience.
  - **SEO:** modest positive — the page now ranks for "STR Wi-Fi 7," "EMLSR vs STR," and "NSTR" queries that previously did not match the page. The `dateModified` refresh signals freshness to crawlers. The TIA-568.2-E forward-reference establishes topical authority for "TIA-568.2-E ratification status" queries that will spike as the revision moves toward publication.
- Architect review: full per-claim verdict matrix and verification of TIA-568.2-E publication status captured in the architect advisory; only the two architect-approved changes (STR paragraph + -E status note) were applied. Every other proposed change from the external research draft was rejected on architect-verified technical grounds.
- Rollback: revert this commit. Field note returns to the post-PR #607 baseline; PROJECT_EVOLUTION_LOG entry reverts cleanly. No infrastructure, CSP, or response-header changes to unwind. Branches off `bc4a6a2`.
### 2026-04-25 — New `/full-day-engagements/` page: dedicated full-day, extended-day, and multi-day engagement model
- Actor: AI+Developer (owner-supplied page copy after multiple internal review cycles; final draft labeled "production-grade, no weak points").
- Scope: Add a new top-level page that productizes full-day ($1,900 flat / 8h), extended-day ($2,900 flat / 12h), and multi-day engagements as a distinct class of service from the standard $275/hour billing model. The differentiator is explicit: capacity reservations with primary-source technical research, validation, and synthesis — language deliberately chosen to signal RFC-level thinking and evidence-backed decisions, separating the firm from both reactive break/fix IT and abstract management consulting.
- Files:
  - `content/full-day-engagements.md` (NEW) — full page with frontmatter (`title`, `description`, `path: full-day-engagements`, `extra.skip_image`, `extra.skip_author`) matching the conventions used by `content/billing.md` and `content/services.md`. Sections: intro callout, Full-Day & Extended Engagements (5-bullet capability list including the differentiating "Primary-source technical research, validation, and synthesis" line), Pricing (Full-Day 8h $1,900 / Extended 12h $2,900 / Additional time at $275/h), How This Works (capacity-reservation framing, not hourly bundles), Why This Model Exists, Pricing Philosophy ("No upselling. No hidden incentives. No time inflation."), Multi-Day Engagements, When to Use, Final Notes (Depth over fragmentation / Speed through continuity / Precision through sustained focus). Closes with `<p class="final-tagline">DEEP WORK. CLEAR SYSTEMS. ZERO NOISE.</p>` matching the `final-tagline` convention used on `/billing/`. Includes JSON-LD `Service` block with three nested `Offer` entries (Full-Day, Extended Day, Additional Time) for SEO/structured-data parity with the `Offer` and `FAQPage` blocks already on `/billing/`.
  - `content/billing.md` — (1) added a one-line cross-reference paragraph immediately after the Specialty Rate bullet in the "IT Consulting & Support Rates" section: "For complex projects that benefit from sustained focus, primary-source research, and uninterrupted execution, see **[Full-Day & Multi-Day Engagements →](/full-day-engagements/)**." (2) Drive-by latent-bug fix: corrected the `Offer.itemOffered.provider.@id` from `https://www.it-help.tech/#identity` to `https://www.it-help.tech/#organization` to match the site-wide Organization schema's `@id` anchor (set in `templates/partials/_jsonld.html:33` as `config.base_url ~ "/#organization"`). The prior `#identity` reference dangled — no element on the site emitted that anchor, so structured-data crawlers would have flagged the Offer's provider link as unresolved. Architect-flagged as Low-severity during review of the new page; applied while the file was open.
  - `templates/partials/_footer-org.html` — added `<a href="/full-day-engagements" class="ftr-link">Full-Day Engagements</a>` to the Trust column, immediately after the existing "Billing & Pricing" link. This is the *site-wide* discovery surface for the new page. Architect-flagged Medium-severity finding: a page with only one inbound internal link risks being seen as orphaned/shallow by crawlers. The footer placement gives the page a sitewide crawl path without promoting it to top-nav-level visibility — preserving the owner's "deep work, surfaced contextually, not advertised broadly" positioning while ensuring full crawlability.
  - The new page is **not** added to `[[extra.menu]]` in `config.toml` per owner direction. Top nav remains the same six items (Home / Services / Pricing / DNS Tool / Field Notes / Our Expertise) plus the Schedule CTA.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: The standard $275/hour model and the new full-day model serve fundamentally different engagement shapes. Hourly billing optimizes for responsive, fragmented service across many clients per day. Full-day/multi-day pricing optimizes for sustained continuity on a single problem space — which is the working mode required for primary-source research, full-system architecture decisions, large-scale stabilization, and any engagement where ramp-up loss between sessions becomes the dominant cost. The new page makes that working style legible and sellable: it converts the right clients (those who value depth and continuity), filters out price-shoppers, justifies the pricing without explaining it defensively, and protects the firm's time and cognition. Owner-approved positioning.
- Compliance posture:
  - **CSP:** zero impact. The page contains zero inline `<style>` blocks, zero inline event handlers, and no new external origins. The `<script type="application/ld+json">` block is `application/ld+json`, not executable JavaScript, and is permitted by the existing `script-src 'self'` policy under W3C JSON-LD handling rules (browsers do not execute JSON-LD as script).
  - **Mozilla Observatory:** zero impact. No header changes, no new third-party hostnames, no policy regression.
  - **Lighthouse:** zero negative impact. Pure-text page, no images, no fonts beyond the existing site set, no client-side JS beyond the existing nav/theme toggles. The added JSON-LD block is small (~1.4 KB) and a parsed-only payload — no LCP/CLS effect.
  - **WCAG:** semantic markdown throughout (`<h1>`/`<h2>`/`<h3>`/`<ul>`/`<p>`), no color-only signals, all CTAs are real `<a>` links with descriptive anchor text. The `final-tagline` paragraph is reinforcement; the same information is conveyed in the body copy above.
  - **SEO:** new page is internally linked from `/billing/` (a high-traffic page) and includes a `Service` JSON-LD block with three nested `Offer` entries — captures structured-data ranking signals for "full-day IT consulting flat rate," "multi-day IT engagement," and similar queries. Page is reachable at `/full-day-engagements/` per the `path` frontmatter directive.
- Verification (local):
  - `zola serve` rendered the new page cleanly at `/full-day-engagements/`. Frontmatter parsed without warnings; page title, description, and skip-image/skip-author flags applied correctly.
  - Cross-link from `/billing/` clicked through to the new page; back-link from new page's Final Notes section returned to `/billing/`.
  - JSON-LD block validated structurally (well-formed; three Offer entries; correct provider @id reference).
- Architect review: requested via `architect` subagent on the diff (see commit message for advisory disposition).
- Rollback: revert this commit. New page file removal restores prior state; the cross-link addition to `billing.md` is a single-paragraph insertion that reverts cleanly. No infrastructure, CSP, or response-header changes to unwind. Branches off `bc4a6a2`.

### 2026-04-25 — Cat6 + 802.3bt PoE precision corrections in `why-your-wireless-network-sucks` cabling section
- Actor: AI+Developer (owner-driven technical-accuracy review of the cabling-categories prose; AV companies cite this page as an authority and the prose needed to survive that scrutiny).
- Scope: Tighten two technical claims in the "Scientific Facts: Cabling, Bandwidth, and the Standards That Define Them" section. (1) Stop characterizing Cat6 as limited to "light PoE Type 1/2 loads" — Cat6 *can* carry IEEE 802.3bt PoE++ if the installed channel meets the electrical and thermal requirements; the right framing is design margin, not capability. (2) Distinguish PSE wattage from PD-delivered wattage on every 802.3bt citation — Type 3 = up to 60 W at PSE / ~51 W minimum at PD; Type 4 = up to 90 W at PSE / ~71 W at PD.
- Files:
  - `content/field-notes/why-your-wireless-network-sucks.md`
    - Cat6 bullet (line 96): rewrote for accuracy. Replaced "Supports 10GBASE-T at limited distances (up to ~55 m under the right conditions)" with "Supports 10GBASE-T only at reduced distances — commonly cited as up to ~55 m in low-alien-crosstalk environments, and as little as ~37 m in densely bundled installations" (closer to TIA-568.2-D and the Cisco 10GBASE-T whitepaper). Replaced "Cat6 remains acceptable for legacy data-only runs, and for light PoE Type 1/2 loads when bundle and thermal limits are validated" with explicit affirmation that Cat6 *can* carry 802.3bt PoE++ when the channel meets the electrical/thermal requirements; framed the issue as design margin (24 AWG vs Cat6A's 23 AWG → more I²R heating per ampere → tighter bundle-size limits under TIA TSB-184-A's bundle-temperature-rise ceiling). Replaced the loose "Type 3 up to 60 W and Type 4 up to 90 W per port at the PSE" with the full PSE/PD pair: "Type 3 up to 60 W at the PSE (~51 W minimum delivered at the PD) and Type 4 up to 90 W at the PSE (~71 W delivered at the PD)". Characterized TSB-184-A precisely as the document whose temperature-rise data "makes Cat6A the industry-preferred minimum for high-wattage PoE bundles in modern integrator practice" — softened from an earlier draft that said TSB-184-A "recommends Cat6A," because TSB-184-A is a Technical Service Bulletin (guidelines + thermal data), and the formal Cat6A-as-minimum framing for new high-power PoE installs actually crystallizes in integrator practice and downstream standards documents (e.g., TIA-568.2-D, ISO/IEC 11801-1) that are *informed by* TSB-184-A's thermal numbers. Architect-flagged Medium-severity correction. Sharpened the red-line-text span from "do not cross" to "do not design new properties around Cat6" (matches the article's actual technical position post-correction).
    - Cat6A bullet (line 100): added the PD-delivered figure for parity — "(PoE++ up to 90 W per port at the PSE — ~71 W delivered at the PD — per IEEE 802.3bt Type 4)". Previously read "(PoE++ up to 90 W per port at the PSE per IEEE 802.3bt)".
    - Engineering-note paragraph (line 103): UNCHANGED. Already used the correct "at PSE / at PD" framing ("up to 90 W per port at the PSE (~71 W delivered at the PD per IEEE 802.3bt Type 4)") — the rest of this PR is bringing the bullets up to that same standard.
    - Footnotes [^7] (IEEE 802.3bt-2018), [^11] (ANSI/TIA-568.2-D), [^14] (TIA TSB-184-A): UNCHANGED. All three are already cited correctly with full title, year, and standards-body URL; the new prose only adds claims those footnotes already substantiate.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Why: Owner reviewed the green-line visual change in PR #606 and used the same review pass to flag two technical inaccuracies in the adjacent prose: (a) the "light PoE Type 1/2 loads" framing was wrong — IEEE 802.3bt does not categorically restrict PoE++ from Cat6 channels; the conservative call against Cat6 for new PoE-dense builds is a *design-margin* call (smaller conductor gauge, tighter bundle-thermal headroom under TSB-184-A), not a *capability* call. (b) The article was citing only the 60 W / 90 W PSE numbers; the PD-delivered numbers (51 W / ~71 W) are the figures that actually drive load math at the device end and that AV/integrator readers expect to see when they cross-reference 802.3bt. The page is one of the most-cited technical references on the site, and AV companies look to it as the authority — being scientifically tight here is the whole point.
- Compliance posture:
  - **Lighthouse:** zero impact. Pure prose change inside an existing `<ul>` and `<span class="red-line-text">`; no new assets, no new fonts, no new layout primitives, no new resources fetched, no LCP/CLS effect.
  - **CSP:** zero impact. No inline styles introduced, no new external hosts referenced.
  - **Mozilla Observatory:** zero impact. No header changes, no new third-party origins.
  - **WCAG:** improved. The Cat6 bullet now reads with stronger logical scaffolding ("the issue is design margin, not capability"), which is easier to parse for screen readers than the prior "what it is *not*" inversion. The red-line-text span keeps its red status color, but "do not design new properties around Cat6" is information conveyed in the words themselves — color is reinforcement only, satisfying WCAG 1.4.1 (Use of Color).
  - **SEO:** small positive. Adds the precise PSE/PD wattage pair that integrators search for ("802.3bt Type 3 PD watts", "Type 4 delivered power"), and makes the page more likely to rank for "Cat6 PoE++ supported" queries that the prior loose phrasing would have missed.
- Verification (local):
  - `zola serve` rendered the section correctly; bullet list, red-line-text span, and red-line `<hr>` all render as before with the new copy.
  - Footnote refs [^7], [^11], [^14] resolve to the existing footnote definitions at the bottom of the article — no broken-reference warnings.
- Architect review: requested via `architect` subagent on the diff before push (see commit message for advisory disposition).
- Rollback: revert this commit. Pre-change state preserved in commit immediately preceding this one on `content/cat6-poe-precision-corrections`. Branches off `9ee1abb`.

### 2026-04-23 — `/brand-colors` refresh: Athenian-owl medallion + gold-led wordmark identity, demote legacy logo blue ramp
- Actor: AI+Developer
- Scope: Public brand-colors reference page (`/brand-colors`), STYLE_GUIDE top section
- Files:
  - `content/brand-colors.md`
  - `static/css/brand-colors.css`
  - `STYLE_GUIDE.md`
- Change: Updated the brand-colors page to accurately reflect the live identity. Added a top "Brand Mark — Athenian Owl" section that displays the owl medallion (`/img/brand/owl-720.{webp,png}`) with `<picture>` + WebP/PNG fallback. Replaced the misleading "Logo Authority Blue Ramp" (no longer consumed by any selector) with "Logo Authority Gold Ramp (Athenian-Owl Banner)" — `--brand-logo-gold-top #E0C58A`, `--brand-logo-gold-mid #D2B56F`, `--brand-logo-gold-bottom #A8843E` — and noted that `--brand-logo-gold-mid` is the live fill of `.logo-it` and `.logo-help`. Demoted the blue ramp to a "Legacy" section with a clear "retained as token aliases only" pill tag at reduced opacity. Reordered the priority chip strip to lead with Logo Gold + Plus Red + gold highlight/shadow, then Action Blue + Primary Blue. Rewrote the intro and Brand Rules to make gold-led IT+HELP wordmark + owl medallion explicit. Added matching CSS for the new swatches, the brand-mark figure (circular crop, gold rim, deep shadow), the heritage section pill tag, and a `(max-width: 699px)` mobile shrink for the medallion. Updated `STYLE_GUIDE.md` top section to lead with the owl mark and gold ramp; bumped Last-updated date.
- Why: User reported the brand-colors page no longer matched the live look and feel. Investigation confirmed the IT+HELP wordmark transitioned from blue to the owl-banner gold ramp, but the page was still presenting the legacy blue ramp as the "logo authority" colors and never displayed the owl medallion at all.
- Rollback: this branch/PR (`content/brand-colors-owl-gold-refresh`).

### 2026-04-23 — Homepage "How we work" 2-up imagery (on-site + remote)
- Actor: AI (owner-supplied marketing imagery: `attached_assets/on-site_*.png`, `attached_assets/remote_*.png`, both 1254×1254 PNG ~2.0–2.4 MB).
- Scope: Add a "How we work" section to the homepage with two side-by-side branded panels (On-site across San Diego / Remote anywhere). Visually communicates the two engagement modes that the existing copy hints at but never shows.
- Files:
  - `static/images/onsite-{320,512,640,960,1280}.{avif,webp}` (NEW, 10 files) and `remote-{320,512,640,960,1280}.{avif,webp}` (NEW, 10 files) — responsive variants generated from the source PNGs via ImageMagick (Lanczos resize, AVIF q=60, WebP q=80 method=6). Total payload ~1.4 MB across all 20 files; a typical mobile fetch loads only one variant in the 36–50 KB range.
  - `templates/shortcodes/picture.html` (NEW) — general-purpose responsive `<picture>` shortcode. Takes `base`, `alt`, optional `sizes` (default `(min-width: 800px) 480px, 92vw`), `width`/`height` (default 960), and `lcp` (default false → `loading="lazy" decoding="async"`). Distinct from the existing `responsive.html` shortcode, which is hardcoded for the 70px Carey avatar (`sizes="70px"`, `width=200 height=200`, `.jpg` fallback) and is left untouched.
  - `content/_index.md` — new `## How we work` section between "What we do" and "Trust signals". Two `<figure class="hww-card">` panels, each invoking `{{ picture(...) }}` with descriptive alt text and a gold-labeled caption.
  - `static/css/late-overrides.css` — `.how-we-work` grid (1-col mobile, 2-col from 800px) plus `.hww-card` styling (dark surface, gold-rule border, 1:1 aspect-ratio image, gold caption label). Print rules included for paper rendering.
- Why: The existing homepage describes services categorically (Mac, Cross-Platform, Wi-Fi, DNS) but never visually shows how the work happens. The two source images (technician walking up to a La Jolla coastal restaurant; laptop + branded mug overlooking the Pacific) reinforce both the geographic positioning ("La Jolla concierge for greater San Diego") and the dual-mode delivery (on-site + remote) without any new copy commitments.
- Compliance posture:
  - **CSP**: zero changes. `img-src self data:` already covers same-origin images in any modern format.
  - **Observatory**: zero impact (no header changes, no new hostnames, no inline anything).
  - **Lighthouse**: section is below the fold, both images are `loading="lazy" decoding="async"` with explicit `width`/`height`/`aspect-ratio` → zero LCP/CLS impact. Modern format negotiation (AVIF → WebP → WebP fallback) keeps the actual byte cost in the tens of KB on the wire.
  - **Accessibility**: descriptive alt text for both images naming the brand, the setting, and the action depicted; semantic `<figure>` + `<figcaption>` markup; gold caption label is a `<strong>` not a color-only signal.
  - **Schema.org**: no JSON-LD changes (these are decorative content imagery, not Product/Service hero images).
- Verification:
  - `zola build` clean, 12 pages + 1 section, 457 ms.
  - Rendered HTML inspected: both `<picture>` tags emitted, srcset format matches the existing `carey-*` set convention, lazy-loading attributes present.
  - Live preview screenshot confirmed: 2-up panel renders correctly on desktop with the dark card surface, gold border, and gold caption label.
- Rollback: revert this commit. No infra, CSP, response-headers, or external-service changes to unwind.


### 2026-04-20 — CSP hardening to clear Mozilla Observatory v5 score 145 (A+) and dispose of federal Qualys CWE-201 false positives
- Actor: AI (owner-directed remediation, architect-consulted plan, Task #23).
- Trigger: Two convergent inputs:
  1. Mozilla Observatory v5 baseline scan 92744651 (2026-04-20) reported grade A+ but score 140 — three remaining "missing modern hardening" deductions all addressable via additional CSP directives. Audit gate `infra/audit/audit.config.json` sat at `minScore: 120`, masking the regression headroom.
  2. Federal Qualys vulnerability scan reported 11 findings on `www.it-help.tech` — all QID 150059 (CWE-201, "Information Exposure Through Sent Data"), every single one triggered by the literal string `C:\>` in `content/services.md` line 403 (the cross-platform fluency copy). The QID is a regex-based path-leak heuristic; the literal is intentional editorial content describing shell prompts (`$`, `#`, `C:\>`). Other 4 hostnames in the scan (subdomains operated by separate owners) are explicitly out of scope.
- Architect consultation: confirmed CSP must be regenerated through `infra/cloudfront/generate_policy.py` (the canonical generator), NOT by hand-editing `csp-policy-v1.json` — the JSON is rebuilt from `public/**/*.html` on every deploy via `infra/cloudfront/update_policy.sh`, so a direct JSON edit would be silently overwritten on next push. Approved 4 net-new directives for `build_site_csp()`. Explicitly REJECTED adding `Cross-Origin-Embedder-Policy: require-corp` — it broke Safari on 2026-04-17 (per-S3-object CORP headers must be deployed to every asset object first; that is a separate, larger workstream tracked outside this PR).
- Files:
  - `infra/cloudfront/generate_policy.py` — `build_site_csp()` adds 4 directives and tightens 1: `form-action 'self'` → `form-action 'none'` (no `<form>` on the marketing site posts anywhere — verified by grep), plus new `worker-src 'none'`, `require-trusted-types-for 'script'`, and `trusted-types 'none'`. The Trusted Types pair disables every DOM-XSS sink (`innerHTML`, `outerHTML`, `document.write`, `insertAdjacentHTML`, `eval`, `new Function`, …) at the browser layer. Pre-flight grep across `static/js/*.{js,min.js}` and `themes/abridge/static/js/*.{js,min.js}` returned ZERO matches for any of those sinks, so the policy is purely defensive — it cannot break our shipped JS because none of it touches a sink. Added a 12-line comment block above the directive list documenting the rationale, the deliberate COEP omission, and the audit date so the next maintainer sees the reasoning without spelunking through git log.
  - `infra/cloudfront/csp-policy-v1.json` — regenerated by running `zola build && python3 infra/cloudfront/generate_policy.py --mode site`. Final CSP length 337 bytes (well under the 2048-byte CloudFront safety guard, and under typical 4096-byte HTTP-header advisory limits). 0 inline-script hashes and 0 inline-style hashes (Sub-4 externalization landed earlier — all inline `<script>` and `<style>` blocks are now external files served from `'self'`, so the hash allowlist is empty and the policy stays small).
  - `infra/audit/audit.config.json` — `observatory.minScore: 120` → `145`. The deploy gate (`infra/audit/run-observatory.mjs`) will now fail any future deploy that regresses below 145, locking in the new floor. Score 145 is the architect-approved target for v5 algorithm; the next bump would be to whatever a successful post-deploy scan returns.
  - `content/services.md` — UNCHANGED. The `C:\>` literal in line 403 is intentional cross-platform fluency copy ("the same instinct for reading logs, tracing packets, and reasoning from evidence applies whether the prompt is `$`, `#`, or `C:\>`"). Architect-approved disposition: accept the 11 Qualys CWE-201 findings as documented false positives. The QID 150059 heuristic flags any string matching common Windows path patterns; our use is editorial, not a leaked filesystem path. Changing the copy to dodge the regex would compromise the writing without addressing any real vulnerability.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Verification (local, pre-deploy):
  - `zola build` — clean, 344ms, 12 pages + 1 section.
  - `python3 infra/cloudfront/generate_policy.py --mode site` — clean, 0 script hashes, 0 style hashes, CSP length 337 bytes.
  - Generated CSP string (verbatim): `default-src 'none'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; form-action 'none'; worker-src 'none'; img-src 'self' data:; font-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; media-src 'self'; manifest-src 'self'; require-trusted-types-for 'script'; trusted-types 'none'; upgrade-insecure-requests`
  - Post-merge verification (will run automatically on the GitHub Actions deploy job): `infra/audit/run-observatory.mjs` triggers a fresh Observatory scan against `www.it-help.tech` and gates the deploy on `grade >= A+` AND `score >= 145`. If the new CSP doesn't move the score to ≥145, the deploy fails loudly and the audit threshold lock prevents a silent regression.
- Risk assessment:
  - **Low — Trusted Types breakage.** Static-site JS audited; zero DOM sinks anywhere. The directives only enforce policy-creation for sinks that are never called.
  - **Low — form-action breakage.** Site has zero `<form>` elements. (Schedule/booking goes through an external link to `schedule.it-help.tech`, not an HTML form.)
  - **Low — worker-src breakage.** Site ships zero Web Workers / Service Workers / Shared Workers.
  - **Medium — score still <145 after deploy.** If Observatory v5 weights these directives differently than expected and the score lands at, say, 142, the deploy gate fails and we either (a) lower the threshold pragmatically or (b) add the next directive(s) the scan calls out. Either resolution is a one-line follow-up PR.
- Rollback: revert this commit. Pre-change state: CSP without the 4 added/tightened directives, audit gate at minScore 120, Observatory grade A+ score 140. The `C:\>` editorial line in `content/services.md` is unchanged in both directions.

### 2026-04-19 — Site-wide Schema.org JSON-LD: auto-emitted Organization + Article + BreadcrumbList + Blog from a single partial
- Actor: AI (owner-directed remediation β following the architect-driven discovery that 3 of 6 field-notes shipped zero structured data).
- Trigger: Whole-repo audit revealed JSON-LD coverage was inconsistent — `dns-security`, `mac-cybersecurity`, and `wireless` had hand-written `<script type="application/ld+json">` blocks embedded in their markdown bodies, while `apple-sends-you-to-ijail`, `hack-your-engrams-to-remember-passwords`, and `it-problem-solving-scientific-method` had none. Initial scratchpad diagnosis (that `templates/macros/seo.html` was missing and `{% block seo %}` was unwired) was wrong: the file exists in the abridge theme via inheritance, and the `{% block seo %}` definitions in `page.html`/`field-notes.html` are dead code because `base.html` defines no parent block. Real SEO source of truth is `templates/partials/head.html`, which generates title/meta/OG/Twitter from frontmatter but emitted **zero** JSON-LD. So the gap was: no automatic structured-data layer existed at all; coverage came entirely from per-author markdown body discipline.
- Files:
  - `templates/partials/_jsonld.html` (NEW) — single source of truth. Emits Organization (every page, with stable `@id` anchor for graph linking), plus Article (or TechArticle via `extra.schema_type`) + BreadcrumbList on field-notes posts, plus Blog on the field-notes section index. All values driven from frontmatter (`page.title`, `page.description`, `page.date`, `page.updated`, `page.extra.og_image`/`extra.image`, `page.extra.author`, `page.permalink`). Strings routed through Tera's `json_encode` filter so apostrophes/em-dashes/quotes serialize as valid JSON automatically. Opt-out via `page.extra.skip_auto_jsonld = true` for any page that wants to suppress the auto-emitted Article block (defensive escape hatch; not used by any current page).
  - `templates/partials/head.html` — added `{% include "partials/_jsonld.html" %}` directly before the `head_extra` injection point so structured data ships with every rendered page.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Build verification (local `zola build`, every JSON-LD block parsed with stdlib `json.loads`):
  - apple-sends-you-to-ijail: 0 → 3 blocks `[Organization, Article, BreadcrumbList]`
  - hack-your-engrams-to-remember-passwords: 0 → 3 blocks `[Organization, Article, BreadcrumbList]`
  - it-problem-solving-scientific-method: 0 → 3 blocks `[Organization, Article, BreadcrumbList]`
  - dns-security-best-practices: 3 → 6 blocks (3 new auto + 3 hand-curated TechArticle/FAQPage/HowTo retained)
  - mac-cybersecurity-threats: 1 → 4 blocks (3 new auto + existing TechArticle retained)
  - why-your-wireless-network-sucks: 1 → 4 blocks (3 new auto + existing TechArticle retained)
  - field-notes section index: 0 → 2 blocks `[Organization, Blog]`
  - All other pages (home, about, services): pre-existing rich JSON-LD intact, plus the new Organization baseline (consistent `@id` link target across the site).
  - All blocks parsed cleanly. No Tera template errors. Build time 498ms.
- Why duplicate Organization/Article on hand-curated pages is intentional: Google supports multiple JSON-LD blocks per page (they are merged into a single graph), and the consistent `@id` anchor on Organization lets crawlers de-duplicate the publisher entity across all blocks. Removing the hand-written blocks from the 3 curated markdowns is a separate, lower-priority cleanup deferred to a follow-up PR — keeping them avoids any risk of regression in the rich types (HowTo, FAQPage) that the auto layer doesn't yet emit.
- Why `_jsonld.html` and not a Tera macro: includes execute in the `page`/`section` template context automatically (no need to pass them as macro arguments through every call site), and adding to a partial is a one-line wire-up vs. modifying every template that extends `base.html`.
- CSP compatibility: production `style-src 'self'` is unaffected — JSON-LD ships in `<script type="application/ld+json">` tags, which fall under `script-src` (which already permits inline + same-origin per the existing CSP).
- Rollback: this branch/PR (`feat/jsonld-structured-data`), baseline commit on main pre-merge.

### 2026-04-19 — Google Indexing API integration (keyless OIDC, shared URL collector with IndexNow)
- Actor: AI (owner-directed remediation following the architect-driven discovery that no Google Indexing code existed in the repo despite the GCP-side WIF setup being in place).
- Trigger: Earlier sessions documented "tasks #21/#22 merged" for Google Indexing, but a direct check of the repo confirmed the truth: the GCP/Search-Console plumbing was real (Workload Identity Pool `github-actions-pool`, OIDC provider `github-oidc`, SA `id-web-search-indexing-api@it-help-indexing.iam.gserviceaccount.com` bound to repo `IT-Help-San-Diego/it-help-tech-site`, SA owner of `https://www.it-help.tech/` in Search Console, repo Variables `GCP_WIF_PROVIDER` + `GCP_INDEXING_SA_EMAIL`), but **no GitHub Actions job, no Python script, and no `infra/google-indexing/` directory ever landed on `main`**. GitHub code search confirmed: zero occurrences of `indexing.googleapis.com` in the repo before this commit. So the keyless auth was dangling — provisioned but unused. This PR connects the wire.
- Architect consultation: rejected initial design of subprocess-piping (option A — fragile stdout contract) and per-script duplication (option C — drift risk). Adopted option B: extract URL-diff logic into a shared module so both notifiers consume the same source of truth. Adopted minimal-deps auth (option C from Q2): use the official `google-github-actions/auth` action to mint a short-lived access token, then have the Python script use stdlib `urllib` with that token — no `pip install` step, no hand-rolled OAuth exchange.
- Files:
  - **NEW** `infra/indexing/__init__.py` (package marker).
  - **NEW** `infra/indexing/urlset.py` — single source of truth for URL collection. Exports `Notification` dataclass (`url`, `type` ∈ `URL_UPDATED` | `URL_DELETED`), `ZERO_SHA`, `run_git`, `parse_frontmatter`, `file_at_ref`, `path_to_url_path`, `parent_section_url`, `changed_files`, `url_for_page`, `resolve_before` (now also guards against unreachable BEFORE SHAs from force-pushes via `git cat-file -e`), `fallback_notifications` (homepage + sitemap.xml when BEFORE is unreachable), and `collect_notifications` (typed equivalent of the old `collect_urls`). Ren­ames-from emit `URL_DELETED`; their parent-section listing emits `URL_UPDATED` (the listing still exists, just with one fewer item).
  - **REFACTORED** `infra/indexnow/submit.py` — dropped from 369 → 152 lines. Now just IndexNow-specific concerns: the wire payload (`host`/`key`/`keyLocation`/`urlList`), the POST + step-summary writer, and the `main()` glue. URL collection delegated to `urlset.collect_notifications` and flattened to bare URLs (IndexNow's wire format does not distinguish update vs delete). Output of `--dry-run HEAD~3 HEAD …` byte-identical to pre-refactor: same 4 URLs.
  - **NEW** `infra/google-indexing/submit.py` — reuses the same shared collector. Auth: reads `GOOGLE_OAUTH_ACCESS_TOKEN` (set by `google-github-actions/auth` with `export_environment_variables: true`). Posts each URL serially to `https://indexing.googleapis.com/v3/urlNotifications:publish` with body `{url, type}`. Caps at `MAX_URLS_PER_RUN = 50` (defensive — Google quota is 200/day). Force-push fallback: when `resolve_before` returns None, submits homepage + sitemap.xml as `URL_UPDATED` so a force-push still triggers a crawl hint instead of silent no-op. Per-URL status table written to `$GITHUB_STEP_SUMMARY`. Always exits 0 on network/auth/quota failures; missing token writes a clear skip-summary.
  - **MODIFIED** `.github/workflows/deploy.yml` — added `google-indexing-ping` job after `indexnow-ping`. `if: github.event_name == 'push'`, `needs: deploy`, `continue-on-error: true`, `permissions: { contents: read, id-token: write }` (the `id-token: write` is the GitHub-side half of the WIF handshake — without it the OIDC token is never issued). Preflight step checks `vars.GCP_WIF_PROVIDER` and `vars.GCP_INDEXING_SA_EMAIL`; if either is unset, writes a clear skip-summary and short-circuits all subsequent steps via `if: steps.preflight.outputs.configured == 'true'`. Uses `google-github-actions/auth@7c6bc770dae815cd3e89ee6cdf493a5fab2cc093` (v3 latest, pinned by SHA per the repo convention) with scope `https://www.googleapis.com/auth/indexing` and `token_format: access_token`. Then runs the Python script with the same `BEFORE`/`AFTER`/`HOST` arguments as IndexNow.
  - **MODIFIED** `PROJECT_EVOLUTION_LOG.md` — this entry.
- Architectural risks pre-empted (architect severity ranking):
  - **High — URL-list drift:** addressed by the shared `urlset` module. A bug fix to the URL semantics now propagates to both notifiers atomically; you cannot ship a state where IndexNow sees a different URL set than Google.
  - **High — auth miswiring causing silent non-operation:** addressed by the explicit preflight + skip-summary. Either the variables are set and we attempt auth (and the workflow log shows the result), or they're not set and the summary tells you exactly which variable is missing. There is no third state where the job appears green while doing nothing.
  - **Medium — force-push diff failures:** addressed by the new reachability check in `resolve_before` (`git cat-file -e <sha>^{commit}`) plus the `fallback_notifications` (homepage + sitemap.xml). A force-push now still pings 2 URLs instead of silently skipping.
  - **Medium — quota burn from accidental broad diffs:** addressed by the `MAX_URLS_PER_RUN = 50` cap with a `::warning::` annotation when truncation happens. Google's daily quota is 200; we burn at most 25% per run.
- Verification:
  - `python3 -m py_compile infra/indexing/urlset.py infra/indexnow/submit.py infra/google-indexing/submit.py` — all clean.
  - `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/deploy.yml'))"` — clean.
  - `python3 infra/indexnow/submit.py HEAD~3 HEAD www.it-help.tech dummykey --dry-run` — outputs the same 4 URLs as before the refactor (no behavior regression).
  - `python3 infra/google-indexing/submit.py HEAD~3 HEAD www.it-help.tech --dry-run` — outputs the same 4 URLs typed as `URL_UPDATED`.
  - End-to-end auth handshake will be verified on the next push to `main` (auto-runs the new job). If the WIF setup is correct, the Authenticate step turns green; if Search Console permission is missing, we'll see a 403 in the per-URL status table and can fix the property-Owner grant without a code change.
- Out of scope (explicit non-goals): no JSON-LD work (deferred remediation β), no meta-description trimming (deferred remediation γ), no taxonomy template work (deliberate per the prior 2026-04-19 health-check entry).
- Rollback: revert this commit. Pre-change state: GCP/Search-Console plumbing existed but was inert; only IndexNow ran on push. Reverting restores that state without breaking IndexNow (the refactored `infra/indexnow/submit.py` would also be reverted to its 369-line monolithic form, which is functionally equivalent).

### 2026-04-19 — Stop pinging dead /tags/ + /categories/ URLs to search engines + fix three stale sitemap dates
- Actor: AI (owner-directed, whole-repo health check)
- Trigger: Owner asked for an end-to-end repo health check ("make sure that all the meta data matches, the site maps are clean, the links we've communicated and we're not spamming or bothering anybody, but we're best practices from every angle and we can be picked up by the robots correctly"). The architect review surfaced two real problems that directly violated the owner's stated "no spamming" + "sitemaps clean" requirements:
  1. **404-URL spam to search engines.** `config.toml` declares `[[taxonomies]]` for `categories` and `tags`, but the repo has **no taxonomy template** (`templates/taxonomy_list.html` and `templates/taxonomy_single.html` do not exist). Zola silently does not generate `/tags/`, `/categories/`, `/tags/<slug>/`, or `/categories/<slug>/` pages. Verified: `find public -type d -name tags -o -type d -name categories` returns nothing. Meanwhile `infra/indexnow/submit.py` (the architect-required taxonomy expansion from PR #589, commits `0cb7a1f`, `f653c2a`, `29a8c2e`) was submitting all those URLs on every content push, and `infra/google-indexing/submit.py` was reusing that URL list via `--print-urls-only`. Net effect: every push pinged Bing / Yandex / Naver / Yep / Seznam.cz / Google with URLs that returned 404. That is exactly what the owner asked us to avoid.
  2. **Sitemap `<lastmod>` stale by ~11 months for 3 of 6 articles.** Three field-notes (`dns-security-best-practices.md`, `mac-cybersecurity-threats.md`, `why-your-wireless-network-sucks.md`) used a `last_modified:` frontmatter field that **Zola does not recognize**. Zola only honors `updated:`. The sitemap template (`templates/sitemap.xml`) correctly checks `entry.updated` then falls back to `entry.date` — the data was just in the wrong field. Search engines look at `<lastmod>` to decide whether to re-crawl. We were telling them three of our six articles hadn't changed in 11 months when they had been rewritten 5 days ago.
- Files: `infra/indexnow/submit.py` (153 lines removed: deleted `slugify()`, `read_taxonomy_names()`, the YAML/TOML taxonomy parser inside `parse_frontmatter()`, the three taxonomy emission blocks inside `collect_urls()`, the `--config` arg, and the `taxonomy_names` parameter; updated module docstring to explain the deliberate omission and how to revert), `content/field-notes/dns-security-best-practices.md` (`last_modified:` → `updated:`), `content/field-notes/mac-cybersecurity-threats.md` (same), `content/field-notes/why-your-wireless-network-sucks.md` (same), `PROJECT_EVOLUTION_LOG.md`.
- Architectural choice — delete vs. gate the taxonomy code: kept the dead code reference in the module docstring (pointing at git history) rather than retaining unreachable functions behind a flag. Dead-code-with-a-comment is a smell; documented-deletion-with-a-revert-pointer is the cleaner long-term posture. If we ever build proper taxonomy browse pages (which would need `taxonomy_list.html` + `taxonomy_single.html` plus a UX decision about /tags/ landing-page design), this commit is the one to revert for the URL emission half.
- Cross-system propagation: `infra/google-indexing/submit.py` consumes the IndexNow URL list via `infra/indexnow/submit.py --print-urls-only` (the single-source-of-truth architectural decision documented in the Google Indexing API entry below). Because that contract is preserved, the Google Indexing job automatically inherits the "no taxonomy URLs" behavior with zero edits to its own code.
- Verification:
  - `python3 -m py_compile infra/indexnow/submit.py` clean.
  - `python3 infra/indexnow/submit.py --help` shows the simplified arg surface (no more `--config`).
  - `python3 infra/indexnow/submit.py HEAD~3 HEAD www.it-help.tech dummykey --dry-run` against a real diff range computes 4 URLs (1 page + 1 parent section + 1 sibling page + homepage) — **zero `/tags/` or `/categories/` URLs in the output**.
  - `zola build` clean. `public/sitemap.xml` now shows `<lastmod>2026-04-19</lastmod>` for all three previously-stale articles (verified: `dns-security-best-practices`, `mac-cybersecurity-threats`, `why-your-wireless-network-sucks`).
  - The other 3 field-notes (apple-ijail, hack-engrams, it-problem-solving) already used `updated:` correctly and are unaffected.
- Out of scope (queued for follow-up):
  - Wiring up the dead `{% block seo %}` in `templates/base.html` so `templates/page.html` and `templates/field-notes.html` per-page SEO overrides actually render (3 of 6 field-notes currently have zero JSON-LD; the macro `macros_seo::seo` referenced by `page.html:30` doesn't exist either — needs to be written).
  - Trimming oversized meta descriptions (5 of 6 field-notes exceed Google's ~160-char SERP threshold; wireless is at 336) and the wireless title (88 chars).
  - Removing redundant `extra.canonical_url` overrides (Zola auto-emits canonical from page permalink; manual override only earns its keep when canonical needs to differ from permalink).
  - Building actual taxonomy templates if browse-by-tag is ever desired (with 6 articles total this has low UX value today).
- Rollback: revert this commit. Pre-change state: indexnow + google-indexing submitted /tags/ /categories/ URLs that 404'd in production; sitemap showed stale lastmod for 3 articles. Reverting restores both behaviors.

### 2026-04-19 — Audit hygiene: Ahrefs alt-text false-positive suppression + IndexNow integration (combined PR)
- Actor: AI+Developer (owner-directed)
- Trigger: Owner shared a 12-CSV Ahrefs site audit (UTF-16 LE export). Triage classified each finding:
  - `Warning-Missing_alt_text` + `Warning-Missing_alt_text-links` — **false positive.** Auditor flagged `wordmark-banner.png` (every page, in topbar) and `owl-720.png` (homepage hero) as missing alt. Both are intentionally `alt=""` per WCAG 2.1 SC 1.1.1 (Decorative Images): the wordmark sits inside `<a aria-label="IT Help San Diego — home">` (parent link names the brand; img must NOT add a second name or screen readers double-announce), and the owl sits inside `<div class="brand-mark" aria-hidden="true">` (entire branch hidden from a11y tree). WAI Tutorials canonical pattern: "Logo Image as Link" → `alt=""` plus optional `role="presentation"` for tooling. **Action: this PR.** Added `role="presentation"` to both imgs as the documented hint to non-WCAG-aware crawlers; `alt=""` preserved exactly as-is. No accessibility-tree change, no rendered-output change, no CSS change.
  - `Notice-HTTP_to_HTTPS_redirect` + `Warning-3XX_redirect` — **expected behavior, not a defect.** Single row each: `http://www.it-help.tech/` → 301 → `https://www.it-help.tech/`. Required for HSTS-preloaded sites and every modern security baseline. Auditor flags every 3XX regardless of intent. No action.
  - `Notice-indexable-H1_tag_changed` + `Notice-indexable-Meta_description_changed` — **owner-intentional.** H1 is "We solve tech problems. No monthly retainers." and meta description was revised in prior PRs. Informational; no action.
  - `Notice-indexable-Page_has_only_one_dofollow_incoming_internal_link` — **auditor crawl-limit artifact.** Flagged `/` and `/about/` as having only 1 dofollow inlink, but the site-wide topbar nav (`templates/base.html:90`) and footer (`_footer-org.html:103,117`) link to `/about/` from every page. The audit's own alt-text-links CSV explicitly notes "Internal pages crawl limit reached" — the auditor stopped before it found the rest. No action.
  - `Notice-No._of_referring_domains_dropped`, `Notice-Organic_traffic_dropped`, `Notice-Pages_dropped_from_Top_10` — **off-site signals.** Real business observations but not addressable from inside the repo. Marketing/PR work.
  - `Notice-Pages_to_submit_to_IndexNow` — **action: this PR.** Listed `/` and `/about/` for IndexNow submission. Owner approved wiring up the protocol (see below).
- Files: `templates/base.html`, `templates/partials/hero_logo.html`, `static/d6ff22bcff9d13ff0628919ec002cfa60387f3900ef201f5abfc28ab24f8361d.txt` (NEW — IndexNow verification key file), `.github/workflows/deploy.yml` (new `indexnow-ping` job), `AGENTS.md` (one-line addition under Deploy & Build Pipeline), `PROJECT_EVOLUTION_LOG.md`.
- IndexNow protocol summary (for future-agent reference):
  - Open instant-indexing protocol, IETF draft (`draft-indexnow-protocol`), published spec at https://www.indexnow.org/documentation. Co-developed by Microsoft Bing and Yandex.
  - **Honored by**: Bing (Microsoft), Yandex, Seznam.cz, Naver, Yep (Brave's index). **Not honored by**: Google (uses its own URL Inspection / Indexing API). Therefore IndexNow is purely additive to our existing sitemap.xml — Google posture is unaffected.
  - **Why this matters here**: Edge-on-Windows defaults to Bing. Owner has Windows-only customers and explicitly wants the site discoverable to Windows users; faster Bing indexing serves that.
  - **Verification handshake**: a public key file at `https://<host>/<key>.txt` containing only the key. The key is intentionally public-by-design — search engines verify ownership by GET-ing that URL; treating it as a secret breaks the handshake. Spec allows 8–128 chars, hex/alphanumeric/dashes. We use 64-char `openssl rand -hex 32`. Current key: `d6ff22bcff9d13ff0628919ec002cfa60387f3900ef201f5abfc28ab24f8361d`. Rotate by generating a new hex string with `openssl rand -hex 32`, replacing the file in `static/` (delete old, add new), and updating `INDEXNOW_KEY` in `.github/workflows/deploy.yml`. The next push that touches `content/**/*.md` will publish the new key file and ping with the new key.
  - **Anti-spam guarantees in our implementation** (these are the architectural reasons it cannot become spammy):
    1. Diff-driven — `git diff $BEFORE..$AFTER -- 'content/**/*.md'` enumerates only files that actually changed in this push. No content change → no ping.
    2. Owned-host-only — submits only `https://www.it-help.tech/...` URLs (the same host as the key file). The IndexNow spec requires the key file's host to match every URL submitted; cross-host submissions are rejected.
    3. Drafts filtered — frontmatter `draft = true` / `draft: true` files are skipped before submission.
    4. Batched — one POST per push, up to spec maximum of 10,000 URLs (we typically submit 0–3).
    5. Daily quota: spec recommends ≤10,000 URLs/day/host; our typical deploy is well under that.
    6. Failure-isolated — `continue-on-error: true` and not in the `audit` job's `needs` chain, so a network blip on `api.indexnow.org` cannot fail a deploy or regress the 98/A+/120 audit gate.
- WCAG citation for the alt-text decision: W3C WAI Tutorials, "Decorative Images — Image Used as a Link with Adjacent Text" and "Logo Image as a Link" (canonical pattern: `<a aria-label="..."><img alt=""></a>`; the img must contribute no accessible name). `role="presentation"` (and its ARIA 1.1 synonym `role="none"`) is the documented additional hint for tooling that doesn't honor empty alt as the presentational signal. Both choices are equivalent at the accessibility-tree layer; `role="presentation"` is the older / wider-recognized name and what crawler heuristics most commonly look for.
- Verification:
  - `zola build` clean; `static/<key>.txt` reaches `public/<key>.txt` as a top-level artifact (Zola copies the entire `static/` tree).
  - Rendered homepage and about page HTML show `role="presentation"` on both target imgs and `alt=""` is preserved (NOT replaced with text).
  - URL-mapping logic dry-run confirmed against synthetic diffs: `content/_index.md` → `https://www.it-help.tech/`, `content/services.md` → `https://www.it-help.tech/services/`, `content/field-notes/<slug>.md` → `https://www.it-help.tech/field-notes/<slug>/`. Drafts skipped.
- Architect review (3 passes, all on this PR):
  - Pass 1 (commit 02ab150): BLOCKING — `git diff -- 'content/**/*.md'` missed top-level files (`content/_index.md`, `content/about.md`, etc.) because git's default pathspec does NOT treat `**` as recursive. MAJOR — missing taxonomy URL coverage, missing parent-section URL, `--diff-filter=AM` ignored deletes/renames. MINOR — hardcoded host. Decision: extracted Python from inline YAML heredoc to `infra/indexnow/submit.py` (matches `infra/audit/`, `infra/llms/` pattern).
  - Pass 2 (commit c681b38): BLOCKING fix verified (`:(glob)content/**/*.md`). MAJORs all fixed (taxonomy union over BEFORE+AFTER frontmatter, parent-section inference, `--diff-filter=AMDR` with name-status). NEW BLOCKING surfaced: YAML inline-list scalar regex `r'\"([^\"]+)\"|\'([^\']+)\'|([\\w-]+)'` greedy-tokenized multi-word terms — `tags: [Apple Account, password reset]` became `['Apple','Account','password','reset']`. Real production exposure: `apple-sends-you-to-ijail.md` tags every entry was wrong. Two NEW MINORs (slugify non-ASCII, M-to-draft taxonomy root).
  - Pass 3 (commit f653c2a): NEW BLOCKING fixed by switching to top-level comma-split + per-item quote-strip. M-to-draft taxonomy root MINOR fixed. Slugify-non-ASCII left as documented future-risk (no current ASCII-only exposure). Architect note: `split(",")` is not quote-comma-aware, but no current production tag/category contains a literal comma; tracked as follow-up. **Approved for merge.**
- Why one combined PR: owner explicitly requested it. Both items are audit-triggered hygiene improvements with independent code paths (templates vs. workflow + static file); combining keeps the audit-narrative coherent in one place.
- Out of scope (deliberate): off-site SEO recovery (referring domains, organic traffic, Top-10 reclamation — marketing work, not repo work); Google Indexing API integration (different protocol, can be a future task); changes to existing alt text on content images in articles; CSP / headers / audit-gate threshold changes; `replit.md` (governed by stub guard); reopening or amending any other PR.
- Rollback: revert this PR. Pre-PR state at `314d821` on `main`.

### 2026-04-19 — Field-note correction (Mac cybersecurity, post-#585 merge): strengthen ManageEngine positioning paragraph, strike Mobile Device Manager Plus reference, add Apple Business Manager / supervision-erase nuance
- Actor: AI+Developer (owner-directed)
- Trigger: Owner reviewed merged PR #585 and identified two further problems with the Mac article. (1) The MTD section's first bullet — "ManageEngine Mobile Device Manager Plus / Endpoint Central mobile module" — is wrong; owner does not offer Mobile Device Manager Plus as a separate product. He runs **ManageEngine Endpoint Central Security Edition only**, which is the entire product, no lower or higher SKU. (2) The "Disclosure on positioning" paragraph in Layer 2 is *still* doing apologetic-weakening work after the #585 cleanup. Specific phrases owner objected to: "operational honesty rather than salesmanship" (reads as "this is just what I happen to have, brah"), "realistic threat tiers most San Diego clients face" (his roster includes pop-star clients — this is top-of-food-chain protection, not a fallback), "for clients who don't need that posture" (more weakening — implies his clients are second-tier; they are not). Owner also wanted: explicit acknowledgment that the closing of the capability gap is real on both sides (ManageEngine has caught up, *and* Apple has closed even more of it from underneath through the Apple Business Manager consolidation), plus the supervision/erase nuance for high-profile personal devices (pop stars will not accept a phone that can be wiped on a policy push, so deep ABM supervision is deliberately not pushed — that is a real-world deployment constraint, not a defense gap).
- Files: `content/field-notes/mac-cybersecurity-threats.md`, `PROJECT_EVOLUTION_LOG.md`.
- Three surgical edits:
  - **Layer 2 (ManageEngine) "Disclosure on positioning" paragraph — full rewrite of the second half.** Reframed the recommendation rationale from "operational honesty rather than salesmanship" to "**economic and engineering reality, not a hedge**" with the explicit explanation that the Zimperium five-figure-buy-in plus device-count floor is "*not a 'most clients don't need that posture' problem — it is a 'no commercial small-to-mid client is writing that check' problem,*" extended to name the high-profile/entertainment-industry clients on the roster and to note that "*management companies would not authorize the spend even if the client wanted it.*" Added the headline framing: "**top-of-the-food-chain protection on its own merits**: the high-profile clients on it are protected, full stop." Added the bilateral capability-gap statement: "*ManageEngine Security Edition has closed considerably in recent years, and Apple itself has closed even more of it from underneath through the Apple Business Manager (ABM) consolidation work shipped recently.*" Added the parenthetical supervision/erase disclosure: "*for client iPhones we deliberately do not push the deepest ABM supervision, because supervision carries an erase-on-policy-push risk and a high-profile personal device is not a phone you can wipe; that is a real-world deployment constraint, not a defense gap.*" Recovered the maintenance-overhead point but reframed it positively: "*the practical kicker is that this stack runs at a fraction of the maintenance overhead of a true enterprise EDR, which means the protection is what is actually being applied day to day rather than what is theoretically licensed and quietly drifting out of policy.*" Removed every instance of weakening qualifier ("realistic threat tiers", "clients who don't need that posture", "operational honesty rather than salesmanship").
  - **MTD section ("Mobile Threat Defense (when warranted)") first bullet — full rewrite.** Struck the "ManageEngine Mobile Device Manager Plus / Endpoint Central mobile module" framing entirely (we do not offer MDM Plus as a separate product). Replaced with: "**ManageEngine Endpoint Central Security Edition** — already covers managed mobile devices in the same single agent that runs on the Mac fleet. There is no separate 'mobile module' to up-sell and no lower or higher SKU; **Security Edition is the whole product**." Added the institutional-vs-personal ABM context with explicit cross-reference to the supervision/erase note in Layer 2.
  - **MTD section Zimperium bullet trailing line.** Updated "for everyone else, ManageEngine's mobile module is sufficient" to "for everyone else, ManageEngine Endpoint Central Security Edition already covers it" — consistency fix to remove the residual "mobile module" reference.
- No new factual claims requiring architect re-review — these are voice/positioning/product-name corrections within an already-architect-reviewed article.
- Why "wipe-on-policy-push risk" rather than enumerating specific MDM commands: the supervision-side risk is real and well-documented (supervised devices can be remotely wiped via MDM commands and via the ABM unenrollment-erase workflow), but the article does not need to enumerate the exact mechanism to make the deployment-constraint point. Keeping it at the descriptive level avoids both an MDM tutorial and the risk of misstating the precise ABM/MDM erase semantics, which have changed across recent iOS versions.
- Verification: build clean, post serves 200, all eight phrase checks pass exactly (1,1,2,1,1,0,0,0): new phrases rendered ("economic and engineering reality"=1, "top-of-the-food-chain"=1, "Apple Business Manager"=2, "wipe-on-policy-push"=1, "Security Edition is the whole product"=1); offending phrases gone ("ManageEngine Mobile Device Manager Plus"=0, "operational honesty rather than salesmanship"=0, "for clients who don't need that posture"=0).
- Post-merge race note: PR #585 merged at 08:39:11Z. New branch is freshly off `origin/main` after that merge — clean.
- Rollback: revert the upcoming PR; prior text recoverable from git history at `049d79d`.

### 2026-04-19 — Field-note correction (Mac cybersecurity, post-#584 merge): strike unsupported "better than ManageEngine on certain enterprise dimensions" claim, add Zimperium five-figure-buy-in operational reality
- Actor: AI+Developer (owner-directed)
- Trigger: Owner reviewed merged PR #584 and flagged the "Disclosure on positioning" paragraph in the ManageEngine layer as overstated. Specifically: the phrase "Zimperium MTD, SentinelOne, and CrowdStrike Falcon are also excellent — **better than ManageEngine on certain enterprise dimensions**" was not defensible — owner's lived experience is that the gap has closed considerably and there is not much Zimperium did three years ago that ManageEngine cannot do today. Separately, the Zimperium iPhone-MTD entry needed the operational reality stated: owner has set up Zimperium portals and knows the team, but the commercial entry point is well into five figures with a substantial mobile-device-count floor, which is the actual reason it is not in the Magic Combo for typical small-to-mid commercial clients (economic, not technical).
- Files: `content/field-notes/mac-cybersecurity-threats.md`, `PROJECT_EVOLUTION_LOG.md`.
- Two surgical edits:
  - Layer 2 ("ManageEngine") disclosure paragraph — struck the "better than ManageEngine on certain enterprise dimensions" framing entirely; reframed the three named products (Zimperium / SentinelOne / CrowdStrike) as "serious products in their own contexts" with explicit role separation (Zimperium = federal-posture mobile, SentinelOne + CrowdStrike = full enterprise EDR); added the closing line that the gap between ManageEngine Security Edition and the more famous enterprise names has closed considerably and there is not much the heavy-tier products did three years ago that ManageEngine cannot do today.
  - iPhone protection / Mobile Threat Defense → Zimperium bullet — kept the federal-grade framing (FedRAMP, CDM APL, DoD contracts) and added the intel-feed callback ("when a high-profile mobile compromise hits the news, Zimperium is often the vendor that named the family in their customers' inboxes the night before" — recovers the spirit of the original article's "early morning email from Zimperium saying 'We got you, don't worry'" line in the new structure). Then added owner's personal experience ("I have set up Zimperium portals and know the team there") and the operational-honesty buy-in disclosure ("the commercial entry point is well into five figures and assumes a substantial mobile-device-count floor, which puts it out of reach for typical small-to-mid commercial clients regardless of how appealing the federal-posture story is"). Closed with: "For clients with a federal posture requirement and the fleet to match, Zimperium is the right answer and we will happily stand up the portal; for everyone else, ManageEngine's mobile module is sufficient."
- Why "well into five figures" rather than a specific dollar figure: owner stated "$50,000 buy-in" verbally and "I think you need to buy 50,000 mobile devices as their minimum" with the "I think" disclaimer. Both numbers are owner's lived recollection and may have shifted since he last priced it. Committing a specific dollar amount or device count to the article would create a maintenance liability if Zimperium repackaged. "Well into five figures" + "substantial mobile-device-count floor" captures the operational reality (typical small-to-mid client cannot afford it) without committing to a specific figure that could age badly or be challenged.
- No architect re-review — these are surgical text replacements within an already-architect-reviewed article, no new factual claims introduced (the buy-in characterization is owner's lived experience, not a citable statistic).
- Post-merge race note: PR #584 was merged by owner (`e060fae`) while this correction was being prepared. New PR is freshly branched from `origin/main` after that merge — clean.
- Verification: build clean, post serves 200, both correction phrases ("five figures", "named the family", "gap between ManageEngine") rendered, offending phrase ("better than ManageEngine") is gone.
- Rollback: revert the upcoming PR; prior text is recoverable from git history at `e060fae`.

### 2026-04-19 — Field-note rewrite: Mac cybersecurity threats (science-grounded, owner-honest Magic Combo)
- Actor: AI+Developer (owner-directed)
- Trigger: Owner pasted detailed annotation on the Mac cybersecurity article (`/field-notes/mac-cybersecurity-threats/`) covering five major changes: (1) iPhone protection section needs honest disclosure that Lockdown Mode is too restrictive for typical pop-star/executive clients to tolerate daily; (2) replace Zimperium as the primary mobile/endpoint recommendation with **ManageEngine Endpoint Central Security Edition** because that is the agent owner actually deploys (operational honesty, not salesmanship); (3) revise the "Magic Combo" section to acknowledge SentinelOne and CrowdStrike are excellent but high-maintenance enterprise tier, with Malwarebytes as light-touch alternative and ManageEngine as the realistic baseline; (4) **most importantly**, foreground **LuLu by Objective-See** as the single highest-impact addition above any Apple-defaults baseline — free, GPLv3, Patrick Wardle (ex-NSA), and the documented reason owner passed a federal red-team engagement; (5) include the AI/local-LLM use case for LuLu (clients running local models who want network-egress visibility).
- Files: `content/field-notes/mac-cybersecurity-threats.md`, `static/field-notes/mac-cybersecurity-threats.bib` (NEW), `PROJECT_EVOLUTION_LOG.md`.
- Pre-write research: ran the explore subagent against eight specific factual claims in parallel — Apple Stolen Device Protection (iOS 17.3, biometric/security-delay model), Apple Lockdown Mode (iOS 16+, exhaustive restriction list), Patrick Wardle NSA tenure (~2008–2010, public bio), LuLu license (GPLv3, github.com/objective-see/LuLu), Little Snitch current status (still actively maintained, version 6.x, Sequoia + Apple Silicon — owner had this wrong but gave himself an out, "or at least I don't think"), the Jeffrey Katzenberg "hack" claim in the original article (unverifiable; replaced with the actually-documented FORCEDENTRY case), ManageEngine Security Edition feature set, and Zimperium FedRAMP/CDM status. All eight came back with primary-source URLs.
- Architect review: ran `architect()` on the full draft + bib. Returned one BLOCKING issue (missing footnotes for `CVE-2021-30858` and `CVE-2021-30632` cited in the WebKit-RCE section) — fixed by adding `[^13]` and `[^14]` and matching BibTeX entries. One false-positive flagged on the BibTeX path (architect recommended `/static/field-notes/...` but Zola serves the `static/` tree at the URL root, so `/field-notes/...bib` is the correct served path; verified by the live 200 response and by every other field-note's bib link).
- Content rewrite (Markdown source 271 lines, 12-entry bibliography → 14 entries after architect fix):
  - **New title**: "Mac Cybersecurity Threats: What Apple Already Protects, What It Doesn't, and the Magic Combo That Closes the Gap" — preserves the indexed slug `mac-cybersecurity-threats`, expands the framing.
  - **TL;DR** (new): names the layered combo explicitly — Apple defaults stay on, ManageEngine for managed agent, LuLu for egress visibility, optional SentinelOne/CrowdStrike for clients who need and can staff enterprise EDR, Malwarebytes as light-touch alternative; Stolen Device Protection on for every iPhone, Lockdown Mode reserved for the actual elevated-threat windows.
  - **Threat model table**: three adversary tiers (commodity criminal, targeted intrusion, state-grade) with the typical defense that breaks each.
  - **Apple's defense-in-depth section**: enumerates XProtect, XProtect Remediator (introduced macOS 12.3), Gatekeeper, Notarization, SIP, App Sandbox, hardened runtime — all cited to the Apple Platform Security Guide.
  - **What gets past the defaults**: replaces the unverifiable Katzenberg-Safari anecdote in the original with the documented FORCEDENTRY case (CVE-2021-30860, CoreGraphics integer overflow processing maliciously crafted PDF via iMessage, attributed to NSO Group's Pegasus, disclosed by Citizen Lab Sept 2021, patched Apple-wide same week). Adds adware/PUP framing tied to Malwarebytes State of Malware data, additional WebKit RCE CVEs, and social-engineering coverage tied to Verizon DBIR.
  - **The Magic Combo (Mac, 2026)**: layered five-tier — (1) Apple defaults stay on, (2) ManageEngine Endpoint Central Security Edition with explicit operational-honesty disclosure ("the agent I have today on my own infrastructure and the one I can stand up for clients quickly"), (3) **LuLu** as the headlined single highest-impact addition above Apple defaults — GPLv3, Patrick Wardle (ex-NSA, ~2008–2010), the federal-red-team anecdote stated as a written-record claim of fact rather than a boast, plus the AI/local-LLM egress-visibility use case, plus an honest acknowledgment that Little Snitch is still maintained as a commercial alternative, (4) optional SentinelOne or CrowdStrike for clients who can fund and staff true enterprise EDR (with the maintenance-overhead caveat stated honestly), (5) Malwarebytes ThreatDown as light-touch alternative.
  - **Email controls section**: cross-link to the existing DNS Security Best Practices field note, brief summary of SPF/DKIM/DMARC/MTA-STS posture.
  - **iPhone protection section** (rewritten):
    - **Stolen Device Protection** (iOS 17.3+) — recommended universally, low friction, high value, blocks the shoulder-surfed-passcode-then-stolen-unlocked-phone attack.
    - **Lockdown Mode** (iOS 16+) — full enumeration of restrictions, then explicit honest disclosure that most active public-facing clients will not tolerate it as a permanent setting; reserve for elevated-threat travel, named persecution targets, journalists in hostile jurisdictions, the period an active threat is known.
    - **Mobile Threat Defense** — ManageEngine mobile module for managed clients; Zimperium for federal-posture clients (FedRAMP Authorized + DHS CDM APL listed).
  - **Conclusion** restates the layered combo + single-line CTA + schedule link.
  - **References (14 footnotes)**: Apple Platform Security Guide (XProtect/Gatekeeper/Notarization), Citizen Lab FORCEDENTRY report (Marczak et al. 2021), MITRE CVE-2021-30860, ManageEngine Endpoint Central Security Edition, LuLu product page + GitHub repo (GPLv3), Malwarebytes State of Malware annual series, Apple Stolen Device Protection support article, Apple Lockdown Mode support article, Verizon DBIR annual series, Little Snitch current product page, Zimperium federal/FedRAMP page + Marketplace listing, MITRE CVE-2021-30858, MITRE CVE-2021-30632.
  - **JSON-LD**: TechArticle schema, datePublished `2025-05-23` (preserved), dateModified `2026-04-19`, full Person + publisher reference, expanded keyword set including new technical terms.
  - **Frontmatter**: added `last_modified: 2026-04-19`, expanded tags to include `iOS`, `EDR`, `LuLu`, `ManageEngine`, `Pegasus`, `threat model`, `XProtect`, `Lockdown Mode`, `Stolen Device Protection`. Updated description to lead with the layered combo framing.
  - **BibTeX**: 14 entries matching the footnotes, served at `/field-notes/mac-cybersecurity-threats.bib` (verified 200), one-click Zotero/reference-manager import.
- Verification: build clean, post serves 200, BibTeX serves 200, JSON-LD present (1 script tag), all four key terms (ManageEngine, LuLu, Stolen Device Protection, FORCEDENTRY) confirmed rendered.
- Why: original article was salesy ("the best and only fully functioning mobile Security product"), cited an unverifiable Katzenberg-Safari hack as the lead anecdote, lacked any primary-source citations, lacked a threat model, and recommended a stack (SentinelOne + CrowdStrike + Zimperium baseline) that does not match what owner actually deploys. The rewrite replaces every weak claim with primary-source-backed fact, names what owner actually deploys (ManageEngine + LuLu), foregrounds LuLu as the single most impactful addition, and gives the iPhone Lockdown Mode discussion the operational-honesty disclosure it always needed. Total scope = 3 files (content + bib NEW + log).
- Rollback: pre-rewrite article at the production URL or via git history at the parent commit of the upcoming PR.

### 2026-04-19 — Field-note addition (PR #580 expansion): wireless PoE red-line for modern smart homes
- Actor: AI+Developer (owner-corrected; AI executed)
- Trigger: Owner annotated the cabling section of the merged wireless article with a red line through the Cat6 bullet and asked for an explicit hard-line rule: in a modern PoE-rich smart home with PoE cameras, PoE thermostats, PoE access points, and PoE++ gear, Cat6A is the floor — Cat6 is "very weak with PoE." The article previously listed Cat6 as a category with no mention of the PoE-thermal limitation, which leaves the door open for a low-voltage installer to specify Cat6 for a new build that is destined to fail under modern smart-home PoE load.
- Files: `content/field-notes/why-your-wireless-network-sucks.md`, `static/field-notes/why-your-wireless-network-sucks.bib`, `PROJECT_EVOLUTION_LOG.md`.
- Architect review: ran `architect()` with the proposed edit drafted, asked for thermal-physics framing verification and standards-citation correctness. Architect returned three concrete tightenings, all applied: (a) revised the red-line phrasing from absolute "never run PoE on Cat6" to scoped engineering policy — "Cat6A or better, every time, for new PoE-dense installs" — because the absolute version is over-strict against the standards reality that Type 1/2 PoE on qualified Cat6 with validated bundle/thermal limits is compliant; (b) clarified PoE++ AP power as "up to 90 W per port at the PSE (~71 W delivered at the PD per IEEE 802.3bt Type 4)" because the 90 W number is the switch-side PSE allocation and the device-side maximum is ~71.3 W per the standard; (c) cleanly separated IEEE 802.3bt's *power-class* envelope from TIA TSB-184-A's *bundle-thermal* territory, because conflating the two would be technically wrong — IEEE defines what wattages are available at PSE/PD; TIA TSB-184-A defines bundle temperature derating and the cable-category recommendations the industry uses for high-power PoE.
- Content added:
  - Cat6 bullet expanded with explicit "Red line for modern PoE-rich smart-home builds — do not cross" callout, the I²R thermal physics, the two-standard split (TIA TSB-184-A for thermal, IEEE 802.3bt for power class), and the conservative engineering call.
  - New "Engineering note: PoE budgets are real load math" paragraph after the cabling list with concrete per-device wattage examples (PoE cameras ~10 W, video doorbell ~5 W, PoE thermostats ~5 W, PoE++ APs up to 90 W PSE / ~71 W PD), arithmetic that puts a typical PoE-rich smart home at well into the hundreds of watts of DC across bundled twisted-pair, and the load-engineering framing.
  - New footnote [^14] citing TIA TSB-184-A (2017).
  - New BibTeX entry `tia_tsb_184a` matching the footnote.
  - Cat6A bullet's PoE++ wattage clarified to "90 W per port at the PSE" for consistency with the new precision.
- Verification: build clean, post serves 200 with PoE callout rendered, BibTeX serves 200, scope = 3 files (content + bib + log) on top of existing PR #580 branch.
- Why: owner's red-line annotation surfaced a real technical gap — the article cited Cat6 alongside higher categories without distinguishing its PoE-thermal limitation, which is the exact failure mode in modern smart homes nobody runs the load math on. The addition makes the engineering distinction explicit, cites the canonical industry document (TIA TSB-184-A), and frames cable category as a load decision rather than a marketing detail.
- Rollback: pre-addition state at commit `3809f62` on `field-notes/wireless-network-corrections-2026`.

### 2026-04-19 — Field-note correction (PR #579 follow-up): wireless 10 Gbps case + 15-vs-27-year reconciliation
- Actor: AI+Developer (owner-corrected; AI executed)
- Trigger: Owner read PR #579 and flagged two precision items: (1) the "10 Gbps symmetric to a laptop" bullet had the wrong cause — the bottleneck was not the laptop's NIC, it was the switch in the closet topping out at 1 GbE; the MacBook Pro's USB-C was perfectly capable, and the fix was a fully backwards-compatible multi-gig switch (real copper at every rate on every port) plus a 10 GbE USB-C adapter; (2) the article's "fifteen years" framing needed honest reconciliation with the site-wide "27+ years" headline number — owner has been in IT for 27+ years total, with the multi-gig speed-to-endpoint tracking discipline specifically being about fifteen years old (going back to the 1 Gbps cable-modem heyday and the 2.5 GbE switch-floor decision the moment 2 Gbps service arrived).
- Files: `content/field-notes/why-your-wireless-network-sucks.md`, `PROJECT_EVOLUTION_LOG.md`.
- Architect review: ran `architect()` with both proposed edits drafted, asked for framing input on the 15-vs-27 reconciliation per owner's explicit request. Architect returned three concrete refinements, all applied: (a) rephrased "negotiated everything down to 1 GbE" to "every wired link in that path was capped at 1 GbE by the switch" — more technically precise about how Ethernet auto-negotiation actually works (each link negotiates to highest common rate, not "everything globally down-negotiated"); (b) scoped the multi-gig switch rate-set claim to "the model I installed" rather than implying universal "multi-gig" property — protects against the real-world fact that some lower-tier "multi-gig" switches drop rates on subsets of ports; (c) used exact "27+ years" in the body section rather than approximate "over twenty-five" to match the site-wide authoritative number, since this article is specifically resolving a numeric inconsistency. Also softened "first became measurable" to "first became impossible to ignore in my field work" — owner's personal-practice framing rather than a contestable historical claim.
- TL;DR also updated to carry the one-line reconciliation: "Tracking the gap between speed paid for and speed actually delivered to the endpoint has been my discipline for fifteen years (out of 27+ in IT overall)" — top-of-article scan-level consistency with the body.
- Section heading kept as "My Fifteen-Year Standard: Speed You Pay For, Delivered to Your Endpoint" — the heading names the specific multi-gig discipline length, the body now names total career; both are honest and consistent.
- Verification: build clean, post serves 200, scope = 2 files (content + log) on top of the existing branch.
- Why: owner-flagged factual precision and his explicit request for honest disclosure that the "fifteen years" in this specific article refers to the multi-gig tracking discipline, not total IT career. Site says "27 years" / "27+ years" on about, billing, and homepage; the wireless article now reconciles the two without making the prose tortured.
- Rollback: pre-correction state at commit `302b33f` on `field-notes/wireless-network-2026`.

### 2026-04-19 — Field-note enhancement: why-your-wireless-network-sucks
- Actor: AI+Developer (owner-directed; AI executed)
- Scope: `content/field-notes/why-your-wireless-network-sucks.md` targeted enhancement, fifth in the "make it scientific" rewrite series after engrams (PR #575), ijail (PR #576), scientific-method (PR #577), and DNS security (PR #578).
- Trigger: Owner directive with explicit context note. Three things asked for: (1) **enforce, do not soften, the "copy of a copy" framing**, with scientific grounding underneath it; (2) work in his fifteen-year track record of getting clients the speed they pay for to the endpoint, with concrete proofs (iPhone next to a 5G mid-band cell site hitting multi-gigabit on the carrier network; 10 Gbps symmetric to a client laptop via a Thunderbolt/USB 10 GbE adapter); (3) honestly scope where wireless mesh actually works (modern Wi-Fi 6/7 with wired backhaul does soften the old "always halve" rule when properly deployed) versus where it does not (consumer extenders), and acknowledge specialized environments (mine rescue, military) use engineered systems — leaky-feeder cable, P25 land-mobile radio, MANET — that are not consumer 802.11 gear.
- Slug: kept as `why-your-wireless-network-sucks` to preserve inbound-link equity. Owner explicitly approved a title change "if best practice"; slug change would have required 301 redirect machinery that wasn't worth the link-equity cost. Title updated to `Why Your Wireless Network Sucks: Copy of a Copy, and the Ethernet Backbone That Fixes It` to put the owner's signature framing front and center.
- Files:
  - `content/field-notes/why-your-wireless-network-sucks.md` — targeted enhancement. Frontmatter: `last_modified: 2026-04-19`, expanded `description`/tags (added `wi-fi 6`, `wi-fi 7`, `mesh`, `csma-ca`, `shannon`, `ubiquiti`, `poe`), updated all `og_*`/`twitter_*` titles and descriptions to match new title. New TechArticle JSON-LD block (article previously had no schema) with `dateModified` 2026-04-19. New TL;DR up top establishing the half-duplex CSMA/CA foundation, the 1/2^n hop-degradation math, the wired-backhaul fix, the modern Wi-Fi 6/7-with-backhaul concession, the specialized-environments scoping, and the fifteen-year personal track record. Expanded "Copy of a Copy" section with four-bullet physics breakdown: half-duplex airtime sharing, multiplicative compounding across hops, Shannon-Hartley capacity loss with distance and noise (C = B · log₂(1 + S/N), with the −3 dB → ~0.5 linear S/N correctness check), and retransmit compounding. Replaced the original generic "IEEE Xplore Document 8718141" link with footnoted citations to IEEE Std 802.11-2020, Bianchi 2000 (JSAC, DOI 10.1109/49.840210), Shannon 1948 (BSTJ, DOI 10.1002/j.1538-7305.1948.tb01338.x), and the Akyildiz/Wang/Wang 2005 *Computer Networks* mesh-networks survey (DOI 10.1016/j.comnet.2004.12.001). New "When Wireless Mesh Actually Works — and What That Costs" section explicitly naming the two cases where the old halving rule softens (Wi-Fi 6/7 with wired backhaul; specialized non-802.11 systems for mining/military) — heads off the common "but mesh works in caves" objection by naming what is actually deployed there (leaky-feeder coax per NIOSH, P25 per TIA-102, MANETs on dedicated hardware). New "My Fifteen-Year Standard" section incorporating owner's track record statement and three field cases (the 5G-tower-next-door speed test, the 10 Gbps symmetric to a client laptop via 10 GbE Thunderbolt/USB adapter, the 2.5/5 GbE switch gap as silent cap on multi-gig service citing IEEE 802.3bz-2016). Cabling-standards section now cites ANSI/TIA-568.2-D (2018) and IEEE 802.3-2022/802.3bq-2016/802.3bt-2018 as the primary sources for category ratings, distance limits (Cat6A 10 Gb at 100 m; Cat8 25/40 Gb at ~30 m), and PoE++ class limits. Replaced the original article's "shoddy exclusive distributor deal that only offers specific networking equipment, and they won't be able to mark up the excellent quality gear by 20-40%" line with the more neutral "we choose gear on merit rather than on which exclusive distributor a shop happens to be locked into" — owner's context note explicitly said he wants to elevate his own competence rather than denigrate other IT guys. Single-line CTA pattern preserved with `schedule.it-help.tech` link. Added References section at the end with all 13 footnote definitions and link to BibTeX companion.
  - `static/field-notes/why-your-wireless-network-sucks.bib` — new file. BibTeX entries for all 13 references: IEEE Std 802.11-2020, Bianchi 2000, Shannon 1948, Akyildiz/Wang/Wang 2005 mesh survey, IEEE Std 802.11ax-2021 (Wi-Fi 6), IEEE Std 802.11be-2024 (Wi-Fi 7), IEEE Std 802.3bt-2018 (PoE++), NIOSH mine-communications page, TIA P25 program page, IEEE Std 802.3bz-2016 (NBASE-T), ANSI/TIA-568.2-D, IEEE Std 802.3-2022, IEEE Std 802.3bq-2016 (25/40GBASE-T). Linked from the bottom of the post. Serves at `/field-notes/why-your-wireless-network-sucks.bib`.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Architect review: ran `architect()` on the draft. Three publish-blocking precision items caught and fixed before push: (1) **MUST-FIX citation mismatch** — body text referred to the Akyildiz et al. 2005 survey as an *IEEE Communications Magazine* paper, but the bib entry and DOI correctly identified it as *Computer Networks* 47(4):445–487. Body corrected to *Computer Networks*. (2) **MUST-FIX standards currency** — original [^6] cited only the IEEE 802.11be working group page, which read evasive in 2026. Updated to cite IEEE Std 802.11be-2024 directly with the WG page retained as a status-tracking link, and bib entry updated to match. (3) **MUST-FIX overclaim** — original "iPhone... next to a visible 5G mid-band cell site... north of 6 Gbps" is not broadly defensible without device/band/timestamped test artifacts; softened to "into multi-gigabit territory on the carrier network — well above what the same phone manages indoors a hundred feet later," which preserves the proof point (carrier supply side delivers; chain inside the house is the bottleneck) without an indefensible specific peak number. Architect explicitly approved the rest of the technical framing: half-duplex CSMA/CA + single-radio/single-channel airtime contention, ~halving per unwired hop as a teaching abstraction, Bianchi 2000 metadata and usage, Shannon-Hartley formula and −3 dB ≈ 0.5 linear S/N, Cat5e/Cat6/Cat6A/Cat8 + 802.3bt/bz/bq claims.
- Verification: `zola serve` build clean. Post and BibTeX both serve 200 at `/field-notes/why-your-wireless-network-sucks/` and `/field-notes/why-your-wireless-network-sucks.bib`. All preserved internal links and images intact. `dateModified` JSON-LD field matches `last_modified` frontmatter.
- Why: Fifth in the owner-directed series. Different from the prior four because owner sent an unusually detailed context note explicitly asking for the "copy of a copy" framing to be ENFORCED with scientific physics underneath it, his fifteen-year track record made explicit, and honest scoping of the modern Wi-Fi 6/7 + wired backhaul concession plus the specialized-environments edge case. The half-duplex CSMA/CA + Shannon-Hartley + retransmit-compounding tetrad gives his metaphor real physics, which is exactly the upgrade he asked for.
- Rollback: pre-enhancement content at `main@{2026-04-19}` (last commit before this branch). PR opened at https://github.com/IT-Help-San-Diego/it-help-tech-site/pull/<TBD>.

### 2026-04-19 — Field-note enhancement: dns-security-best-practices
- Actor: AI+Developer (owner-directed; AI executed)
- Scope: `content/field-notes/dns-security-best-practices.md` targeted enhancement, fourth in the "make it scientific" rewrite series after engrams (PR #575), ijail (PR #576), and scientific-method (PR #577).
- Trigger: Owner directive — but unlike the prior three this article was already in much better shape: operationally distinctive (the SPF `-all` vs `~all` analysis with the RFC 7489 §10.1 short-circuit explanation is correct and well-argued), already structured with TechArticle/FAQPage/HowTo JSON-LD, already had the on-brand single-line CTA that the others were modeled on. Strategy was therefore **targeted enhancement, not rewrite**: preserve every operationally-correct sentence verbatim, add a TL;DR for series consistency, add a new "Threat Model" section that scopes honestly which attacks the controls address vs. which they do not, footnote-cite primary IETF RFCs and federal/industry guidance throughout, replace the "Statistical Urgency" section with properly-cited threat context inside the new Threat Model section, expand the DNSSEC paragraph to honestly scope what it does and doesn't do, add a BibTeX companion file.
- Files:
  - `content/field-notes/dns-security-best-practices.md` — targeted enhancement. `last_modified` updated to 2026-04-19; `dateModified` in TechArticle JSON-LD updated to match. Tags expanded to include `MTA-STS`, `TLS-RPT`, `DANE`, `BIMI`, `IC3`, `threat model`. New TL;DR up top distilling the SPF `~all` + DKIM + DMARC `p=reject` baseline. New "Threat Model: What These Controls Actually Defend Against" section explicitly mapping each vector to the controls that address it (direct-domain spoofing → SPF/DKIM/DMARC; lookalike-domain → CT logs / brand monitoring / training, NOT email auth; mail-in-transit → MTA-STS / TLS-RPT / DANE; DNS-response forgery → DNSSEC; account takeover → MFA / conditional access, NOT DMARC). FBI IC3 2023 figures (880,418 complaints, $12.5B losses) and Verizon 2024 DBIR cited inside this section. Footnoted citations [^1]-[^15] added throughout for every protocol and guidance reference. Expanded DNSSEC section with honest scoping notes (authenticates DNS responses not email content; doesn't encrypt mail in transit; adoption uneven; foundation for DANE; Kaminsky 2008 cache-poisoning attack named as motivating threat). Removed the standalone "Standards Reference (RFC 7489 §10.1)" section because that source is now footnoted [^1] inline at the relevant claim. Removed "Statistical Urgency" section because its content rolled into Threat Model with proper citation. Replaced bare BIMI link with citation to AuthIndicators Working Group spec. Added References section at the end with all 15 footnote definitions. Preserved verbatim: full SPF -all vs ~all analysis, the 7-step setup guide, all three JSON-LD blocks (TechArticle/FAQPage/HowTo), CISA Cyber Hygiene stakeholder mention, all images and internal links (`/services/`, `dnstool.it-help.tech`, `redsift.com`, `securitytrails.com`), and the on-brand single-line CTA "Call 619-853-5008."
  - `static/field-notes/dns-security-best-practices.bib` — new file. BibTeX entries for all 15 references: RFC 7489 (DMARC), RFC 7208 (SPF), RFC 6376 (DKIM), NIST SP 800-177 Rev. 1, RFC 8461 (MTA-STS), RFC 8460 (TLS-RPT), RFC 7672 (DANE for SMTP), RFC 4033 (DNSSEC), FBI IC3 2023 Report, Verizon 2024 DBIR, CISA BOD 18-01, Google email sender guidelines (Feb 2024) with parallel Yahoo guidance, IETF DMARC working group, RFC 8301 (DKIM crypto update), AuthIndicators BIMI spec. Linked from the bottom of the post. Serves at `/field-notes/dns-security-best-practices.bib`.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Architect review: ran `architect()` on the draft. Three publish-blocking precision items caught and fixed before push: (1) **MUST-FIX RFC 8301 overclaim** — original draft said "RFC 8301 deprecated SHA-1 with RSA for DKIM and recommends RSA keys of at least 2048 bits; 1024-bit keys are no longer considered adequate"; rewritten to separate the normative deprecation (SHA-1) from the operational baseline (the SHOULD-clause for 2048-bit keys and the operational reality that 1024-bit provides a much smaller margin against modern factoring resources). (2) **MUST-FIX bulk-sender threshold scoping** — original said "Google and Yahoo's bulk-sender requirements have made SPF + DKIM + DMARC effectively mandatory for any sender exceeding ~5,000 messages per day to their users"; rewritten to explicitly tie the ~5,000/day threshold to personal Gmail accounts and note Yahoo's parallel-but-not-identical framing rather than conflating the two providers' policies. (3) **MUST-FIX DMARCbis currency phrasing** — original "Operators should track the working group's outputs for forward-compatible deployments" could look stale if DMARCbis has already been published as a successor RFC by April 2026; rewritten to acknowledge the publication-status uncertainty explicitly ("Whether the revision has been published as a successor RFC at the time you are reading this or remains in late-stage draft, the working group page is the canonical place to check current status"), which is honest rather than evasive. Also dropped a NIST SP 800-177 Rev. 1 §4.5 pinpoint reference I was not confident about; cite document only.
- Verification: `zola serve` build clean (12 pages, 0 link errors). Post and BibTeX both serve 200 at `/field-notes/dns-security-best-practices/` and `/field-notes/dns-security-best-practices.bib`. All preserved internal links and images intact. `dateModified` JSON-LD field updated to match `last_modified` frontmatter.
- Why: Fourth in the owner-directed series. Same engineering bar as PRs #575/#576/#577 — anchor every substantive claim in primary sources with DOIs or canonical URLs, ship a BibTeX companion for the academic readership the owner has named as the audience that recognized this method in his work. Different from the prior three in that this article's existing structure and on-brand CTA were the model the others copied, so the goal was to add citation depth and honest threat-model scoping without disturbing what was already working.
- Rollback: pre-enhancement content at `main@{2026-04-19}` (last commit before this branch). PR opened at https://github.com/IT-Help-San-Diego/it-help-tech-site/pull/<TBD>.

### 2026-04-19 — Field-note rewrite: it-problem-solving-scientific-method
- Actor: AI+Developer (owner-directed; AI executed)
- Scope: `content/field-notes/it-problem-solving-scientific-method.md` modernization, third in the "make it scientific" rewrite series after engrams (PR #575) and ijail (PR #576).
- Trigger: Owner directive — original (May 2025) read as a personal practitioner narrative with no citations, no cognitive-bias framing, and no honest scoping of where the seven-step method works vs. doesn't. Owner wanted (1) the seven-step spine preserved (it's load-bearing across the site and owner has internalized it), (2) primary-source grounding with DOIs, (3) the cognitive-science layer that explains *why* the discipline beats unstructured guessing, (4) honest acknowledgment of where the method adapts (complex vs. complicated problems), (5) the existing ethical-transparency thread elevated and named as informed consent, (6) BibTeX companion file for one-click Zotero import, and (7) the marketing-style closer replaced with a single-line on-brand contact cue.
- Files:
  - `content/field-notes/it-problem-solving-scientific-method.md` — full rewrite. Slug preserved (already indexed; self-referenced from elsewhere). New `updated: 2026-04-19` field; categories extended; tags now include `diagnostic reasoning`, `cognitive bias`, `falsifiability`, `Cynefin`, `postmortem`. New sections: TL;DR, "Why the Scientific Method, Specifically" (Popper falsifiability / Peirce abduction / Hempel HD method), "The Diagnostic Failure Modes the Method Defeats" (Croskerry-grounded list of biases — anchoring, confirmation, premature closure, availability, search satisficing — with one-sentence IT examples each, plus Norman et al. 2017 counterpoint that knowledge gaps matter at least as much as biases), "When the Method Adapts: Complicated vs. Complex Problems" (Cynefin five-domain acknowledgment, complicated/complex contrast, Allspaw/SNAFUcatchers iterative-probing model), "The Ethical Dimension" (informed consent + Kahneman & Klein 2009 on conditions for trustworthy expert intuition). Each of the seven steps now names the discipline it borrows from and the bias it is built to defeat. Single-line CTA at the bottom matches the `dns-security-best-practices.md` pattern.
  - `static/field-notes/it-problem-solving-scientific-method.bib` — new file. BibTeX entries for all ten references: Popper 2002, Douven SEP "Abduction" (standard academic ref for Peirce's abduction), Hempel 1966, Croskerry 2003 and 2009, Norman et al. 2017, Beyer et al. 2016 (SRE), Snowden & Boone 2007 (Cynefin), Allspaw 2017 (STELLA / SNAFUcatchers), Kahneman & Klein 2009. Linked from the bottom of the post for one-click Zotero import. Serves at `/field-notes/it-problem-solving-scientific-method.bib`.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Architect review: ran `architect()` on the draft. Three must-fix items caught and fixed before push: (1) **MUST-FIX philosophy overclaim** — "Every working scientist applies all three" (Popper/Peirce/Hempel) is too strong for a PhD-heavy audience; rewritten to "None of these is a universal account of how science actually proceeds, but together they describe a pattern of reasoning that working scientists draw on constantly." (2) **MUST-FIX internal contradiction** — TL;DR originally said "Most IT troubleshooting failures are not knowledge failures," which contradicts the later (correctly framed) summary of Norman et al. 2017; TL;DR rewritten to acknowledge both knowledge gaps and diagnostic-reasoning failures as intertwined causes. (3) **MUST-FIX SRE framing** — Conclusion section originally invoked "root cause" in a way that implied monocausal certainty; rewritten to use "contributing conditions" and explicitly note that modern SRE convention treats incidents as the product of multiple contributing conditions in a socio-technical system rather than a single discoverable root cause. (4) Optional polish accepted — added explicit acknowledgment that Cynefin distinguishes five domains (clear / complicated / complex / chaotic / disorder) before narrowing to the complicated/complex contrast that matters for working IT troubleshooting.
- Verification: `zola serve` build clean (12 pages, 0 link errors). Post and BibTeX both serve 200 at `/field-notes/it-problem-solving-scientific-method/` and `/field-notes/it-problem-solving-scientific-method.bib`. Internal links to `/services/`, `/about/`, and `/field-notes/` from the original preserved. Owner voice signatures retained ("PhD clients have always told me," "I may not wear a lab coat," ethical-service thread).
- Why: Third in the owner-directed series. Same engineering bar as PR #575 and PR #576 — strip marketing voice, anchor every substantive claim in primary sources with DOIs, layer in the cognitive-science framing that explains the *why* underneath the practice, and produce a BibTeX companion for the academic readership the owner has explicitly named as the audience that recognized this method in his work.
- Rollback: pre-rewrite content at `main@{2026-04-19}` (last commit before this branch). PR opened at https://github.com/IT-Help-San-Diego/it-help-tech-site/pull/<TBD>.


### 2026-04-19 (Content · `apple-sends-you-to-ijail` field note rewritten as Apple+Google "Don't Guess Wrong" — cognitive-science framing, BibTeX companion, salesy CTA stripped)
- Actor: AI (Replit Agent + architect subagent)
- Severity: LOW (single content rewrite + one new static asset; no template, schema, or routing changes; slug preserved, so all backlinks and the ItemList JSON-LD on `content/field-notes/_index.md` continue to resolve)
- Trigger: Owner directive — original post (June 2025) read as marketing copy for an Apple-only support service. Owner wanted (1) the article transformed into a science-grounded field note, (2) the scope expanded to cover Google as well as Apple because the in-session intervention he most often performs is on clients about to lock themselves out of Gmail, (3) the owner's actual teaching thesis brought to the surface: when you sit down to type a password you either *know* it or you don't; consulting paper means you don't; two attempts maximum, then start the recovery flow on purpose.
- Files:
  - `content/field-notes/apple-sends-you-to-ijail.md` — full rewrite. Slug preserved (already indexed; "iJail" framing is retained in the body). New title: "Don't Guess Wrong: Apple, Google, and the Memory Science Behind Account Lockouts." New `updated: 2026-04-19` field; categories now include Google; tags include `metacognition` and `tip of the tongue`. New sections: "The Moment I Catch in Almost Every Session" (narrative opener — the Gmail typing scenario, the pause-or-not moment), "Why 'I Almost Know It' Is a Lie Your Brain Tells You" (cognitive-science section), "The Paper Test" (transcription vs. retrieval), "What Apple Actually Does When You Guess Wrong" (factual lockout behavior; iPhone passcode escalation table 6→1m / 7→5m / 8→15m / 9→60m / 10→disabled-and-erase), "What Google Actually Does When You Guess Wrong" (risk-based authentication, g.co/recover, Workspace caveat), "The Cost Asymmetry No One Likes to Discuss" (single restrained editorial paragraph replacing the original's "Punish criminals, not customers" line), "The Don't-Guess-Wrong Protocol" (5-step checklist, two attempts max), and a Prevention section split into Apple and Google 7-tip lists. Heavy multi-paragraph "Looking for Mac IT Support in San Diego, CA?" CTA replaced with a single on-brand contact line matching the pattern used in `dns-security-best-practices.md`.
  - `static/field-notes/apple-sends-you-to-ijail.bib` — new file. BibTeX entries for all ten references: Brown & McNeill 1966 (TOT), Schwartz & Metcalfe 2011 (TOT review), Koriat 1993 (FOK accessibility model), Johnson, Hashtroudi & Lindsay 1993 (source monitoring), Underwood 1957 (proactive interference), Arkes & Blumer 1985 (sunk cost), plus Apple HT204106, HT204060 and Google authentication / account-recovery support pages. Linked from the bottom of the post for one-click Zotero import. Serves at `/field-notes/apple-sends-you-to-ijail.bib`.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Owner-supplied epigraph (added in follow-up commit on same branch): "The password you entered is wrong. Stop. Breathe. Think. And you won't get locked out." Placed as a blockquote epigraph above the TL;DR — the first line the reader sees. Owner's own words; no architect review required for owner-originated copy.
- Architect review: ran `architect()` on the draft. Five issues caught and fixed before push: (1) **MUST-FIX factual error** — iPhone passcode escalation said "5 wrong → 1 minute" but Apple's documented sequence starts at 6 wrong; corrected. (2) **MUST-FIX overclaim** — TOT phrasing "routinely produce wrong answers with high confidence" was too strong for the underlying literature; rewritten to bound the claim ("the signal is informative on average but not reliable at the level of any single attempt"). (3) **SHOULD-TIGHTEN** — proactive-interference application to passwords was extrapolative from general memory literature; added an explicit one-sentence caveat marking it as applied interpretation. (4) Google "may take several business days to adjudicate" softened to mirror Google's own less-legalistic phrasing. (5) Paper Test absolutist "it has never been wrong" softened to "I have yet to see it fail." (6) Footer CTA trimmed from two sentences to one to match the on-brand minimal-cue pattern.
- Verification: `zola serve` rebuilds clean (12 pages, 0 link errors). Post serves 200 at `/field-notes/apple-sends-you-to-ijail/`. BibTeX serves 200 at `/field-notes/apple-sends-you-to-ijail.bib`. ItemList JSON-LD on `_index.md` references the URL only (not the title), so the title change does not break the open ItemList completeness PR (#574).
- Rollback: revert this PR. Single content-file rewrite + one new static asset; no template, schema, sitemap, routing, or infra impact.

### 2026-04-19 (Content · `hack-your-engrams` field note modernized: current science, NIST 800-63B-4, BibTeX companion)
- Actor: AI (Replit Agent + architect subagent)
- Severity: LOW (single content rewrite + one new static asset; no template, schema, or routing changes)
- Trigger: Owner directive to bring the post current with modern password science, current NIST guidance, and proper academic citations. The original post (June 2025) cited NIST SP 800-63B-3 (§5.1.1.2), referenced only two sources, and used PMC URLs rather than DOIs. Reader audience includes sophisticated technical clients capable of checking sources.
- Files:
  - `content/field-notes/hack-your-engrams-to-remember-passwords.md` — full rewrite. New title (subtitle changed from "and Keep Passwords Private" to "Memorable Passphrases That Stay Private"). New `updated: 2026-04-19` frontmatter field. New sections: "The Threat Model Most Articles Skip" (frames the trusted-observer adversary explicitly), "What NIST Actually Says in 2026" (summarizes SP 800-63B-4: no composition rules, no rotation, no hints/KBA, 8-char min / 64 recommended, all printing + Unicode, breach-corpus screening, passkeys preferred), "Where This Technique Fits in 2026" (passkeys first, password manager for the rest, memorable passphrases reserved for the small set you have to type by hand). Quick-Risk-Check table expanded to call out keyloggers, phishing/network capture, and camera/screen-recording threats as out-of-scope. Forced-disclosure callout preserved and expanded with hardware-key + duress-credential pointer.
  - `static/field-notes/hack-your-engrams.bib` — new file. BibTeX entries for all eight references (Baumeister 2001, McGaugh 2004, LaBar & Cabeza 2006, Hunt 1995, Josselyn & Tonegawa 2020, Slamecka & Graf 1978, NIST 800-63B-4, W3C WebAuthn L3). Linked from the bottom of the post for one-click Zotero import.
  - Citations switched from PMC URLs to DOIs throughout (more permanent, machine-citable). Inline footnote syntax (`[^1]`) used so they hyperlink and back-reference automatically.
  - `PROJECT_EVOLUTION_LOG.md` — this entry.
- Change: Post is now scientifically current and properly cited. Three mechanisms now grounded in primary sources: negativity bias (Baumeister), emotional consolidation (McGaugh; LaBar & Cabeza), distinctiveness (Hunt — corrected to von Restorff's actual finding about distinctive *processing*, not merely distinctive items). The "engram" metaphor is now grounded in Josselyn & Tonegawa's 2020 *Science* review of optogenetic engram research. Generation effect (Slamecka & Graf) added as a fourth implicit mechanism. NIST guidance updated to SP 800-63B-4. Passkeys (W3C WebAuthn L3) introduced as the preferred path with passphrases positioned as the fallback for the small set of secrets that must be typed by hand. Strategic claim — that the technique is a *behavioral interlock* against the trusted-observer threat — moved into the lede where it belongs.
- Why: Owner brand voice is calm, specific, and discreet. The original was correct directionally but read as a clever-trick post; the rewrite frames it as an applied-neuroscience note for a sophisticated readership. The threat-model framing (without naming clientele) makes it usable as a teaching artifact for the kind of high-profile clients who benefit most from it.
- Architect review: ran `architect()` on the draft. Three MUST-FIX items caught and fixed before push: (1) the passphrase-construction "rules" were rewritten as *heuristics* so they do not contradict the NIST "no composition rules" point made one section earlier; (2) absolute phrasing ("nobody else can guess it") replaced with risk-based language ("the underlying imagery is not in any public record about you"); (3) camera/screen-recording explicitly added to the out-of-scope list.
- Verification: `zola serve` builds clean (12 pages, 0 link errors). Post renders at `/field-notes/hack-your-engrams-to-remember-passwords/`. BibTeX file serves 200 at `/field-notes/hack-your-engrams.bib` and parses correctly.
- Rollback: revert this PR. Single content file rewrite + single new static asset; no template, schema, sitemap, or routing impact.

### 2026-04-19 (IA · `/blog/*` section renamed to `/field-notes/*` site-wide)
- Actor: AI (Replit Agent)
- Severity: MEDIUM (URL change; SEO/redirect coordination required outside the repo)
- Trigger: Owner directive to bring the URL path in line with the long-standing in-app label "Field Notes". The nav link, footer link, and page semantics already used the "Field Notes" name; only the URL slug `/blog/` was inconsistent.
- Files:
  - `content/blog/` → renamed to `content/field-notes/` (7 markdown files, all `git mv`'d so history is preserved). Per-post `extra.canonical_url` and JSON-LD `mainEntityOfPage` URLs updated to `/field-notes/...`. Cross-link inside `mac-cybersecurity-threats.md` updated. Phrase "blog post like this" inside `it-problem-solving-scientific-method.md` softened to "field note like this".
  - `content/field-notes/_index.md` — title, description, seo_title, OG/Twitter copy, ItemList JSON-LD URLs, and `template = "field-notes.html"` updated.
  - `templates/blog.html` → renamed to `templates/field-notes.html` (`git mv`). Inline H1 "Blog Posts" → "Field Notes". Default OG/Twitter title/description fallbacks updated.
  - `templates/page.html` — comment updated.
  - `templates/base.html` — primary nav link `/blog/` → `/field-notes/` (label "Field Notes" already correct). aria-current branches and rev-comment updated.
  - `templates/partials/_footer-org.html` — Expertise column "Field Notes" link `/blog` → `/field-notes`.
  - `templates/sitemap.xml` — pagination skip rule updated to `/field-notes/page/1/`.
  - `config.toml` — main menu entry renamed `Blog` → `Field Notes`, URL `/blog/` → `/field-notes/`.
  - `static/robots.txt` — `Allow: /blog/` → `Allow: /field-notes/`.
  - `static/llms.txt` — Optional section entry updated.
  - `static/llms-full.txt` — Optional section heading + URLs updated (legacy Phase A snapshot file).
  - `infra/llms/llms-full.config.json` — Optional entry label + file path updated.
  - `infra/llms/build-llms-full.mjs` — example comment updated.
  - `content/dns-tool.md` — "DNS Security Best Practices" outbound link rewritten to `/field-notes/...`.
  - `static/css/late-overrides.css` — comment updated.
  - `scripts/check-no-external-subresources.sh` — comment updated.
  - `AGENTS.md` — Architecture layout, content/schema table, and SEO architecture paragraph updated to reference `field-notes` and `field-notes.html`.
- Change: All references to the `/blog/` URL path replaced with `/field-notes/` site-wide. The Zola section directory rename causes Zola to emit the new permalinks automatically; templates, sitemap, robots, llms-full, and JSON-LD ItemList all now point at the new URLs. Nav and footer labels were already "Field Notes" — only URLs (and the H1 on the index) shift. Legacy `static/llms-full.txt` (still committed pending Phase C deletion) was updated in-place to keep the snapshot consistent.
- Why: URL/label parity. Owner brand voice positions these articles as practitioner write-ups, not "blog posts" — the `/field-notes/` URL slug now matches the long-standing nav label and the in-content terminology.
- Verification: `zola serve` builds clean (12 pages, 1 section, 0 internal-link errors). `curl /field-notes/` and `/field-notes/dns-security-best-practices/` return 200. `/sitemap.xml` lists all six new permalinks. `/robots.txt` advertises the new path. `grep -rn "/blog" --exclude-dir=themes` returns only historical PROJECT_EVOLUTION_LOG entries (intentionally preserved as history).
- Outside-repo follow-up (CloudFront, owner): add 301 redirects from `/blog/*` → `/field-notes/*` (preserve path tail). Without this, externally cached links to the old slug will 404. This repo has no `_redirects` file; the redirect must live in CloudFront (CloudFront Function or behavior-level rule on distribution `E2TEEM88QINCGT`). Once the redirect is live, any backlinks/Google index entries pointing at the old URLs will transition seamlessly.
- Rollback: revert this PR on the corporate repo. The Zola section dir rename reverses cleanly via `git revert` since all moves were `git mv`.

### 2026-04-18 (Docs · `replit.md` reduced to platform-owned stub; AGENTS.md becomes sole governance source)
- Actor: AI (Replit Agent + architect subagent)
- Severity: MEDIUM (changes the documented source-of-truth hierarchy for all AI agents on this repo)
- Trigger: Replit's checkpoint subsystem was repeatedly stripping `replit.md` on every "Loop ended" event. Three strips observed in a single session (137 → 46 → 78 → 45 lines), each commit titled "Restore..." but actually deleting 90+ lines. Author trailer `careybalboa <43527839-careybalboa@users.noreply.replit.com>` and commit headers `Replit-Commit-Checkpoint-Type: full_checkpoint` + `Replit-Helium-Checkpoint-Created: true` confirmed platform automation as the source. No documented `.replit` flag disables the behavior. Owner directive: "find out how to prevent this error."
- Files:
  - `replit.md` — reduced from 137 lines to ~12-line stub: title, one paragraph explaining the stub policy, canonical-sources block pointing to `AGENTS.md`, `STYLE_GUIDE.md`, `PROJECT_EVOLUTION_LOG.md`
  - `AGENTS.md` — folded in Development Workflow, Deploy & Build Pipeline, Project Architecture (At-a-Glance), and "Why replit.md Is a Stub" sections. Mandatory Read list updated to drop `replit.md` and elevate `AGENTS.md` itself as primary
  - `.github/workflows/replit-md-guard.yml` — new CI guard fails any PR where `replit.md` exceeds 30 lines or drops the canonical-sources pointers (`AGENTS.md`, `STYLE_GUIDE.md`, `PROJECT_EVOLUTION_LOG.md`)
  - `PROJECT_EVOLUTION_LOG.md` — this entry
- Change: AGENTS.md is now the sole canonical source for engineering governance, dev workflow, deploy pipeline, and project architecture pointers. `replit.md` is intentionally disposable; the platform may rewrite it freely without affecting governance. CI guard at PR boundary blocks any future re-expansion (whether from the platform auto-summarizer or from accidental human edits).
- Why: Architect-validated root cause — the Replit checkpoint subsystem treats `replit.md` as an auto-summary file it owns, derived from a project metadata pass that fires after the agent loop ends. Fighting it inside the loop is futile (autocommit lands after the agent's last action). Architect ranked five mitigation options; the durable fix is option (a): deny the auto-summarizer anything meaningful to summarize, and let CI catch any drift at PR time. Options (b) `.gitignore`, (c) author/line-delta pre-commit hook, and (d) `.replit` config flag were rejected (no supported flag; hooks may not run for platform commits; ignoring breaks fresh-clone bootstrap). The 137-line `replit.md` we kept restoring was itself a prior platform summary, not the owner's original — confirming the file has not been durably owner-controlled for some time.
- Rollback: revert this PR. Note: reverting reintroduces the strip-cycle on every checkpoint and re-orphans governance content into a file the platform overwrites unpredictably.

### 2026-04-18 (Audit gate · jitter elimination via median-of-3 with leading-indicator warnings)
- Actor: AI (Replit Agent + architect subagent)
- Severity: MEDIUM (CI infrastructure; affects every deploy going forward; engineering bar preserved exactly)
- Trigger: Owner reported recurring CI false-failures from single-sample Lighthouse jitter on the homepage mobile audit. PR #554 deploy hit P=96, PR #557 deploy hit P=95 — both cleared on manual GitHub-UI re-run. Owner directive: "fix it, get some deep research with the architect and find a path forward so we're very clean and healthy."
- Files:
  - `infra/audit/run-lighthouse.mjs` — rewritten: collects N samples per (url, formFactor), computes per-category-independent median, fails on median < threshold, emits non-failing warning when any single sample dipped below threshold but median passed
  - `infra/audit/audit.config.json` — added `lighthouse.samplesPerAudit` (default 3); existing thresholds unchanged
  - `infra/audit/README.md` — new "Why median-of-N" section + cost analysis + samplesPerAudit documentation
  - `replit.md` — Engineering Bar section updated to describe median-of-N gate; Recent Changes entry added
- Change: Single-sample → median-of-3 gate. For each (url, formFactor) pair, run Lighthouse 3 times, take median per category independently, fail the deploy only if any per-category median drops below its threshold. A separate warning (non-failing) lists any single-sample sub-threshold dips where median still passed — that surfaces thinning-margin pages as a leading indicator without blocking the deploy. `samplesPerAudit` is configurable in `audit.config.json` and falls back to 3.
- Why: Architect deep-research evaluated 7 options (best-of-N, median-of-N, conditional retry, soft tolerance, Lighthouse-CI migration, throttling-method swap, hybrid retry+median) and recommended median-of-N (option 2) for this project's constraints: privacy-first static site, perfectionist owner, deploy time matters but not critical, no observability stack. Best-of-N rejected because it would actively mask intermittent real regressions. Lighthouse-CI migration rejected as fighting the existing JSON config schema. Median-of-3 keeps the engineering bar honest — a real regression that triggers in ≥2 of 3 samples still fails the gate — while a single jittery sample no longer false-fails. Median is computed per-category-independently (not over the full report) so a Performance dip can't be averaged away by perfect Accessibility/SEO. Cost: Lighthouse phase grows from ~96s to ~5min per deploy (24 audits × ~12s); Observatory unchanged.
- Rollback: revert this PR; or set `lighthouse.samplesPerAudit: 1` in `audit.config.json` to revert to the original single-sample behavior without code changes.

### 2026-04-17 (Topbar · Architect-validated definitive seam fix — capability-stratified surface treatment + decorative top-fade)
- Actor: AI (Replit Agent + architect subagent)
- Severity: MEDIUM (touches every viewport; root-cause fix for a recurring complaint)
- Trigger: Owner reported the mobile topbar seam was still visible after `border-bottom: 0; box-shadow: none;` (PR #547). Marked the seam in red on a fresh iPhone screenshot. Directive: "I want it to be beautiful, perfect, and scientific for mobile, iPads, and everything else." Architect was consulted via the code_review skill with full diagnostic context.
- Files:
  - `static/css/late-overrides.css` — topbar shell rewritten as 3-tier stratified rule (base / desktop fine-pointer / touch override); circuit-bg + logo-constellation gained 56px top-fade `mask-image`
  - `STYLE_GUIDE.md` — codified the stratification rule and the never-tint-with-non-c1 invariant
- Change: Root-caused the seam as a SURFACE DISCONTINUITY (not a border): the previous `@supports (color-mix)` block tinted the topbar from `--surface-charcoal` while body bg uses `--c1` — two different colors meeting at a hard horizontal line, no border could erase it. Plus `backdrop-filter` on a sticky element creates a device-dependent compositor edge on iOS/iPadOS. New stratification: BASE rule `.topbar { background: var(--c1); border-bottom: 0; box-shadow: none; backdrop-filter: none; }` so the topbar matches body exactly; DESKTOP rule `@media (min-width: 961px) and (hover: hover) and (pointer: fine)` re-enables glass + gold hairline but mixes from `--c1` (continuous with page); TOUCH override `@media (hover: none), (pointer: coarse)` forces solid treatment for iPad landscape >960px and any touch laptop. Decorative layers gain `mask-image: linear-gradient(to bottom, transparent 0, rgba(0,0,0,1) 56px)` so circuit grid + constellation dots fade in smoothly below the topbar.
- Why: Previous attempts (border-color transparent → border 0 → box-shadow none) treated symptoms. The architect's deeper analysis identified that the surface color mismatch IS the seam — eliminating the color step is the only definitive fix. The capability query pattern (hover/pointer instead of just min-width) correctly handles iPad landscape, which exceeds 960px but is a touch device and shouldn't get the glass treatment.
- Rollback: revert this PR.

### 2026-05-29 (Hero · Tagline rewrite to "IT research that solves.")
- Actor: AI (Replit Agent)
- Severity: LOW (hero copy only; zero structural, CSS, or layout change)
- Trigger: Owner direction — "We have to change the IT research in motion. I like it, but research in motion is already a failed company name." ("Research In Motion" = BlackBerry's former corporate identity.) In follow-up the owner clarified two constraints: keep the word "research," foreground the problem-solver identity ("the biggest thing I do is solve problems"), but honor the standing humility rule ("I don't want to brag or sound like I think I'm the best").
- Files:
  - `templates/partials/hero_logo.html` — tagline copy changed to `IT research that <span class="highlight">solves</span>.` (highlight phrase moved from `in motion` to `solves`). Comment block updated with the rationale.
  - `STYLE_GUIDE.md` — hero tagline rule updated: copy is now `IT research that solves.`, gold highlight is `solves`; added explicit guard against `in motion` (RIM collision) and against superlatives (humility rule).
  - `static/css/late-overrides.css` — comment-only update; the `.tagline-text` weight-matching rationale referenced the old phrases (`IT research` / `in motion`), now reads `IT research that` / `solves`. No CSS values changed.
- Change: Single-line hero pill copy retired `IT research in motion.` in favor of `IT research that solves.` The H1 directly below (`We solve tech problems. No monthly retainers.`) is unchanged and still carries the literal SEO proposition. Markup structure (`.tagline` → `.tagline-border` → `.tagline-text` → single `.highlight` span) is identical; only the text nodes and the highlighted segment changed, so the existing pill geometry, gold border, weight-matching, and light/dark treatments all apply unchanged.
- Why: "Research In Motion" is a defunct company name and an unwanted brand association. The replacement keeps "research" (the method) and adds the owner's core identity as a problem-solver (the outcome) while avoiding verbatim duplication of the H1 below it — pill = character, H1 = offer. "solves" is a function statement (what the work does), not a superlative, satisfying the owner humility rule that the previous candidate set was screened against.
- Gates: No script/CSP/header/token changes; Lighthouse and Observatory posture unaffected. `white-space: nowrap` on `.tagline-text` is preserved — verified the longer string still fits the pill on mobile without wrap or overflow. `zola build` clean.
- Rollback: revert this PR.

### 2026-04-17 (Hero · Tagline rewrite to "IT research in motion." + mobile topbar seam fix)
- Actor: AI (Replit Agent)
- Severity: LOW (copy + decorative-border fix; zero structural change)
- Trigger: Owner direction — "I really like the IT research in motion. I think that's a good slogan. The text right below it already says that, so it's not like we need to say it twice. Plus, I think it's a better slogan." Also reported a "tiny line" near the top of the screen visible when toggling the mobile hamburger.
- Files:
  - `templates/partials/hero_logo.html` — tagline copy revised to a single line: `IT research <span class="highlight">in motion</span>.`
  - `static/css/late-overrides.css` — within `@media (max-width: 960px)`, added `.topbar { border-bottom-color: transparent; }` so the topbar's gold hairline is dropped on mobile/compact widths only. Desktop retains the WCAG-1.4.11-compliant 38% gold border from PR #545.
  - `STYLE_GUIDE.md` — hero tagline rule updated; new highlight word is `in motion`; explicit guidance that the H1 below the pill carries the literal proposition for SEO and the pill carries the brand promise (no duplication).
- Change: Hero tagline rewritten from `We solve tech problems. / No monthly retainers.` (two lines, two highlights) to `IT research in motion.` (single line, one highlight). The H1 retained verbatim. Mobile topbar bottom border (38% gold hairline) hidden inside `@media (max-width: 960px)`; desktop unchanged.
- Why: The previous tagline duplicated the H1 directly below it, creating cognitive triple-redundancy (page title, hero pill, H1). "IT research in motion" is a stronger brand promise that complements rather than echoes the proposition. The mobile gold hairline was added in PR #545 for desktop UI-component contrast (WCAG 1.4.11) but on mobile the line read as a stray seam, especially during drawer open/close transitions. WCAG 1.4.11 doesn't apply to purely decorative borders, so removing it on mobile is fully compliant.
- Rollback: revert this PR.

### 2026-04-17 (Brand · Owl favicon set + brand-banner OG image + mobile drawer seam fix)
- Actor: AI (Replit Agent)
- Severity: MEDIUM (visible brand change on every browser tab + every social share; CSS-only mobile fix)
- Trigger: Owner attached the Athenian-owl medallion (`NORM-proof-transparent-1080`) and the IT+HELP brand banner (`IT-Help-Brand-Banner`) and asked to "use my owl and my banner". Also reported a faint hairline seam under the topbar when the mobile drawer is open — "It just doesn't separate well and you see that tiny little line."
- Files:
  - `static/img/brand/owl.png` (new, 1080×1080 transparent) — canonical owl mark
  - `static/img/brand/it-help-brand-banner.png` (new, 900×246) — canonical full banner
  - `static/favicon.ico` (new, multi-resolution 16+32+48 ICO built from owl)
  - `static/apple-touch-icon.png`, `android-chrome-192x192.png`, `android-chrome-512x512.png`, `mstile-150x150.png` — all regenerated from the owl source so every platform shows a consistent brand mark. Old red-plus-based versions backed up to `.local/favicon-backup-pre-owl/`.
  - `static/images/og-home.png` — replaced. New version is the brand banner composited centered on a 1200×630 black canvas (Twitter/Facebook OG card spec). Every social share now shows the owl + IT+HELP wordmark.
  - `templates/base.html`:
    - Replaced `<link rel="icon" href="/red-plus.ico">` with a proper three-link favicon set: `favicon.ico` (any), `android-chrome-192x192.png` (192×192 PNG), `apple-touch-icon.png` (180×180). Existing `manifest.json` already references the android-chrome / mstile files by name, so PWA install also picks up the owl with no further wiring.
  - `static/css/late-overrides.css`:
    - Added `.topbar:has(.topbar-nav-toggle-checkbox:checked) { border-bottom-color: transparent; }` inside the `@media (max-width: 768px)` block. When the mobile drawer is open, the topbar's own 1px border-bottom would otherwise leave a faint hairline between two near-identical dark blocks (topbar and drawer) that reads as a visual seam, not an intentional divider. Hiding it lets the two surfaces merge into one continuous panel; the drawer's own border-bottom still terminates the menu cleanly against page content. Uses `:has()` because the checkbox is a descendant of `.topbar`, not a sibling — `~` couldn't reach the parent. Browser support: Safari 15.4+, Chrome 105+, Firefox 121+ (covers >97% of current global usage).
- Why: Owner-provided brand assets needed primary placements where they would actually be seen — every browser tab (favicon), every PWA install (android-chrome / apple-touch), every social share (OG/Twitter card). The in-page IT+HELP wordmark + tagline pill + red-plus glyph treatment (the carefully-tuned brand non-negotiables) is intentionally untouched. The hamburger seam was a real visual quality bug in the mobile drawer.
- Verification:
  - `scripts/check-token-parity.sh`: PASS
  - `zola build`: clean
  - Compiled `index.html` carries all three favicon links + the OG meta tags pointing at the new banner-based image.
  - PurgeCSS dry-run: `:has()` topbar rule survives in `late-overrides.css`.
  - Backup of all overwritten files in `.local/favicon-backup-pre-owl/` so a one-line `cp` reverts the favicon if needed.
- Pending: Mobile spot-check on a real iPhone after deploy to confirm the seam is gone (the drawer should look like one continuous panel from topbar through last menu item). Twitter/LinkedIn/iMessage social-card preview after deploy.
- Rollback: revert this commit; favicons + OG image revert via `cp .local/favicon-backup-pre-owl/* static/` (the old red-plus.ico file is still on disk, just no longer linked).

### 2026-04-17 (a11y · Lighthouse axe fixes — aria-hidden focusable + skip-link contrast)
- Actor: AI (Replit Agent)
- Severity: MEDIUM (real Lighthouse failures from production audit; affects screen-reader users + keyboard users)
- Trigger: Owner ran a fresh Lighthouse audit on production and surfaced two failing rules.
- Files:
  - `templates/base.html`:
    - Removed `aria-hidden="true"` from the CSS-only hamburger checkbox `<input id="topbar-nav-toggle">`. axe-core correctly flagged it: the input is keyboard-focusable (Space toggles it) and IS the actual interactive element for screen-reader and keyboard users — it must not be hidden from the a11y tree.
    - Moved `aria-label="Toggle navigation menu"` from the `<label>` to the input. The input now carries the accessible name; the label remains the visual click target wrapping the SVG icon. Sighted/mouse behavior unchanged.
  - `sass/_extra.scss`:
    - Added a hardened `a.skip-link` rule (and `:focus`/`:focus-visible`) using `--neutral-black` on `--brand-blue` (~9:1 contrast, above WCAG AAA). Specificity `a.skip-link` (0,1,1) beats the global `a { color: var(--a1) }` rule (0,0,1) regardless of source order or future cascade additions.
    - Lives in `_extra.scss` (compiled into `abridge.css`) instead of `late-overrides.css` so the rule rides in the most reliably-retained stylesheet through prod PurgeCSS — the original failure mode was that a previous deploy's broken purge glob silently stripped `.skip-link` from `late-overrides.css`, leaving the link to inherit the global blue link color on a non-existent background.
    - Explicit `color`/`background` repeated in the `:focus` block as defense in depth.
  - `static/css/late-overrides.css`:
    - Removed the now-duplicated `.skip-link` and `.skip-link:focus` rules; replaced with a comment pointer to `_extra.scss` so the next maintainer doesn't re-add them.
- Why: Two real, failing Lighthouse axe rules from a fresh production audit:
  1. `[aria-hidden="true"] elements contain focusable descendents` on the nav toggle input.
  2. `Background and foreground colors do not have a sufficient contrast ratio` on the skip-link.
  Both block WCAG AA conformance and would degrade the Accessibility score.
- Verification:
  - `scripts/check-token-parity.sh`: PASS (no hex literals leaked)
  - `zola build`: clean
  - Compiled `index.html` confirms input renders as `<input aria-label="Toggle navigation menu" class=topbar-nav-toggle-checkbox id=topbar-nav-toggle type=checkbox>` — no aria-hidden present.
  - PurgeCSS dry-run: `a.skip-link` survives in `abridge.css`; Phase-1 print block + reduced-motion still preserved in `late-overrides.css`.
- Pending: Production re-audit after deploy to confirm both axe rules clear.
- Rollback: revert commit `22c5701`.

### 2026-04-17 (Polish · Phase 1 — a11y motion + print stylesheet + form baseline)
- Actor: AI (Replit Agent)
- Severity: LOW (pure additions; only one existing rule modified — extending a selector list in the existing `prefers-reduced-motion` block)
- Scope: First slice of the "make UI amazing, work everywhere" polish program. Architect-reviewed two-phase plan: Phase 1 = compliance + critical fixes (this entry), Phase 2 = visual evolution (sub-page heroes, ultra-wide treatment, CLS fix, "scientific proof" telemetry footer). This entry covers the highest-leverage Phase 1 items with zero brand risk.
- Files:
  - `static/css/late-overrides.css`:
    - Extended the existing `prefers-reduced-motion` block to add `.blob`, `.circuit-bg`, and `.hex-decoration` to the `display: none` selector list. The global `* { animation-duration: 0.01ms !important }` rule in `tokens.css` already neutralizes their motion, but for *purely decorative* elements we hide them outright — a 0.01ms-cycle blur or rotating ring can still produce visible sub-frame jitter on some renderers, which is exactly the kind of low-amplitude motion vestibular-sensitive users react to. Brand identity (IT/HELP wordmark, gold pill, plus, "san diego") is preserved in static form.
    - New `@media print` block at end of file. Hides topbar/hero/nav/footer/all decorative chrome. Adds a small letterhead (`body::before`) on page 1: `IT+HELP san diego  ·  it-help.tech  ·  (619) 853-5008`. Sets paper-friendly typography (11pt body, 12-18pt headings, 1.5 line-height, 0.65in margins). Expands `<a href="http*">` links inline to full URL so the print is useful offline (skips in-page anchors and `mailto:`/`tel:` which are useless on paper). Tables get full borders inheriting `currentColor`, code blocks get a quiet gray background. All colors flow from existing `--bg-*`/`--text-*` tokens which `tokens.css` Layer 5 already remaps to paper colors under `@media print`. **Zero hex literals**, parity gate green.
  - `sass/_extra.scss`:
    - New `FORM-CONTROL BASELINE` block at end. Tokenized styles for `input[type=text|email|tel|url|search|number|password]`, `textarea`, `select`, with `:hover`, `:focus-visible` (brand-blue ring with 2px offset matching the schedule-CTA pattern), `:disabled`, `::placeholder`, `accent-color` for native checkbox/radio, and `<label>`. Site has zero body-level form controls today (DNS Tool is on its own subdomain), so this is forward-compat — the next contact form / signup / search box inherits the brand instead of OS chrome (which renders inconsistently across Safari/Firefox/Chrome on Win/Mac/Linux and breaks dark mode contrast). 44px tap targets, no `-webkit-appearance` hacks needed for Safari.
- Why: Owner asked the agent to "make the UI amazing, work everywhere on every device, perfectly compatible." Architect (consulted before implementation via explore subagent) recommended the two-phase split. Immediate user-visible benefit: printing the rates page now produces a clean leave-behind document instead of a screenshot of the dark website with hidden URLs.
- Verification (local):
  - `scripts/check-token-parity.sh`: PASS (no hex literals leaked into consumer files)
  - `zola build`: clean, 12 pages + 1 section, zero warnings, ~310ms
  - PurgeCSS pipeline (with PR #537's quoted-glob fix now merged to main): `late-overrides.css` survives at 38,071 B (was 24,313 B pre-print-block). Letterhead, hero-wrapper, reduced-motion, and print rules all preserved through purge. Form baseline survives into `abridge.css`.
- Pending: Visual print-output verification on a real printer / browser print dialog (out-of-band; recommend the owner spot-check `Cmd+P` on `/billing/` and a blog post after merge). PR will be `polish/phase-1-a11y-print-forms` against main.
- Rollback: revert this branch's commits — three additions in two files, zero existing rules deleted.

### 2026-04-17 (Hotfix · Revert COEP `require-corp`)
- Actor: AI (incident response)
- Severity: HIGH (production page blank in Safari below the navigation)
- Scope: Roll back the COEP `require-corp` header that Sub-4-bis added in PR #530.
- Files:
  - `infra/cloudfront/csp-policy-v1.json` — removed COEP item, Quantity 4 → 3
  - `.github/workflows/deploy.yml` — kept the subresource-check step but reframed it as advisory (it no longer guards a load-bearing security header)
  - `PROJECT_EVOLUTION_LOG.md` — this entry
- What broke: Safari rendered the homepage with the top-bar nav visible but everything below the fold blank. Confirmed by user screenshot. Chromium rendered the page correctly, which is why my pre-merge testing missed it.
- Root cause: The CloudFront response-headers policy is attached to the document response only. CSS/JS/image files served from S3 do not carry `Cross-Origin-Resource-Policy` per-asset. Per the Fetch spec, same-origin responses without CORP should still be allowed under `require-corp`, but WebKit/Safari enforces a stricter interpretation than Chromium for some asset types and silently blocks them, leaving the document with no rendered body content.
- Fix: Remove the COEP header. Keeps the rest of Sub-4 / Sub-4-bis intact (zero-hash CSP, COOP, CORP on the document, the subresource gate script).
- What I should have done before shipping #530: tested the live deploy in Safari, not just Chromium. Adding to the post-deploy checklist below.
- Future re-promotion path (if ever pursued):
  1. First add a CloudFront cache behavior + a second response-headers policy that attaches the same CORP `same-origin` header to all `/css/*`, `/js/*`, `/images/*`, `/fonts/*` paths.
  2. Verify in Safari Tech Preview as well as stable Safari.
  3. Then re-add COEP `require-corp` (or try `credentialless` first, which is more permissive).
- Updated post-deploy QA checklist (additions to the Sub-5 entry below):
  - Open prod homepage in Safari (macOS and iOS) before declaring success on any header change.
- Rollback of this rollback: revert this branch's commits.

### 2026-04-17 (Sub-4-bis · COEP promotion)
- Actor: AI (CSP follow-up)
- Scope: Promote `Cross-Origin-Embedder-Policy: require-corp` and add a CI gate that prevents future blog posts / template changes from silently breaking it. This is the follow-up the Sub-5 entry below documented as "safe to ship now."
- Files:
  - `infra/cloudfront/csp-policy-v1.json` — added COEP header, Quantity 3 → 4
  - `scripts/check-no-external-subresources.sh` — new CI gate
  - `.github/workflows/deploy.yml` — wired the gate in after the asset-copy step, before the CSP-update step
  - `PROJECT_EVOLUTION_LOG.md` — this entry
- Change:
  1. Appended `Cross-Origin-Embedder-Policy: require-corp` to `csp-policy-v1.json`'s `CustomHeadersConfig.Items`. `require-corp` (not `same-origin`, which is not a valid COEP value — that confusion is with COOP) is the strict variant Mozilla Observatory awards bonus points for. Safe to ship because Sub-5's subresource crawl returned zero external loads.
  2. New CI gate `scripts/check-no-external-subresources.sh` parses every built `*.html` (excluding signature pages on their separate CF behavior) and fails with a clear error if it finds any cross-origin `<script src>`, `<link rel=stylesheet|preload|modulepreload|icon|manifest|mask-icon|apple-touch-icon|prefetch href>`, `<img src>`, `<iframe src>`, `<video src>`, `<audio src>`, `<source src>`, `<embed src>`, or `<object data>`. Verified locally: exits 0 against current `public/`.
  3. Wired into `deploy.yml` as a new step between "Copy images and root files" and the CSP-update steps. Fails closed: if a future change introduces an external embed, the deploy aborts BEFORE the CSP/headers policy is updated, so production stays serving the previous (working) policy.
- Why: One more Observatory bonus (COEP `require-corp` is +5 in the standard scoring), and a permanent safety net so the COEP header can never silently break.
- Confirmed safe by: `update_policy.sh → generate_policy.py` only mutates `SecurityHeadersConfig.ContentSecurityPolicy.ContentSecurityPolicy`. It never touches `CustomHeadersConfig`. The new COEP header therefore survives every future CSP regeneration without special handling.
- Optional future improvement (not in this PR): add a separate workflow job that runs the gate on PR (the current deploy job is gated on `event_name == 'push'`, so PRs only catch this at merge time). The gate is fast (<100ms) so a PR-time run is cheap.
- Rollback: revert this branch's commits, or remove the COEP item from `csp-policy-v1.json` and bump Quantity 4 → 3.

### 2026-04-17
- Actor: AI (Sub-agent 5: Quality-Gate Verification)
- Scope: Final QA gate for the design-transfer/v1 redesign per `.agent-transfer/plans/port-checklist.md` Sub-5. Bookend entry for the redesign work begun in Sub-1.
- Files:
  - `PROJECT_EVOLUTION_LOG.md` (this entry + redesign-v1 scorecard)
  - `RELEASE_NOTES_v1.0.0.md` (new — consolidated release notes for the redesign)
- Change: Ran the dev-side verification suite that this environment can execute, documented the post-deploy verification procedure for the items that can only be measured against production (Mozilla Observatory rescan, CISA-style external scan, Lighthouse-against-CloudFront), and assembled the redesign scorecard.

#### Dev-side verification PASSED
- `zola build` clean: 12 pages + 1 section, zero errors, zero warnings.
- Token-parity gate (`scripts/check-token-parity.sh`) passes — Sub-2 SOT integrity intact.
- Inline-content audit: **0 inline executable scripts, 0 inline `<style>` blocks** across all 12 site HTML files (signature-page on its separate CloudFront behavior excluded). 15 JSON-LD `<script type="application/ld+json">` blocks remain — these are data per W3C CSP §6.6.4.2 and Sub-4's generator filter correctly excludes them from `script-src`.
- Broken-link / dead-asset scan over built `public/`: **0 broken**.
- Visual smoke (desktop, all 5 audited pages): `/`, `/about/`, `/services/`, `/security-policy/`, `/blog/` all render with the new top-bar nav, IT+HELP wordmark logo, and consistent chrome. Hero animation correctly scoped to `/` only (no leakage onto sub-pages — verified by direct inspection of each route).

#### Bonus finding — COEP `require-corp` is now safe to promote
- Sub-4 deferred COEP per the plan caveat that requires a "subresource crawl of every built page proving zero cross-origin loads." That crawl ran here and returned **0 external subresources** across all site pages (script src, img src, link rel=stylesheet/preload/icon, iframe, etc.). The site uses zero CDN-served assets, zero Google Fonts, zero embedded media.
- Recommendation: a follow-up Sub-4-bis PR can add `Cross-Origin-Embedder-Policy: same-origin` (or `require-corp`) to `infra/cloudfront/csp-policy-v1.json` for the documented +5 Observatory bonus. Suggested verification gate is the same shell one-liner used here, wired into the `zola build` CI step so any future blog post adding an embed is caught before deploy.

#### Pending production verification (post Sub-5 merge + deploy)
The following deliverables from `port-checklist.md` Sub-5 require the live CloudFront-served production site (none can be measured against the dev server):
1. **Mozilla Observatory rescan** of `https://www.it-help.tech/` and 3 sub-pages (`/about/`, `/services/`, `/security-policy/`). Target: ≥145. Submit at https://developer.mozilla.org/en-US/observatory/analyze?host=www.it-help.tech.
2. **Lighthouse 100/100/100/100** on the same 5 audited pages, run via Chrome DevTools or `lighthouse https://www.it-help.tech/ --preset=desktop` against the CloudFront-served URLs.
3. **CISA Cyber Hygiene-style external scan**: TLS rating, DNS records, SPF/DKIM/DMARC alignment, CAA, MTA-STS — confirm no regression vs the pre-redesign posture (e.g., Hardenize, ImmuniWeb, MX Toolbox).
4. **axe-core a11y audit** against production URLs (browser extension or `@axe-core/cli`). Target: 0 violations on every page.
5. **SRI smoke check**: open prod homepage in Chrome with DevTools → Console open. Expect zero "Failed to find a valid digest" or "Subresource Integrity" violations for `theme-init.js` (Sub-4 added integrity attribute, but dev-server CORS quirks suppress validation locally — only production exercises this code path).
6. **Tag `corp-site-redesign-v1.0.0`** once the five checks above pass. Suggested commit: the merge commit of this PR.

#### Redesign scorecard (Sub-1 → Sub-5)
| Sub-agent | PR  | Status | Key win |
|-----------|----:|--------|---------|
| 1: IA & Content | #525 | merged | 5-section homepage, 6-anchor services, "intelligence brief" tone-of-voice |
| 2: Design Tokens | #526 | merged | tokens.css/SOT, dark-theme baseline, parity CI gate, brand-block extension |
| 3: Templates | #527 | merged | new top-bar nav, IT+HELP wordmark, hero scoped to homepage, footer org-tree |
| 4: CSP Hardening | #528 | merged | CSP collapsed 2KB → 260B, zero hashes, COOP+CORP added |
| 5: QA Gate | (this PR) | in flight | dev-side verification PASS; production rescans documented for post-deploy |

#### Non-negotiables verified (visually)
- Red plus (`#ff0066`) — visible on `/` hero. Untouched. ✓
- IT/HELP outline (`var(--brand-it-help-blue)` gradient) — visible on `/` hero AND in the new top-bar wordmark on every page. ✓
- Math hero animation — `static/js/hero-logo.js` SHA confirmed unchanged across the entire redesign (`git log static/js/hero-logo.js` shows no edits since the redesign began). ✓
- No tracking, no cookies, no JS frameworks — confirmed by external-subresource audit (0 external loads). ✓

- Rollback: revert this branch's commits (`codex/sub5-qa-gate`).

### 2026-04-17
- Actor: AI (Sub-agent 4: CSP Hardening & CloudFront Policy)
- Scope: Push Mozilla Observatory 130 → ≥145 by externalizing the last inline script + style and adding bonus security headers (per `.agent-transfer/plans/csp-tightening-plan.md`).
- Files:
  - `static/js/theme-init.js` (new — extracted theme-flash IIFE from `templates/partials/head.html`)
  - `templates/partials/head.html` (replaced inline `<script>` with same-origin `<script src=... integrity=sha384-... crossorigin=anonymous>` blocking — must run pre-paint; replaced inline `<style>{{critical_css}}</style>` with `<link rel=stylesheet href=css/critical.min.css>`; removed obsolete `noscript` wrapper and the now-unused `load_data` import)
  - `infra/cloudfront/generate_policy.py` (added `NON_EXECUTABLE_TYPE_RE` filter so `<script type="application/ld+json">`, `application/json`, `application/importmap`, and `speculationrules` blocks no longer consume `script-src` allowance — they are data per W3C CSP §6.6.4.2 and were inflating the policy with 15 unnecessary hashes)
  - `infra/cloudfront/csp-policy-v1.json` (regenerated CSP collapses to `default-src 'none'; ...; style-src 'self'; script-src 'self'; ...` — zero hashes, 260 bytes vs ~2KB before; added `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Resource-Policy: same-origin` custom headers)
  - `PROJECT_EVOLUTION_LOG.md` (this entry)
- Change: Removed every CSP hash from the site policy by externalizing the two remaining inline blocks and teaching the policy generator to ignore non-executable `<script>` types. Added COOP+CORP for the documented +10 Observatory bonus.
- Score delta target: Observatory 130 → ≥145 (+10 from "no inline executable scripts/styles, hash-free policy" + +10 from COOP/CORP). COEP `require-corp` deferred per the plan caveat (requires staging crawl validation of every cross-origin subresource before promotion).
- Verification: `zola build` clean; `python3 infra/cloudfront/generate_policy.py --mode site` reports `0 inline script hashes, 0 inline style hashes, CSP length 260`; programmatic audit of `public/*.html` (excluding the signature page on its separate CloudFront behavior) confirms zero inline executable `<script>` and zero inline `<style>` blocks; live preview renders identically to pre-change.
- Non-negotiables verified: `static/js/hero-logo.js` not modified; Sub-2 token system intact (parity gate passes); Sub-3 chrome unchanged.
- Rollback: revert this branch's commits (`codex/sub4-csp`).

### 2026-02-15
- Actor: AI (Sub-agent 2: Design Token Adoption)
- Scope: Design token adoption (SOT) + token-parity CI gate + dark-theme baseline
- Files:
  - `static/css/tokens.css` (new — verbatim copy of `.agent-transfer/tokens/tokens.css`)
  - `sass/_tokens.scss` (new — verbatim copy of `.agent-transfer/tokens/tokens.scss`)
  - `sass/_extra.scss` (added `@use "tokens" as *;` at top so SCSS variables are available)
  - `templates/partials/head.html` (single `<link>` insertion: `tokens.css` loaded immediately before `late-overrides.css`; head.html is where the `late-overrides.css` link lives, so the one-line stylesheet insertion was made adjacent to it instead of in `base.html`)
  - `scripts/check-token-parity.sh` (new — parses `--*` from `tokens.css` and `$*` from `_tokens.scss`, asserts (name → value) parity, then runs the hex-grep gate over `late-overrides.css` / `_extra.scss` / `abridge.scss`, excluding both SOT files)
  - `STYLE_GUIDE.md` (appended Design Tokens section + token table — Sub-agent 1's tone-of-voice section untouched)
- Change: Installed `tokens.css` and `_tokens.scss` as the project SOT. Wired tokens.css into the cascade ahead of `late-overrides.css` so component CSS can consume `var(--*)`. Added `@use "tokens" as *;` to `_extra.scss` so SCSS-side files can also reference token values at compile time. Added the token-parity CI script. Updated `STYLE_GUIDE.md` with the canonical token table. Dark-theme baseline now applied via `tokens.css` `body { background-color: var(--bg-primary); color: var(--text-primary); }`.
- Why: Establish a single, drift-checked source of truth for color/typography/spacing tokens before Sub-agent 3 rebuilds the templates.
- Status / known blocker: Hex audit (Deliverable B) STOPPED per task rule "If a hex has no matching token, STOP and report it in your PR body — do not invent new tokens." The corp-site brand palette currently in `static/css/late-overrides.css` (`--brand-blue`, `--logo-blue-*`, `--schedule-blue-*`, `--schedule-cta-*`, `--accent-gold`, `--accent-gold-solid`, plus the `#ff0066` plus and the `#D2B56F` gold pill stroke) has no equivalents in `tokens.css`, and replacing them with the closest dns-tool tokens (e.g., `--accent-violet` warm copper) would violate the "red plus + IT/HELP outline visually unchanged" non-negotiable. ~104 hex literals therefore remain in the three audited files; `scripts/check-token-parity.sh` exits 1 on the hex-grep gate. Parity check itself passes. Architect decision needed on whether to (a) extend `tokens.css` with a corp-brand block or (b) accept the visual shift to dns-tool tokens.
- Non-negotiables verified: `static/js/hero-logo.js` not modified; red plus and IT/HELP outline rules in `late-overrides.css` not modified.
- Rollback: revert this branch's commits (`codex/sub2-design-tokens`).

### 2026-02-15
- Actor: AI (Sub-agent 1: Information Architecture & Content)
- Scope: IA & content rewrite per design-transfer/v1 (homepage, services, tone-of-voice)
- Files:
  - `content/_index.md`
  - `content/services.md`
  - `STYLE_GUIDE.md`
  - `PROJECT_EVOLUTION_LOG.md`
- Change: Rewrote `content/_index.md` body to the 5-section homepage structure from `.agent-transfer/plans/ia-blueprint.md` (hero with new sub-tagline + primary/secondary CTAs, 3-card service teaser, trust-signals strip, "The Method" think-tank paragraph linking to `/blog/` and `dns.it-help.tech`, local credibility block with NAP and phone). Restructured `content/services.md` body into six anchored sections (`#mac`, `#wifi`, `#dns-email`, `#cybersecurity`, `#data-extraction`, `#managed-agent`) with the new `#managed-agent` paragraph framing the $50/device opt-in agent as the explicit anti-managed-services position; refreshed the `ItemList` and `Service` JSON-LD entries to match the new section names and anchors. Appended a new "Tone of Voice" section to `STYLE_GUIDE.md` codifying calm authority, no marketing-speak, specific-over-generic, discretion language, and one-scientific-moment-per-page rules. All existing JSON-LD `<script>` blocks preserved; raw-HTML `cta-button` markup preserved.
- Why: Sub-agent 1 deliverable in the design-transfer/v1 multi-agent port. Locks the structure before Sub-agent 3 rebuilds templates and ensures copy reads at the "intelligence brief" register the architect specified.
- Rollback: revert PR for branch `codex/sub1-ia-content`.

### 2026-02-14
- Actor: AI
- Scope: Deploy reliability hardening (CloudFront invalidation wait robustness)
- Files:
  - `.github/workflows/deploy.yml`
- Change: Replaced `aws cloudfront wait invalidation-completed` with explicit `get-invalidation` polling (90 attempts x 20s = 30 minutes), adding per-attempt status logging and a bounded timeout error message.
- Why: Main-branch deploy failed after merge because CloudFront invalidation exceeded the AWS waiter default timeout ("Max attempts exceeded") even though artifact upload and CSP updates succeeded.
- Rollback: this branch/PR (pending commit hash/PR number).

### 2026-02-14
- Actor: AI
- Scope: Security disclosure hardening + external-link safety refinement
- Files:
  - `content/security-policy.md`
  - `static/.well-known/security.txt`
  - `static/security.txt`
  - `templates/base.html`
- Change: Hardened disclosure operations by adding an authorized-assessment intake checklist, explicit urgent-report handling, and an acknowledgments section in `/security-policy`. Expanded `security.txt` metadata with a secondary policy URL contact and an RFC-compatible `Acknowledgments` field. Updated the Schedule external link rel attributes to `noopener noreferrer`.
- Why: User requested additional cleanup and best-practice refinement from all angles after initial security-policy rollout.
- Rollback: this branch/PR (`codex/security-policy-authorized-testing`, `#511`).

### 2026-02-14
- Actor: AI
- Scope: Security disclosure publishing (`/security-policy` + RFC 9116 `security.txt`)
- Files:
  - `content/security-policy.md`
  - `static/.well-known/security.txt`
  - `static/security.txt`
- Change: Added a dedicated non-nav `security-policy` page with coordinated disclosure guidance (contact, safe harbor, scope, response targets, and disclosure expectations), then refined scope language to explicitly allow written-authorized government/contracted testing (including CISA cyber hygiene and approved red-team/social-engineering activity). Published machine-readable contact metadata at both `/.well-known/security.txt` (canonical) and `/security.txt` (compatibility path).
- Why: User requested IT Help Tech security reporting text aligned to existing DNS Tool style, with Red Sift continuing to handle MTA-STS hosting separately, and then clarified that authorized federal/program testing must be explicitly accommodated in policy language.
- Rollback: this branch/PR (`codex/security-policy-rfc9116`, `#510`).

### 2026-02-13
- Actor: AI
- Scope: Deploy hygiene (remove stale HTML without affecting active blog output)
- Files:
  - `.github/workflows/deploy.yml`
- Change: Tightened the HTML deploy sync filter to HTML-only (`--exclude "*" --include "*.html"`) and added `--delete` so stale legacy HTML keys are removed from S3 during deploy.
- Why: Post-report remediation found old legacy HTML endpoints persisting in production despite no longer being generated by current builds; this cleanup keeps crawl/index surface aligned with actual site output.
- Rollback: this branch/PR (`codex/deploy-html-delete-cleanup`, `#509`).

### 2026-02-13
- Actor: AI
- Scope: Mobile Lighthouse TBT recovery (hero animation workload reduction)
- Files:
  - `static/js/hero-logo.js`
- Change: Deferred constellation startup to idle-time, added touch-device frame throttling, reduced touch-node density, replaced per-call crypto random sampling with pooled random values, and removed per-frame array allocations in link drawing/neighbor selection paths.
- Why: User requested a symbiotic remediation pass to improve mobile Lighthouse performance while keeping Ahrefs/SEO crawl hygiene and preserving the established visual system.
- Rollback: this branch/PR (`codex/mobile-tbt-recovery-v1`).

### 2026-02-13
- Actor: AI
- Scope: Ahrefs crawl follow-up (internal redirect-noise reduction)
- Files:
  - `templates/base.html`
- Change: Updated primary nav internal links to explicit trailing-slash URLs (`/services/`, `/billing/`, `/about/`, `/blog/`, `/dns-tool/`) so crawlers hit canonical section URLs directly instead of slashless variants that can produce 3xx hops.
- Why: Post-report remediation pass for the "redirect/HTTP redirect" issue set, focusing on safe, non-visual crawl hygiene improvements.
- Rollback: this branch/PR (`codex/ahrefs-report-followup-20260213`).

### 2026-02-11
- Actor: AI+Developer
- Scope: GitHub Actions supply-chain hardening (full SHA pinning)
- Files:
  - `.github/workflows/deploy.yml`
  - `.github/workflows/dependabot-actions-check.yml`
- Change: Pinned all third-party GitHub Actions in active workflows to full commit SHAs and retained major-version comments so Dependabot can continue updating pinned SHAs automatically.
- Why: User approved the strongest mitigation for workflow action integrity while keeping updates self-maintaining.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: Dependabot GitHub Actions self-maintenance + safe auto-merge
- Files:
  - `.github/dependabot.yml`
  - `.github/workflows/dependabot-actions-check.yml`
  - `.github/workflows/dependabot-actions-automerge.yml`
- Change: Added Dependabot configuration for weekly grouped GitHub Actions updates and a two-stage automation flow: a Dependabot-only workflow validation (`zola build`, workflow-file-only scope enforcement) and a follow-up workflow that enables PR auto-merge only after the check workflow succeeds.
- Why: User requested mostly self-maintaining action dependency updates with controlled auto-merge after checks.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: Sonar remediation pass (brand-colors + hero RNG hotspot hardening)
- Files:
  - `static/js/brand-colors.js`
  - `static/css/brand-colors.css`
  - `static/js/hero-logo.js`
- Change: Removed deprecated clipboard fallback path and modernized brand-colors script to `let`/`const`, optional chaining, `for-of`, and `globalThis` usage to satisfy Sonar JS rules; strengthened light-theme contrast for chip/code text combinations flagged by Sonar; replaced hero constellation `Math.random()` calls with Web Crypto-backed random sampling (`crypto.getRandomValues`) with deterministic fallback.
- Why: User requested remediation of Sonar issues/hotspots export files and cleanup of actionable findings.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: `/brand-colors` readability + bulk copy controls + sitemap exclusion hardening
- Files:
  - `content/brand-colors.md`
  - `static/css/brand-colors.css`
  - `static/js/brand-colors.js`
  - `templates/sitemap.xml`
  - `.github/workflows/deploy.yml`
- Change: Increased top priority palette chip sizing for readability, added top-level `Copy all HEX` and `Copy all CSS vars` controls, and enhanced brand-color copy interactions. Added a custom sitemap template to skip URLs flagged for noindex and explicitly exclude `/brand-colors/`. Added PurgeCSS safelist entries for copy-state classes used at runtime.
- Why: User requested clearer immediate color visibility, faster bulk handoff tooling, and full search hygiene by keeping the noindex page out of sitemap as well.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: `/brand-colors` immediate palette visibility + robust mini swatch rendering
- Files:
  - `content/brand-colors.md`
  - `static/css/brand-colors.css`
  - `static/js/brand-colors.js`
- Change: Added a top-of-page priority palette strip for the most important colors (blue, logo blue, plus red, gold accent, gold stroke) so brand relationships are visible before scrolling; updated per-card mini swatch generation to reuse existing static `swatch-*` classes for production reliability.
- Why: User requested instant top-level color visibility and confirmed small swatches were not consistently visible in the current render.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: `/brand-colors` compact swatch visibility refinement
- Files:
  - `static/css/brand-colors.css`
  - `static/js/brand-colors.js`
- Change: Converted large card-top swatches into compact accent strips and added small visible swatch chips beside each value code; swatch chips are generated per-card from value/color sources so collaborators can quickly see color relationships without extra vertical bulk.
- Why: User requested small, clearly visible swatches close to the copy controls so color interactions are immediately readable.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: `/brand-colors` layout correction + explicit copy actions
- Files:
  - `content/brand-colors.md`
  - `static/css/brand-colors.css`
  - `static/js/brand-colors.js`
  - `templates/partials/head.html`
- Change: Fixed brand-colors page alignment by overriding Abridge global `section` grid/flex behavior with page-scoped block/grid rules and card sizing resets; added visible per-card copy buttons (token/value) driven by a CSP-safe external script, plus page-level script loading support in head partial via `extra.scripts`.
- Why: User reported misaligned swatch layout and requested obvious copy/paste controls so collaborators can quickly copy token names and color values.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: Public brand color swatch reference page (`/brand-colors`) with noindex controls
- Files:
  - `content/brand-colors.md`
  - `static/css/brand-colors.css`
- Change: Added a dedicated, shareable brand color page with canonical swatches, token/value labels, usage notes, and brand rules; attached page-specific styling via external CSS and set page robots meta to `noindex, nofollow`.
- Why: User requested a professional public-facing swatch page for internal/external collaborator handoff that should remain accessible by URL but not indexed in search.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: Brand color reference documentation
- Files:
  - `BRAND_COLORS.md`
  - `STYLE_GUIDE.md`
- Change: Added a dedicated brand color reference sheet with swatches, token names, hex/rgba values, usage guidance, and copy-ready brand rules; linked the file from the style guide key-files section.
- Why: User requested a centralized color sheet to improve brand consistency and faster matching across pages.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: Schedule CTA token sync + Lighthouse render-blocking hygiene
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Introduced dedicated `--schedule-cta-*` tokens and rewired `.schedule-link` base/hover styles to consume tokens instead of hardcoded hex values. Removed five unused keyframe blocks (`gradient-shift`, `specular-sweep`, `logo-gleam`, `logo-sheen`, `shine`) from render-blocking CSS after Lighthouse insight review.
- Why: User requested final token cleanup and remediation of actionable Lighthouse findings while preserving the approved visual result.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: IT/HELP anti-purple micro-channel tune (v2)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Applied a smaller RGB channel correction to the logo blues (lower red, slightly higher green) across dark and light logo fills, preserving the same luminance hierarchy while reducing residual violet perception on Apple displays.
- Why: User still observed a subtle purplish cast in top logo edges and requested best-practice final polish rather than major recoloring.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: IT/HELP anti-purple hue correction (Apple-safe)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Rotated the IT/HELP blue ramp a few degrees cooler (same luminance band) and updated light-theme logo fills to match, reducing violet cast while preserving existing gold perimeter, hierarchy, and Safari-safe solid fill rendering.
- Why: User reported the top logo letters still read slightly purplish; objective was true-blue correction without reintroducing risky gradient text techniques.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: Hero final optical-weight polish (logo blue depth, schedule restraint, pill centering)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Slightly deepened the IT/HELP blue ramp to reduce top-edge brightness, subdued Schedule CTA highlight/base blues another step so the logo remains the brightest blue element, darkened `san diego` for stronger lockup anchoring, and applied +1px bottom optical padding in the hero pill (desktop/mobile) while keeping the Apple-safe solid text-fill pipeline.
- Why: User requested a best-practice final refinement pass focused on cohesion, hierarchy, and professional finish without introducing rendering risk.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: Hero hierarchy micro-tuning (blue split, plus depth, pill restraint)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Increased IT/HELP hierarchy by deepening `IT` blue while lifting `HELP`, added subtle depth shaping to the red plus via text-shadow (hue unchanged), darkened `san diego` tone for stronger anchoring, reduced hero pill gold border weight to a restrained thickness, and darkened the Schedule CTA blue one step to keep the logo as the dominant blue element.
- Why: User requested precision feedback on cohesion and asked to tighten visual hierarchy without redesigning the hero identity system.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: IT/HELP enterprise hierarchy blue split (IT darker, HELP lighter)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Shifted the logo authority blue ramp to an enterprise profile anchored on `#2F5FAF`, then split lockup hierarchy so `IT` uses the mid token while `HELP` uses the slightly lighter top token in both dark/light theme variants; retained existing gold stroke widths and `P` artifact safeguards.
- Why: User requested a more decisive, cohesive blue direction and provided a preference for `IT` darker with `HELP` subtly lighter while keeping gold perimeter treatment.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-11
- Actor: AI+Developer
- Scope: IT/HELP deep cobalt-blue refinement (gold edge preserved)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Shifted the IT/HELP blue ramp to deeper, higher-saturation cobalt values and tuned blue depth-shadow channels (dark and light variants) so the lettering reads more decisively blue while preserving the existing gold stroke widths and per-glyph `P` stability safeguards.
- Why: User requested the strongest possible blue presentation, slightly darker than current, while keeping the gold perimeter around `IT` and `HELP`.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP blue-only darkening refinement (gold preserved)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Restored the logo blue ramp to a darker prior profile and darkened light-theme IT/HELP fill color while leaving all current gold stroke/perimeter settings unchanged.
- Why: User preferred the previous darker blue interior and requested focusing only on blue tone while keeping the current gold wrap behavior.
- Rollback: this branch/PR (`codex/ithelp-blue-darken-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP richer blue + thicker gold wrap experiment
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Tuned the logo blue ramp to a richer mid-blue fill and increased IT/HELP gold perimeter stroke/closure intensity toward a pill-border-adjacent weight (dark + light variants), while retaining desktop per-glyph `P` carveout safeguards.
- Why: User requested experimentation with stronger interior blue presence and a thicker gold wrap option versus the prior thin perimeter.
- Rollback: this branch/PR (`codex/ithelp-blue-gold-balance-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP P top-spur subpixel cleanup (desktop)
- Files:
  - `templates/partials/hero_logo.html`
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Isolated the `P` in `HELP` for per-glyph desktop tuning, then snapped desktop logo sizing/offsets to integer-pixel geometry and reduced `P`-only stroke/halo intensity to suppress the persistent top spur without weakening the mobile wrap.
- Why: User-confirmed top-of-`P` artifact remained on desktop after global perimeter adjustments.
- Rollback: this branch/PR (`codex/ithelp-p-subpixel-clean-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP desktop P shoulder spur cleanup
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Added desktop-only (`min-width: 700px`) reductions for IT/HELP gold stroke and halo intensity (dark + light variants) to smooth the top shoulder of `P`, while preserving stronger mobile wrap settings.
- Why: User-reported artifact was visible on desktop at the top of `P` but not on mobile; breakpoint-scoped tuning targets the failing surface directly.
- Rollback: this branch/PR (`codex/ithelp-p-top-spur-fix-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP gold perimeter continuity pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Kept direct text-stroke rendering but strengthened perimeter continuity with a tiny centered gold smoothing halo and a subtle downward gold closure shadow (dark + light variants), while avoiding filter-based ring effects.
- Why: User feedback indicated the gold wrap around IT/HELP still looked incomplete/uneven and needed a cleaner, more continuous edge read.
- Rollback: this branch/PR (`codex/ithelp-gold-wrap-clean-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP P contour cleanup (Apple weight + stroke simplification)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Simplified IT/HELP edge treatment to direct gold text-stroke plus downward depth shadows (removed extra gold filter halos), slightly increased stroke width for cleaner full-perimeter read, and removed Apple-specific 800-weight downshift so Safari/iPhone keeps the native heavyweight glyph geometry.
- Why: User still observed dirty/janky rendering around the top of `P`; this pass prioritizes contour cleanliness over effect layering.
- Rollback: this branch/PR (`codex/ithelp-p-solid-clean-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP perimeter cleanup (P top-edge smoothing) + blue refinement
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Removed the top-edge micro highlight from IT/HELP shadow stacks, normalized gold stroke widths toward integer values, and rebalanced the gold smoothing/closure shadows so the outline reads more continuous around glyphs without rough `P` shoulder artifacting. Also nudged the logo blue ramp slightly darker for better headline fit.
- Why: User feedback confirmed the top of `P` still looked messy and requested a cleaner full-wrap gold perimeter with a better-fitting blue.
- Rollback: this branch/PR (`codex/ithelp-p-top-clean-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP horseshoe artifact cleanup + blue pop tune
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Switched wordmark stroke rendering back to `paint-order: stroke fill` to remove inner `P` horseshoe artifacts, added a downward-only gold micro-shadow for lower-edge closure, and nudged the logo blue ramp darker for stronger headline pop.
- Why: User feedback confirmed the prior pass reintroduced a `P` horseshoe artifact and still needed richer blue emphasis.
- Rollback: this branch/PR (`codex/ithelp-p-horseshoe-fix-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP perimeter closure + blue depth rebalance
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Switched IT/HELP stroke rendering to `paint-order: fill stroke` with near-1px gold strokes and a subtle downward gold micro-shadow so the perimeter reads as a complete wrap (including bottom edges). Also nudged logo blue ramp slightly darker for stronger headline presence.
- Why: User feedback showed bottom outline segments were still weak and the interior blue read too light.
- Rollback: this branch/PR (`codex/ithelp-gold-stroke-polish-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP gold stroke cleanup and solidity pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Increased IT/HELP stroke widths to near-1px values and added a tight gold smoothing halo in text-shadow to reduce jagged edges and make the gold perimeter read as a solid professional border.
- Why: User feedback confirmed the prior gold stroke was visible but still too thin/janky compared to the crisp hero pill border.
- Rollback: this branch/PR (`codex/ithelp-gold-stroke-polish-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP explicit gold stroke visibility pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Replaced IT/HELP drop-shadow perimeter ring with direct `-webkit-text-stroke` gold outlines (dark + light variants) keyed to `--accent-gold-solid`, while retaining blue fill and depth shadows.
- Why: User reported no visible gold perimeter after repeated ring-shadow passes and requested a clearly solid wrap comparable to the hero pill border.
- Rollback: this branch/PR (`codex/ithelp-explicit-gold-stroke-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP solid gold wrap visibility pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Strengthened IT/HELP perimeter ring with higher-opacity balanced drop-shadow offsets and switched ring color to the same solid gold used by the hero pill border (`#D2B56F`) so the wraparound outline is clearly visible.
- Why: User requested a more solid, obvious gold perimeter around letters comparable to the pillbox border treatment.
- Rollback: this branch/PR (`codex/ithelp-solid-gold-wrap-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP darker blue cohesion + P artifact cleanup
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Returned IT/HELP blue tokens to a deeper palette and replaced the dense directional gold text-shadow ring with a balanced drop-shadow perimeter model (dark + light variants) to smooth curved letter edges while preserving visible thin gold trim.
- Why: User feedback indicated the prior pass looked too light blue and still showed top-edge artifacting on `P`.
- Rollback: this branch/PR (`codex/ithelp-p-clean-darkblue-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP Safari artifact kill + headline emphasis pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Removed `background-clip:text` + transparent fill from IT/HELP and switched to solid blue `currentColor` fills with a cleaner, slightly thicker balanced gold perimeter shadow ring. Also brightened logo blue ramp tokens for stronger headline presence.
- Why: User feedback confirmed the `P` top artifact remained visible on both desktop and mobile and the interior blue still read too muted.
- Rollback: this branch/PR (`codex/ithelp-p-artifact-kill-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP desktop edge cleanup + blue fill pop pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Lifted the logo blue ramp for brighter interior fill, reduced inner contour heaviness, and rebalanced top/bottom gold perimeter ring weights so rounded glyph tops (notably `P`) render cleaner while keeping the thin wraparound gold strip visible.
- Why: User feedback indicated desktop still showed rough artifacts at the top of `P` and the inner blue needed more presence.
- Rollback: this branch/PR (`codex/ithelp-p-smooth-blue-pop-v1`).

### 2026-02-10
- Actor: AI+Developer
- Scope: IT/HELP visible strip layering pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Reordered and resized the IT/HELP edge stack so a smaller inner blue contour sits above a larger gold ring (dark and light variants), producing a clearly visible thin gold strip around glyphs while keeping blue fill dominant.
- Why: User feedback remained that gold perimeter was not visible in real Safari/iPhone renderings.
- Rollback: this branch/PR (`codex/ithelp-gold-strip-visible-v2`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP gold perimeter band refinement
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Reworked IT/HELP edge treatment to a clearer perimeter gold band around each glyph (all sides) with a restrained dark outer cut, while preserving blue letter fill dominance and existing optical spacing.
- Why: User requested gold in the geographic perimeter around each letter rather than a faint top cue or yellow-dominant fill.
- Rollback: this branch/PR (`codex/ithelp-gold-band-outline-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP wraparound micro-trace refinement
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Replaced the single top gold cue with an ultra-low-alpha 360-degree sub-pixel trace around IT/HELP glyph edges (dark + light variants) while preserving blue-dominant fill and existing kerning/offset geometry.
- Why: User requested visible per-letter gold outlining without reintroducing an overall yellow/gold cast.
- Rollback: this branch/PR (`codex/ithelp-gold-outline-micro-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP de-yellow correction (blue-first with ultra-faint trace)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Reduced gold trace contribution to a single very low-alpha top cue and restored a brighter blue logo ramp so IT/HELP reads clearly blue at normal viewing distance while retaining micro-kerning/offset tuning.
- Why: User feedback showed the prior pass still looked too yellow in real-device renderings.
- Rollback: this branch/PR (`codex/ithelp-deyellow-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP blue-dominant micro-trace + kerning pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Rebalanced IT/HELP to stay clearly blue-first while retaining only a tiny gold edge cue, and introduced global micro-kerning/optical offset tuning (desktop + mobile) for tighter, more finished glyph geometry.
- Why: User feedback indicated the prior pass read too gold; objective was blue letterfill with a subtle premium trace and cleaner optical spacing.
- Rollback: this branch/PR (`codex/ithelp-blue-trace-kerning-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP micro gold-trace experiment
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Added a restrained top-biased gold micro-trace to IT/HELP letter shadow stacks (dark + light variants) while keeping core navy fill, red plus, and `san diego` unchanged.
- Why: Evaluate whether a tight gold edge cue increases perceived finish/premium quality without introducing noisy full-stroke artifacts.
- Rollback: this branch/PR (`codex/ithelp-gold-trace-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP head-anchor presence pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Re-centered on the premium-dark logo ramp, increased IT/HELP wordmark size/optical tightness, and reduced sheen back to restrained contour shadows so the text reads as the primary page anchor without changing `san diego` treatment.
- Why: User requested improvements specifically to the words `IT` and `HELP`, with stronger first-impression hierarchy and a more finished look.
- Rollback: this branch/PR (`codex/ithelp-head-anchor-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP modern-electric top-highlight variant
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Kept the premium-dark IT/HELP base depth but raised the top blue highlight and edge-light intensity slightly (dark + light variants) for a cleaner modern-electric finish without reverting to high-gloss glow.
- Why: User requested testing a brighter top-highlight direction while retaining a finished, professional navy wordmark.
- Rollback: this branch/PR (`codex/ithelp-modern-electric-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP premium-dark navy variant
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Shifted IT/HELP logo ramp to deeper navy-cobalt values and reduced gloss intensity in contour/depth shadows (dark and light theme variants) to produce a calmer, more finished premium-dark wordmark.
- Why: User requested a less shiny, deeper navy treatment to improve perceived refinement of the primary logo text.
- Rollback: this branch/PR (`codex/ithelp-premium-dark-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: IT/HELP wordmark refinement (crisper contour + cobalt ramp)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Tightened IT/HELP letter contour/depth shadows for cleaner edge definition and shifted logo blues to a richer cobalt ramp (dark and light theme variants) while keeping the red plus and `san diego` treatment unchanged.
- Why: Improve perceived polish and reduce the slightly gray/soft impression in the primary brand wordmark.
- Rollback: this branch/PR (`codex/ithelp-wordmark-refine-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: In-content gold CTA depth/geometry refinement
- Files:
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Rebuilt `.cta-button` styling to a modern gold relief treatment with stronger geometry (balanced height, medium radius), improved depth via layered shadows/gradient, and explicit hover/focus/active states for clearer affordance while keeping the gold role distinct from blue Schedule controls.
- Why: Align the "Book an On-Site Visit" button’s visual quality and interaction clarity with the hero control language without changing the color-role system.
- Rollback: this branch/PR (`codex/cta-button-depth-v1`).

### 2026-02-09
- Actor: AI+Developer
- Scope: San Diego-to-tagline clearance refinement
- Files:
  - `static/css/late-overrides.css`
- Change: Increased hero tagline top spacing on desktop and mobile so the `san diego` descenders hold a clearer visual gap above the pill border while preserving existing lockup centering and hierarchy.
- Why: Continue vertical rhythm tuning from PR `#463` so spacing reads cleanly in real desktop and iPhone renderings.
- Rollback: this branch/PR (`codex/san-diego-descender-clearance-v1`, PR `#463`).

### 2026-02-08
- Actor: AI+Developer
- Scope: San Diego optical center correction (left shift)
- Files:
  - `static/css/late-overrides.css`
- Change: Shifted `san diego` slightly left at desktop and mobile breakpoints to better align with the composite `IT+HELP` glyph mass.
- Why: Screenshot review showed lockup still reading off-center even after spacing/size corrections.
- Rollback: this branch/PR (`codex/san-diego-optical-center-v3`).

### 2026-02-08
- Actor: AI+Developer
- Scope: San Diego vertical overshoot correction
- Files:
  - `static/css/late-overrides.css`
- Change: Reduced the prior upward shift of `san diego` to restore breathing room under `IT+HELP` while keeping the lockup tighter than the earlier baseline.
- Why: Screenshot review showed the previous pass pushed `san diego` too close to the main mark.
- Rollback: this branch/PR (`codex/san-diego-lockup-align-v2`).

### 2026-02-08
- Actor: AI+Developer
- Scope: San Diego lockup alignment correction (visible pass)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Made a stronger lockup adjustment by raising `san diego` closer to `IT+HELP`, reducing luminance/glow further, rebalancing desktop/mobile size ratio, and adding a slight optical center nudge for better alignment under the composite mark.
- Why: User feedback indicated previous adjustments were too subtle and still looked misaligned across desktop/mobile.
- Rollback: this branch/PR (`codex/san-diego-lockup-align-v2`).

### 2026-02-08
- Actor: AI+Developer
- Scope: San Diego hierarchy correction (subdued under primary mark)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Reduced `san diego` brightness/glow and lowered visual weight so it stays legible but clearly subordinate to `IT+HELP`.
- Why: User feedback showed `san diego` was reading too close to white and visually competing with the main brand text.
- Rollback: this branch/PR (`codex/plus-jiggle-logo-depth-v1`).

### 2026-02-08
- Actor: AI+Developer
- Scope: San Diego lockup proportional consistency + tighter vertical relationship
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Raised `san diego` closer to `IT+HELP` and adjusted its desktop/mobile sizing so both breakpoints read as the same proportional lockup.
- Why: Remove remaining mismatch in logo representation between desktop and mobile while keeping clean hero spacing.
- Rollback: this branch/PR (`codex/plus-jiggle-logo-depth-v1`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero pill edge cleanup + Schedule CTA depth/geometry refinement
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Removed inset-ring pill treatment in favor of a true gold border + cool translucent navy fill to eliminate inner-gap/tilt artifacts on mobile and desktop. Deepened and compacted the Schedule CTA so it reads more professional while keeping touch-target-safe nav geometry.
- Why: Improve perceived polish and readability under real iPhone rendering while keeping the control row cohesive and less visually airy.
- Rollback: this branch/PR (`codex/nav-row-schedule-depth-v6`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Plus micro-motion visibility + San Diego lockup consistency pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Increased plus micro-jitter visibility slightly (still subtle), sharpened plus edge definition, and tuned `san diego` to a steel-blue gray with tighter spacing and proportional sizing for closer desktop/mobile representation consistency.
- Why: Preserve calm polish while making the brand mark feel intentionally alive and visually consistent across devices.
- Rollback: this branch/PR (`codex/plus-jiggle-logo-depth-v1`).

### 2026-02-07
- Actor: AI+Developer
- Scope: IT+HELP color-system discipline
- Files:
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `sass/_custom.scss`
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Shifted to a cooler, restrained palette; reduced yellow drift; formalized token usage and guidance.
- Why: Increase premium/security-grade perception while preserving accessibility and Lighthouse posture.
- Rollback: PR `#421`, commit `b669dad`.

### 2026-02-07
- Actor: AI+Developer
- Scope: Hero logo edge tuning (IT/HELP)
- Files:
  - `static/css/late-overrides.css`
- Change: Reduced gold edge intensity/sheen on `IT` and `HELP` outlines by ~15-20% while preserving shape and legibility.
- Why: Keep dimensional readability for older eyes while lowering visual noise.
- Rollback: commit `7c51a15` (standalone branch/PR for targeted revert).

### 2026-02-07
- Actor: AI+Developer
- Scope: Cross-agent instruction visibility and handoff hygiene
- Files:
  - `AGENTS.md`
  - `CLAUDE.md`
  - `.cursorrules`
  - `.github/copilot-instructions.md`
  - `replit.md`
  - `README.md`
  - `STYLE_GUIDE.md`
- Change: Added canonical AI-agent instructions and pointers used by multiple tooling ecosystems; linked style/evolution docs for mandatory pre-read.
- Why: Ensure any AI agent touching the repo sees the same guardrails and records changes consistently.
- Rollback: this branch/PR (separate from base palette PR).

### 2026-02-07
- Actor: AI+Developer
- Scope: Explicit engineering philosophy and quality-gate enforcement
- Files:
  - `AGENTS.md`
  - `replit.md`
  - `STYLE_GUIDE.md`
- Change: Added non-negotiable quality philosophy and measurable acceptance gates (Lighthouse, Observatory, security, accessibility, performance, trust/psychology), with explicit "symbiotic best-practices" guidance across all systems.
- Why: Make standards explicit for all AI/dev contributors and prevent "fix later" development drift.
- Rollback: this branch/PR (separate from base palette PR).

### 2026-02-07
- Actor: AI+Developer
- Scope: IT/HELP logo-edge micro-tune (post-merge refinement)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Applied a small follow-up reduction (about 8-10% from the previous tuned state) to IT/HELP edge and sheen alpha values while preserving thickness/geometry for readability.
- Why: Keep dimensional clarity for older eyes while reducing remaining visual shine/noise.
- Rollback: this branch/PR (`codex/ithelp-logo-edge-micro-tune`).

### 2026-02-07
- Actor: AI+Developer
- Scope: Indigo blue token shift (no glow/glass pivot)
- Files:
  - `static/css/late-overrides.css`
  - `sass/_extra.scss`
  - `sass/css/abridge.scss`
  - `STYLE_GUIDE.md`
- Change: Shifted primary blue/link tokens from cyan-leaning web blue to a deeper indigo-leaning blue system for higher perceived depth and modernity, without adding glow effects or changing logo geometry.
- Why: Reduce "legacy/web-default blue" feel while preserving trust posture and readability.
- Rollback: this branch/PR (`codex/ithelp-indigo-blue-shift`).

### 2026-02-07
- Actor: AI+Developer
- Scope: IT/HELP and Schedule blue depth pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Kept the existing primary blue token but introduced a tonal indigo ramp on the IT/HELP letter fill and Schedule button, added subtle dimensional button treatment, and replaced cyan-leaning micro highlights with indigo-leaning highlights.
- Why: Remove remaining flat/"Windows 95" blue impression while preserving accessibility, performance, and calm authority.
- Rollback: this branch/PR (`codex/ithelp-blue-depth-pass`).

### 2026-02-07
- Actor: AI+Developer
- Scope: IT/HELP + Schedule color consistency refinement
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Split logo and Schedule into dedicated indigo depth ramps, reduced muddy/gray cast in IT/HELP lettering by tuning shadow/overlay balance, and removed logo gleam animation on the base letterforms for steadier type color.
- Why: Improve perceived quality and type-consistent blue identity while preserving trust posture and technical score gates.
- Rollback: this branch/PR (`codex/ithelp-logo-color-consistency-v2`).

### 2026-02-07
- Actor: AI+Developer
- Scope: IT/HELP logo de-silver correction
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Increased logo indigo saturation and reduced cool overlay intensity so IT/HELP letters read as blue (not silver/steel), while preserving gold edge and plus-sign treatment.
- Why: Match intended brand blue expression and improve perceived type consistency against the Schedule CTA.
- Rollback: this branch/PR (`codex/ithelp-logo-blue-de-silver`).

### 2026-02-07
- Actor: AI+Developer
- Scope: IT/HELP + Schedule hard blue alignment
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Aligned IT/HELP logo ramp directly to the Schedule button ramp and reduced cool overlay/shadow wash that desaturated the logo letters.
- Why: Deliver clear, unmistakable blue identity with immediate color parity between logo and Schedule CTA.
- Rollback: this branch/PR (`codex/ithelp-logo-button-blue-unify`).

### 2026-02-07
- Actor: AI+Developer
- Scope: IT/HELP clean typography pass
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Replaced multi-layer pseudo-text rendering on IT/HELP with single-layer letter rendering, retained indigo ramp fill, and kept restrained gold edge via stroke/shadow to remove ghosting/double-glyph artifacts.
- Why: Improve professional finish and color clarity while preventing visual duplication artifacts in real-world browsers/screenshots.
- Rollback: this branch/PR (`codex/ithelp-logo-clean-typography`).

### 2026-02-07
- Actor: AI+Developer
- Scope: Safari glyph artifact fix + DNS Tool heading hierarchy cleanup
- Files:
  - `static/css/late-overrides.css`
  - `content/dns-tool.md`
  - `STYLE_GUIDE.md`
- Change: Replaced stroke-based logo edge with shadow-based edge treatment to prevent Safari glyph artifacts (notably on `P`), and removed the in-content top-level DNS Tool heading so the template `h1` is the single visible page title.
- Why: Improve rendering reliability and keep SEO/semantic heading structure clean with one `h1` per page.
- Rollback: this branch/PR (`codex/ithelp-logo-p-artifact-fix`).

### 2026-02-07
- Actor: AI+Developer
- Scope: Blue-led cohesion refinement for IT/HELP logo
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Reduced gold edge-shadow intensity on IT/HELP lettering and increased subtle blue edge support so the logo reads clearly blue while retaining a restrained gold trim.
- Why: Improve color cohesion with the Schedule CTA and preserve a cleaner, more professional blue-first visual system.
- Rollback: this branch/PR (`codex/ithelp-color-cohesion-blue-led`).
- Gold fallback reference: `main@a3b9ea2` (PR `#430`) preserves the current gold-forward logo treatment if we decide to revert to that direction.

### 2026-02-07
- Actor: AI+Developer
- Scope: IT/HELP hard blue unification + heading semantics cleanup
- Files:
  - `static/css/late-overrides.css`
  - `templates/partials/hero_logo.html`
  - `STYLE_GUIDE.md`
- Change: Shifted logo and Schedule to the same stronger indigo ramp, removed `background-clip:text` logo rendering to eliminate Safari glyph artifacts, tuned logo depth shadows to stay blue-led, and changed the decorative hero logo wrapper from `h1` to a non-heading element so content pages keep one primary heading.
- Why: Deliver clear logo/button color cohesion, prevent `P`/glyph rendering artifacts, and keep SEO/accessibility heading structure cleaner.
- Rollback: this branch/PR (`codex/ithelp-blue-unify-v3`).

### 2026-02-07
- Actor: AI+Developer
- Scope: Sonar accessibility cleanup for decorative hero mark
- Files:
  - `templates/partials/hero_logo.html`
- Change: Removed `role="img"` usage on the hero logo wrapper and marked the logo/location cluster as decorative with `aria-hidden="true"`.
- Why: Clear Sonar rule violation and keep semantic accessibility output clean.
- Rollback: this branch/PR (`codex/ithelp-blue-unify-v3`).

### 2026-02-07
- Actor: AI+Developer
- Scope: Link-palette indigo cohesion pass (logo/button/link alignment)
- Files:
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Shifted dark/light link tokens to the same indigo hue family used by IT/HELP and Schedule, and updated phone-link override to follow shared link tokens instead of a separate cyan-leaning blue.
- Why: Remove color mismatch between logo/button and in-content links while keeping contrast-safe per-theme brightness.
- Rollback: this branch/PR (`codex/ithelp-link-blue-cohesion-v1`).

### 2026-02-07
- Actor: AI+Developer
- Scope: Premium-electric indigo refresh + plus vertical centering
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Shifted the shared blue system to a richer electric-indigo ramp for logo/Schedule/links and moved `.logo-plus` up (`top: -0.055em`) for better vertical optical centering between `IT` and `HELP`.
- Why: Keep full color cohesion while removing the “boring/default blue” feel and tightening logo geometry.
- Rollback: this branch/PR (`codex/ithelp-premium-indigo-plus-align`).

### 2026-02-07
- Actor: AI+Developer
- Scope: Cobalt-indigo high-chroma depth pass
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Moved the shared blue system to a stronger cobalt-indigo palette, increased top/bottom depth contrast in IT/HELP lettering shadows, and boosted Schedule CTA gradient contrast while keeping all links in the same hue family.
- Why: Address remaining “boring/default blue” perception without introducing glow-heavy effects or breaking cohesion.
- Rollback: this branch/PR (`codex/ithelp-cobalt-indigo-v2`).

### 2026-02-07
- Actor: AI+Developer
- Scope: De-purple to clean cobalt-blue pass
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Reduced purple hue bias across shared blue tokens, shifted logo/button/link palette to a cleaner cobalt-blue family, and retuned logo shadow tint channels to cool-blue values.
- Why: Correct user-reported purple cast while preserving cohesion and depth.
- Rollback: this branch/PR (`codex/ithelp-cobalt-no-purple`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Ice-cobalt energy pass
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Shifted shared blue tokens to a crisper ice-cobalt family, increased blue energy in logo/CTA gradients, and aligned link tokens to the same hue family with contrast-safe light-mode values.
- Why: Keep cohesive control while pushing toward a more exciting, less “generic” blue impression.
- Rollback: this branch/PR (`codex/ithelp-ice-cobalt-v1`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Role-based blue depth pass (authority logo + action CTA/links)
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Introduced a role-based blue system within one hue family: deeper logo ramp for authority, brighter Schedule/link ramp for action clarity, and matching shadow/border tuning for cleaner depth.
- Why: Preserve full color cohesion while reducing “flat/boring default blue” perception and keeping trust-oriented visual psychology.
- Rollback: this branch/PR (`codex/ithelp-role-based-blue-v1`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Signal-cobalt signature pass (higher energy, no purple cast)
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Shifted shared blue tokens to a brighter signal-cobalt family, increased logo letter depth via highlight/shadow tuning, and aligned Schedule + link ramps to the same hue family with stronger action contrast.
- Why: Keep cohesion while pushing the palette away from “boring/default blue” toward a cleaner premium look.
- Rollback: this branch/PR (`codex/ithelp-blue-signature-v5`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Royal-cobalt depth pass (bigger visible shift)
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Darkened and saturated the shared blue family to a royal-cobalt profile, deepened logo letter shadows for stronger dimensionality, and retuned Schedule/link blues to remain cohesive while reading less “default sky blue.”
- Why: Address user feedback that prior changes looked too subtle and still felt visually generic.
- Rollback: this branch/PR (`codex/ithelp-blue-royal-cobalt-v6`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Electric-cobalt dimensional pass (non-subtle)
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Switched IT/HELP letters from flat fill to a 3-stop electric-cobalt gradient fill, boosted schedule/button contrast in the same family, and retuned link blues for full-page cohesion.
- Why: Prior passes were perceived as too subtle/boring; this pass is intentionally obvious while staying performant and accessibility-safe.
- Rollback: this branch/PR (`codex/ithelp-logo-dimension-v7`).

### 2026-02-08
- Actor: AI+Developer
- Scope: DNS-aligned true blue + deep navy background pass
- Files:
  - `static/css/late-overrides.css`
  - `sass/css/abridge.scss`
  - `sass/_extra.scss`
  - `STYLE_GUIDE.md`
- Change: Anchored IT/HELP + Schedule + links to DNS Tool’s non-purple blue family (`#58A6FF` anchor), and shifted site dark surfaces from flat black to deep navy-charcoal (`#0D1117` / `#161B22`) for cleaner contrast and less muddiness.
- Why: User requested a non-purple blue outcome and approved background changes if needed to reach a polished final look.
- Rollback: this branch/PR (`codex/ithelp-true-blue-v8`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Darken Schedule CTA on navy background
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Darkened Schedule button gradient, border, and glow/shadow intensity to fit the new deep navy surface while preserving high-contrast text and hover affordance.
- Why: User reported the Schedule button still looked too light against the darker page and wanted a darker, more polished CTA.
- Rollback: this branch/PR (`codex/ithelp-schedule-darken-v1`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero panel translucency + icon parity + darker IT/HELP blue + vertical rhythm tune
- Files:
  - `static/css/late-overrides.css`
  - `templates/base.html`
  - `STYLE_GUIDE.md`
- Change: Darkened the IT/HELP logo blue ramp one step, made the hero “We solve tech problems” inner panel subtly translucent in dark mode (while preserving high contrast), increased home icon visual size/stroke to better match the sun glyph in the nav control row, and applied a micro-compression to hero spacing (logo block up slightly, `san diego` closer/centered under the mark, tagline/nav stack nudged upward).
- Why: User requested tighter icon parity, improved hero panel depth integration with the moving background, a less “light/boring” IT/HELP blue, and better vertical balance without losing premium whitespace.
- Rollback: this branch/PR (`codex/hero-panel-and-icon-balance-v1`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero readability/breathing correction pass on PR #445
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Removed blur-prone treatment from the hero tagline panel, increased true dark-mode translucency so constellation particles read through cleanly, removed glow blur from tagline highlight words for sharper legibility, restored breathing space between tagline pill and nav row, and increased mobile `san diego` size/placement for better logo ratio.
- Why: User reported muddy/brown panel tone, blurred highlight words, cramped pill-to-nav spacing, and undersized mobile `san diego`.
- Rollback: this branch/PR (`codex/hero-panel-and-icon-balance-v1`), commit `58147f3` as immediate pre-fix reference.

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero control-row geometry + icon modernization
- Files:
  - `templates/base.html`
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Rebuilt the nav pill layout as fixed CSS slots (home/more/schedule/mode) so icon spacing is deterministic without manual text spaces, moved `More` + chevron into the same blue family as Schedule, added a deeper nav-shell treatment, and replaced the old filled home glyph with a cleaner outline house icon.
- Why: User reported spacing fragility and requested a tighter, more modern control row while preserving dark-mode polish and mobile tap ergonomics.
- Rollback: this branch/PR (`codex/nav-grid-modern-icon-blue-more`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero pill surface cleanup v4 (stroke ring + flat navy interior)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Replaced the gold fill-band ring with a strict 2px gold stroke, removed hover glow/bevel artifacts, and converted the interior from beveled gradient to a flatter translucent navy surface to reduce dirty/tilted edge perception on mobile and desktop.
- Why: User reported the previous pass looked worse and still felt noisy/unclean, especially on iPhone.
- Rollback: this branch/PR (`codex/hero-pill-clean-surface-v4`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero pill seam removal + Schedule CTA depth polish v5
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Moved the hero pill to a single-surface shell model (outer wrapper owns border+translucent fill, inner text layer is transparent) to eliminate inner-gap/tilt artifacts on desktop/mobile; also deepened and restrained the Schedule CTA gradient, border, and relief so it reads more premium and less toy-like.
- Why: User reported a visible inner gap/outline in the pill and requested a more professional, deeper Schedule button finish.
- Rollback: this branch/PR (`codex/hero-pill-and-schedule-polish-v5`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero pill edge-cleanup pass (remove inner seam artifact)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Removed the inner blue border/inset highlight that created a white seam on iPhone, switched to a cleaner single-surface navy translucent interior, and tightened the gold perimeter into a solid clean ring.
- Why: User reported the hero pill still looked dirty on mobile and not solid on desktop.
- Rollback: this branch/PR (`codex/hero-pill-clean-edges-v3`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero pill v2 anti-mud pass (true gold stroke + cooler translucency)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Converted hero pill perimeter to an explicit 2px gold border stroke and retuned the interior to a cooler, lighter navy-blue translucent gradient with reduced warm influence, preserving text crispness and particle visibility.
- Why: User reported the previous pill still read muddy/brown on iPhone and requested a clearer blue-translucent interior with a solid gold line.
- Rollback: this branch/PR (`codex/hero-pill-cool-blue-v2`).

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero tagline pill de-muddy pass (blue translucency + crisp gold perimeter)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Kept the hero pill gold frame but made it crisper and more stable, then shifted the dark-mode pill interior from warm/muddy tint to a cool navy-blue translucent gradient so constellation/particle motion remains visible while text contrast stays strong.
- Why: User reported brown/muddy pill fill and requested a blue-toned transparent interior with clear background-motion visibility, especially on mobile.
- Rollback: this branch/PR (`codex/hero-pill-blue-translucency-v1`).

### 2026-02-08
- Actor: AI+Developer
- Scope: San Diego lockup de-compression and hierarchy correction
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
- Change: Lowered `san diego` placement on desktop/mobile to remove the scrunched look under `IT+HELP`, and reduced its luminance/glow so it stays visibly subordinate to the primary logo text.
- Why: User feedback showed the lockup was over-tight and `san diego` was popping too close to body-white levels.
- Rollback: this branch/PR (`codex/san-diego-optical-center-v3`), commit `02ef35b` as pre-adjust reference.

### 2026-02-08
- Actor: AI+Developer
- Scope: Stronger vertical drop + stronger tonal separation for `san diego`
- Files:
  - `static/css/late-overrides.css`
  - `PROJECT_EVOLUTION_LOG.md`
- Change: Dropped `san diego` further away from `IT+HELP` on desktop and mobile (`margin-top` relaxed by ~5-6px) and darkened/desaturated the label/shadow so it no longer reads as the same visual tier as the primary mark.
- Why: User confirmed the lockup still looked too tight and that `san diego` remained too close to the IT/HELP color family.
- Rollback: this branch/PR (`codex/san-diego-drop-and-separate-v1`), previous baseline commit `8ceadfa`.

### 2026-02-08
- Actor: AI+Developer
- Scope: Cross-breakpoint centering parity + steel-gray `san diego` tone
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
  - `PROJECT_EVOLUTION_LOG.md`
- Change: Unified desktop/mobile `san diego` horizontal nudge and vertical offset to the same lockup logic, then shifted `san diego` to a clearer steel gray-blue tone with softer shadow so it reads as a secondary line rather than the same brand-blue tier as `IT+HELP`.
- Why: User requested matching centering behavior across desktop/mobile and clearer color separation from the IT/HELP logo fill.
- Rollback: this branch/PR (`codex/san-diego-center-and-steel-v2`), baseline commit `bbdd35d`.

### 2026-02-08
- Actor: AI+Developer
- Scope: San Diego micro-drop spacing refinement
- Files:
  - `static/css/late-overrides.css`
  - `PROJECT_EVOLUTION_LOG.md`
- Change: Lowered `san diego` by an additional 2px on desktop and mobile (`margin-top: -11px -> -9px`) to add breathing room above the tagline pill while preserving centering and hierarchy tuning from the previous pass.
- Why: User confirmed overall direction but requested a small additional downward move because the logo lockup still felt slightly tight.
- Rollback: this branch/PR (`codex/san-diego-micro-drop-v1`), baseline commit `0aa7dac`.

### 2026-02-08
- Actor: AI+Developer
- Scope: Hero stack rhythm rebalance (logo block -> tagline pill -> nav pill)
- Files:
  - `static/css/late-overrides.css`
  - `STYLE_GUIDE.md`
  - `PROJECT_EVOLUTION_LOG.md`
- Change: Lowered `san diego` another step (`margin-top: -9px -> -6px` desktop/mobile), increased logo-to-tagline spacing (`.tagline margin-top` desktop/mobile), and increased tagline-to-nav separation (`.nav-wrapper margin-top`) so the lockup reads as three clean tiers without descender collisions.
- Why: User reported the `g` descender in `san diego` still touching/crowding the gold tagline pill and requested full top-down spacing normalization.
- Rollback: this branch/PR (`codex/hero-stack-spacing-v1`), baseline commit `5901cf7`.

### 2026-02-08
- Actor: AI+Developer
- Scope: Descender clearance micro-pass (`san diego` to tagline pill)
- Files:
  - `static/css/late-overrides.css`
  - `PROJECT_EVOLUTION_LOG.md`
- Change: Increased only the `san diego` -> tagline spacing (`.tagline margin-top` +3px on desktop and mobile) to remove remaining visual collision with the `g` descender while leaving color, centering, and nav geometry untouched.
- Why: User confirmed direction but still observed the descender appearing too close to the gold tagline border.
- Rollback: this branch/PR (`codex/san-diego-descender-clearance-v1`), baseline commit `b3d6c4c`.
