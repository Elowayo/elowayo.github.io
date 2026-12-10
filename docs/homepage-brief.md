# Elowa homepage brief

Decisions from the kickoff Q&A (2026-12-02). Use this as the source for the homepage redesign.

## Audience and goal

- **Primary market:** United States, English first. Korean is a secondary language (`/ko/`).
- **Primary CTA:** B2B demo request ("Book a demo"). The B2C app comes second (waitlist or download link, lower on the page).
- **Regulation to write against:** FTC advertising rules (no guaranteed results, no unsupported claims); HIPAA-aware wording. Claim no certification Elowa does not have.

## Brand structure

- **One brand:** "Elowa" (patient app) and "Elowa for Clinics" (B2B), on one logo and one domain.
- Keep `docs/BRAND.md` from the app repo: "Calm Evidence", Blush & Mulberry, `#722164` primary.
- Tone: B2B copy is outcome-led and concrete; B2C copy is warm and plain. Same voice, different register.

## Product story (what the site says)

- **Elowa for Clinics today:** keep every patient's before/after photos and progress records in the cloud, organised per patient.
- **Do not publish the roadmap.** Clinic-to-patient-app sharing is planned but not built; leave it off the site. At most, hint softly that patients can follow their own progress with the Elowa app.

### B2B value, in headline order

1. **Turn before/afters into marketing.** Use the photos for the clinic's social posts and website. (Call them "approved photos". No consent-form talk on the site.)
2. **Organised progress photos.** Per patient, per treatment, easy to compare.
3. **Higher consult conversion.** Show the progress during consults; it leads to rebooking and add-on treatments.
4. **Off staff phones and PCs.** Patient photos move from personal devices into secure cloud storage.
5. **Less admin time.** Capture, store and find faster.

## Trust

- **No pilots, advisors or certifications to show yet.** Build trust from the team, plain product principles (privacy, consent, data ownership) and a clear security page. Don't use placeholder logos or made-up testimonials.
- Add proof sections later, once real material exists.

## Visual assets on hand

- The Elo mascot
- B2C app screenshots
- Logo and brand guide

Not on hand: B2B product screens and consented real skin photos. Use mock-ups or illustrations, and never present them as real patient results.

## Platform

- Stay on GitHub Pages (static, `tools/build.py`).
- Collect demo requests with an external form service (Tally or Formspree). Decide which one when building.

## Visual direction

- **A mix of editorial wellness and clean SaaS:** wellness-toned serif headlines and blush backgrounds; feature sections as a clean bento grid built around product screens.
- **Elo is an accent only:** empty states, small moments, the B2C section. Not the hero; it would weaken B2B trust.
- Mobile first, WCAG AA, respect `prefers-reduced-motion`.
