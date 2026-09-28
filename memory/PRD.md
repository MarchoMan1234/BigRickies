# Big Rickie's Pressure Washing & External Cleaning — PRD

## Original problem statement
Professional, modern, high-converting website for a local Australian exterior cleaning business in Bendigo, VIC. Goal: generate phone calls and free quote enquiries. Awwwards-level "bold tradie premium" design (dark navy #0A0F1D; accent ORIGINALLY orange, CHANGED Sept 2026 to logo blue #1B72D9 + cyan #6BBCFD — Tailwind token `brand`/`brand-light`), framer-motion scroll reveals/micro-interactions, Lenis smooth scrolling, kinetic masked-line hero with parallax/3D moment, editorial marquee, numbered manifesto chapters, clipped photo frames.

## User choices
- Visual style: Bold tradie premium (dark navy/charcoal + orange/yellow)
- Quote form saves to DB; email notifications SKIPPED for now (Resend can be added later)
- Admin passcode: `rickiespressurewashing2026`
- Business: Flora Hill, Bendigo VIC 3550 · 0451 463 990 · 5.0 Google (6 reviews)

## Architecture
- Frontend: React 19 + Tailwind + framer-motion 11 + lenis 1.3 + sonner. `src/pages/Home.jsx`, `src/pages/Admin.jsx`, components in `src/components/`, content in `src/data/site.js`, API client `src/lib/api.js`, scroll helper `src/lib/scroll.js` (uses `window.__lenis`).
- Backend: FastAPI `backend/server.py`, MongoDB collection `quotes`. `ADMIN_PASSCODE` in backend/.env.
- Endpoints: `POST /api/quotes`, `POST /api/admin/login`, `GET /api/admin/quotes?status=`, `PATCH /api/admin/quotes/{id}/status`, `DELETE /api/admin/quotes/{id}` (admin routes require header `X-Admin-Passcode`).
- Quote schema: id (uuid), name, phone, email?, suburb, service, property_type, message?, status (new|contacted|scheduled|completed|closed), created_at.

## Implemented (Sept 2026 — session 2)
- Kinetic hero (masked line reveal, parallax bg, mouse-tilt 3D clipped photo frame, floating cards), rating pill, tel CTAs
- Real photos (Sept 2026): hero bg = driveway surface-cleaner shot, hero frame = Rickie in branded shirt, manifesto = blue trailer rig. All stock imagery removed; no gallery grid (all 3 photos consumed by existing slots).
- Brand logo (Sept 2026): real Big Rickie's shield logo at /public/logo.jpg used in navbar, footer, admin header + login, favicon (mix-blend-screen hides black JPEG bg).
- Admin Photo Upload (Sept 2026): /admin 'Website photos' tab — shows all live photos (6 built-in 'Original' + uploaded), remove any (built-ins hidden via gallery_settings.hidden_builtins, restorable; uploads soft-deleted), Add photo with client-side compression → Emergent Object Storage (backend/storage.py, EMERGENT_LLM_KEY in .env). Endpoints: GET /api/gallery, GET /api/gallery/hidden-builtins, GET /api/gallery/{id}/image, POST/PATCH/DELETE /api/admin/gallery[/{id}], POST/DELETE /api/admin/gallery/builtin/{id}/hide. Tested iteration_2 — all pass.
- Google review QR (Sept 2026): decoded user QR → https://g.page/r/CTXzJezn1bGfEBM/review (BUSINESS.reviewUrl). Regenerated crisp QR at /public/google-review-qr.png; hero QR card + rating pill REMOVED at user request (hero has no rating/QR now); Reviews section has gold "Leave a review" button.
- Code-review fixes (Sept 2026): Navbar split into NavLogo/SoundToggle/PhoneLink/MobileMenu; QuoteForm split into SuccessPanel/QuoteFields; AdminGallery logic → useAdminGallery hook; admin passcode now memory-only (no sessionStorage → refresh requires re-login); stable list keys; hook deps fixed (IntroSplash/WaterSplash); sound.js logs warning. Regression iteration_4 all pass, zero console warnings. Note: `is not None` in server.py is idiomatic Python (linter false positive) — left as is. framer-motion inline prop objects left as-is (idiomatic).
- Email alerts (Sept 2026, DONE): every new quote → async email to NOTIFY_EMAIL (rmarcho054@gmail.com) via Emergent managed email proxy (backend/emailer.py, EMERGENT_EMAIL_KEY + EMAIL_FROM_NAME in .env; from address is platform-managed — custom sender BigRickiesPressureWashing@Quotes.com.au is NOT possible, display name "Big Rickie's Pressure Washing" used; Reply-To = customer email). Quote gets notified true/false; admin shows Emailed/Email failed badge. Tested iteration_5.
- Security hardening (Sept 2026, after security audit): constant-time passcode compare (hmac.compare_digest); brute-force lockout 5 fails/IP → 15 min 429 (Mongo `login_attempts`, cleared on success); upload magic-byte validation via Pillow; builtin photo id regex allowlist; security headers middleware (nosniff, DENY, Referrer-Policy, HSTS, no-store on /api/admin/*); CORS credentials disabled for wildcard origins, headers/methods restricted. Tested iteration_3 — 18/18 pass. Remaining recommendation: rotate ADMIN_PASSCODE to a long random secret before going live; pin CORS_ORIGINS to the live domain.
- Banner logo + blue intro (Sept 2026): navbar now uses wide banner logo /public/banner-logo.png (bg made transparent via flood-fill keying script; source banner-logo.jpg). components/motion/IntroSplash.jsx: on load a full-screen logo-blue (#141c5d) overlay shows the big banner logo, which then flies/shrinks into the navbar position while the blue fades ("blends") into the site. INTRO=1.9s constant delays hero animations. Water splash fires after intro.
- Hover spurt (Sept 2026): WaterSplash `mini` mode — small crown of droplets above the logo on mouseenter (throttled 900ms).
- Caption editing (Sept 2026): admin Website photos → pencil on each tile edits title/caption inline. Uploaded → PATCH /api/admin/gallery/{id}; built-ins → PATCH /api/admin/gallery/builtin/{id} stored in gallery_settings.builtin_overrides, public GET /api/gallery/builtin-overrides merged in Gallery.jsx.
- ABN 26 148 964 504 added (BUSINESS.abn) in footer contact list + copyright line. Nav/mobile "Free Quote" buttons now gold (.btn-gold).
- Logo water splash (Sept 2026): components/motion/WaterSplash.jsx — on every page load/refresh AND on the first click, the logo sprouts water: physics-based (gravity arcs) teardrop droplets with highlights — a "crown" burst above the logo + full-screen spray + mist + shockwave rings, portal overlay, fades after ~3.5s. Optional Web-Audio synthesized spray sound (lib/sound.js) plays on first click; mute toggle in navbar (nav-sound-toggle, localStorage rickie_splash_sound). Used on navbar, admin login and admin header logos.
- Theme recolour (Sept 2026): orange → dark blue #1B72D9 (buttons) + cyan #6BBCFD (eyebrows, highlights, icons). Logo enlarged again (nav 104px desktop/88px mobile in 120px bar, footer 192px, admin header 72px, admin login 208px, cyan drop-shadow glow) and converted to transparent PNG /public/logo.png.
- Job Gallery section (Sept 2026): 6 real photos (3 original + driveway half-clean, trailer close-up, surface-cleaning shot) in editorial 3-col grid with lightbox (prev/next/Esc). "Gallery" nav link added. Data in GALLERY array in data/site.js.
- Orange + dark editorial marquees
- Manifesto: numbered chapters 01–03, clipped image, animated stat counters
- 10 service cards (Bin Cleaning added Sept 2026 as wide 10th card) with "Book this service" → scrolls to quote form + pre-selects service
- Before/after sliders REMOVED at user request (Sept 2026)
- Reviews grid (placeholder testimonials — replace with real Google reviews)
- Service area: Google Maps embed (Flora Hill) + searchable suburb chips
- FAQ accordion (7 Qs), Quote form (validation, success state, sonner toasts), Footer, mobile sticky call bar
- /admin: passcode login, list/filter/search leads, change status, delete, logout
- Tested: testing agent iteration_1 — all backend + frontend flows pass

## Backlog
- P1: Resend email notification on new quote (WAITING on user: Resend API key + recipient email)
- P1: Replace placeholder testimonials with real Google reviews (WAITING on user to paste reviews)
- P2: SEO meta/OG tags per section, sitemap, Google Business embed
s/^/- P2: Job gallery — DONE
/
- P2: Admin: notes per lead, CSV export; gallery photo reorder/edit captions in admin
- P2: Quote price estimator (sqm-based rough range)
