# EDVO spoken-first onboarding update

When the student clicks Get started, EDVO now enables read-aloud by default and speaks an introduction before listening. The introduction asks the student's age as the first profile question. The age is validated and stored in the profile for eligibility matching. Voice capture begins after the introduction finishes, so the microphone does not capture EDVO speaking. The browser microphone permission is requested from the Get started click and temporary permission-check tracks are stopped immediately. If permission is denied or speech recognition is unsupported, the student can still type answers and use the manual profile.

The onboarding already includes questions for education level, state, district (when applicable), class/year, board, stream, course, specialization, optional category, optional family-income range, optional gender, and multiple opportunity interests. The questions continue to be read aloud when read-aloud is enabled.

Speech recognition and text-to-speech depend on the browser and installed language services. Use Chrome or Edge on localhost/HTTPS and allow microphone access. Telugu/Hindi recognition and voices depend on device/browser availability.


## 28 November correction: reliable spoken interview + district lists
The onboarding now requests microphone permission from the Get started click, speaks the welcome before listening, and starts voice capture after the spoken prompt. It has a visible microphone icon, processing/listening states, final/interim transcript handling, a speech completion watchdog, and typed fallback. The profile interview now also asks optional institution name/type and prior-mark eligibility. AP district options are isolated from Telangana options; AP list uses 28 entries and Telangana list uses 33. District speech answers are validated against the selected state's list before being saved.
