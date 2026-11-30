# EDVO — Student opportunity companion

EDVO is an AP-first student opportunity discovery prototype. The account-free flow is:

1. Welcome page explains EDVO and its purpose.
2. First-time students can complete a voice-first conversation: EDVO asks education level, state, class/year, course, interests and an optional gender-specific matching question one at a time. Students can answer by voice or text, or switch to the manual profile form. No phone number, email, OTP, Google sign-in or password is requested.
3. The optional profile captures age, state, district, education level, class/year, Intermediate stream, board, institution type, optional category/EWS/income, language, interests and goals.
4. The opportunity explorer provides category filters, text search, status filtering, saved items and a persistent assistant.
5. Cards show provider, scope, category, evidence status, deadline information and official-source links. The feed defaults to soonest confirmed deadline, with separate A–Z, best-match and open-first sorting plus due-in-7/30-days filters. Details show eligibility, benefits, application guidance and source review date.
6. The assistant accepts typed questions and voice input. Voice controls are present during initial onboarding and in the dashboard. In supported browsers, students can press the microphone, speak, press Stop & send, and hear replies using browser text-to-speech. Each assistant reply also has its own Listen control.
7. Asking for all opportunities returns every matching record from the current local directory; the opportunity feed no longer truncates the visible list to 60 cards.

## Voice-first onboarding (updated)

- Press **Get started** once. EDVO immediately requests microphone permission and starts the first voice capture; allow microphone access in Chrome or Edge.
- If the browser blocks voice capture, press **NO · Start voice conversation** in the onboarding panel. You can always type and press **Send answer** instead.
- The guided intake asks about education level, state, district, class/year, board, stream, course, branch, and optional eligibility details (category, annual family-income band, gender). Optional questions can be skipped.
- At the interests step, say several categories in one answer (for example, “scholarships, internships and hackathons”), or tap multiple category chips and press **Done**.
- Use the language selector before starting/restarting voice capture. Browser speech recognition and speech voices vary by browser, operating system, and installed language support.
- Run on `http://localhost:8000` or HTTPS. Do not open `0.0.0.0` in the browser; it is the server bind address, not the browser URL.


## Run on Windows

1. Extract this ZIP.
2. Open the `EDVO` folder in VS Code.
3. Open Terminal → New Terminal.
4. Run `py app.py` (or `python app.py`).
5. Keep the terminal open and visit **http://localhost:8000**.
6. Choose **Get started** to answer EDVO’s questions one at a time. Use the microphone for voice input, turn on read-aloud if desired, or choose the manual profile form.

Run tests with `py -m unittest discover -s tests -v`.

## Included functionality

- `app.py`: Python HTTP server and JSON API.
- `engine.py`: local opportunity retrieval, topic matching and conservative evidence/status handling.
- `static/index.html`: welcome page, account-free profile onboarding and dashboard.
- `static/style.css`: responsive interface.
- `static/app.js`: account-free onboarding, session profile, opportunity search/filters, saved items, assistant and browser voice controls.
- `data/opportunities.json`: 130 records in the current imported directory.
- `tests/`: existing engine tests.

## Data and product limitations

- The directory contains 130 records, including portal-level entries across scholarships, state schemes, exams, admissions, jobs, internships, apprenticeships, courses and career guidance. It is not a complete live feed of every Indian opportunity. Its strongest state-specific coverage remains Andhra Pradesh; Telangana and other state-specific listings need expansion.
- The imported source records may be historical, partial or missing eligibility fields. The site shows verification labels and does not guarantee eligibility. Check the official notification before applying.
- Records with no grade tags are retained as *potential* matches rather than silently excluded; this does not mean the student qualifies.
- The local assistant is retrieval/keyword-based. It is not yet connected to a generative AI model, and multilingual generated replies are not fully implemented. Voice input uses the browser SpeechRecognition API (best supported in current Chrome/Edge); microphone access requires permission and a secure context such as localhost or HTTPS. Browser speech recognition may rely on the browser vendor’s speech service and may need an internet connection. Voice output uses the browser SpeechSynthesis API and the voices installed in the device/browser. If either browser feature is unavailable, users can type and read replies. No external AI key is required to start the app.
- The profile is held in the browser session only. It is not sent to a third-party authentication service or permanently stored by this prototype. Avoid entering highly sensitive personal information in preview mode.
- The site does not currently send reminders, monitor live deadlines, or verify application windows in real time.
- The current local Python server is for development/demo use, not hardened production hosting.


## Account-free mode

No phone/email/Google registration is used. The student profile stays in browser session storage and is cleared when the session is cleared. Optional category and income fields can be skipped.

## Directory scope

The JSON includes both individual research records and official portal-level directory entries for scholarships, government services, exams, admissions, jobs, internships, apprenticeships, courses and career guidance. A portal-level entry does not mean every opportunity on that portal is open now. Confirm dates and detailed eligibility on the linked official notice.


## Education-level matching and profile fields (28 Nov 2026)
- Opportunity feed now filters by the selected education stage. Records with unknown grade/course scope are not automatically treated as matches.
- Andhra Pradesh and Telangana district fields are dropdowns populated after selecting the state.
- School/Intermediate profiles see board and Intermediate-group fields. Undergraduate/Postgraduate profiles see course, branch/specialization, study year and college type; school board is hidden.
- Eligibility criteria are evaluated where the dataset contains structured rules (including stage, category, income band, institution exclusions and specific scholarship conditions). A potential match is not an approval; the official notice remains authoritative.
- Portal/directory records are labelled separately from specific scholarships, schemes, exams, vacancies or course opportunities.
- Current AP post-matric scheme description and additional 2026-27 AICTE / PM-YASASVI records are included with source links and verification caveats.


## 28 November 2026 eligibility correction

This build separates HDFC Parivartan ECSS by education category and separates PM-USP CSSS fresh applications from renewals. PM-USP fresh screening is limited to first-year degree entrants meeting the 2025-26 Class XII / Top 20th percentile rules; renewal requires a prior PM-USP award. See `DATA_QUALITY_AUDIT_2026-11-28.md` for sources and directory limitations. Website text sizes have been increased for readability.

## Quick-profile update (28 November 2026)

The first-run profile is intentionally short: gender (optional), state, education level, class/year (optional), and optional course/district/interests. EDVO displays the opportunity feed immediately after this profile. Caste, family income, marks, certificates, disability, board and other scheme-specific questions are not asked upfront. Extra eligibility questions are not part of onboarding; check the scheme’s official requirements when you open a listing. Female/Male selection is used to screen records explicitly marked for girl students; “Prefer not to say” leaves that filter unset.

Start this build from the folder containing `app.py` with `python app.py` (or `py app.py`), then open http://localhost:8000.

## Voice-first and scrolling update (28 November 2026)
- Microphone control now starts listening and changes to Stop & send; the recognised final transcript is submitted to the local assistant.
- Read-aloud can be enabled for new replies, and each assistant reply has a Listen button. Stop cancels speech playback and microphone listening.
- The chat panel uses a dedicated scrollable message area and scrolls to the latest message.
- Chat opportunity responses return all matching record IDs, and the feed displays all returned matches instead of an eight-record chat limit or 60-card display cap.
- Typography, cards, chat bubbles, inputs and voice controls have been enlarged.

## Latest usability update (28 Nov 2026)
- Added a prominent action hub for common student tasks: profile matches, scholarships, work opportunities and next-step guidance.
- Added a live opportunity snapshot showing record count, verification levels, open and upcoming statuses for the current view.
- Added a clear empty-state message with a one-click filter reset.
- Improved chat auto-scroll scheduling and kept all opportunity cards in the matching result set (no arbitrary 8-result display cap).
- Increased visual hierarchy and responsive styling for the new action hub and summary tiles.

The snapshot counts describe the records currently returned by the local directory and selected filters. They are not a count of every opportunity available in India. Status and verification labels reflect the bundled dataset; always confirm the official notice.


## Voice-first onboarding and deadline sorting (28 November 2026)
- Added a first-run conversation before the dashboard. EDVO asks one question at a time: education level, state, class/year, course where relevant, interests, and an optional gender-specific matching preference. Every answer can be typed or spoken.
- Added separate onboarding controls for microphone input and read-aloud, with explicit YES/NO states, a language selector (English/Telugu/Hindi), and manual-form fallback. Browser speech recognition and speech synthesis support varies by browser/device; actual mic hardware was not available in this build environment.
- The opportunity feed defaults to earliest confirmed deadline first. Students can switch to A–Z, best profile match, or open-first sorting, and filter deadlines due in 7 or 30 days. Cards show the deadline date and a days-left label.
- Current-cycle date refresh: NSP AY 2026–27 entries with student application dates of 30 November 2026 and HDFC Parivartan ECSS entries with 15 December 2026 have source/date notes. This is a targeted deadline refresh, not a full re-verification of all 130 records. See `SCHOLARSHIP_DEADLINE_RESEARCH.md`.
- The prototype still does not send reminders or automatically monitor official portals. Local assistant responses and most directory fields remain English; the language selector configures browser speech recognition/playback, not full AI translation.


## Voice onboarding + district correction (28 November 2026)
- EDVO speaks its introduction first, asks age as the first profile question, and then advances one question at a time after each captured or typed answer. The microphone control uses a visible 🎙️ icon and shows listening / processing states. Read-aloud starts ON; voice capture begins only after the introduction/question has finished. A speech-event watchdog and typed fallback reduce cases where the browser never fires a speech completion event.
- Voice answers support multiple opportunity categories in one sentence (for example, scholarships, internships and hackathons); the student can also select multiple chips.
- The interview asks education stage, state, state-specific district, class/year, board/stream or course/branch, optional institution and institution type, previous-mark eligibility, optional category/income/gender, and multiple interests. Optional answers can be skipped.
- District selection now uses separate lists: 28 Andhra Pradesh districts from the Government of India Integrated Government Online Directory and 33 Telangana districts from the Telangana Government district directory. The AP and Telangana lists have no overlapping names. The same state-specific data feeds the manual profile form.
- The local browser SpeechRecognition / SpeechSynthesis APIs are still browser-dependent; this environment cannot test a physical microphone or installed language packs. Use current Chrome/Edge on localhost or HTTPS, allow microphone permission, and type answers if browser voice is unavailable.

## November 29, 2026 UI, speech and trust update
- Speech output now selects an installed browser voice by exact locale (`en-IN`, `te-IN`, `hi-IN`) and waits for the browser voice list to load. It no longer silently uses an English voice for a Telugu/Hindi selection. If the device has no matching voice, EDVO explains which speech voice is missing; browser/device language voice installation is required because this offline prototype does not bundle a cloud TTS service.
- Added a custom SVG hero illustration and a three-card feature gallery to the landing page.
- Opportunity sorting now prioritizes individually verified opportunities, then official portals/directories, then partially verified records. Cards explicitly distinguish an official portal from an officially confirmed individual opportunity.
- The directory currently contains 20 official portal/directory records and 38 partially verified records; it contains no individually confirmed specific opportunity record in the `Officially verified` tier. This is surfaced in the UI rather than overstating portal verification.
