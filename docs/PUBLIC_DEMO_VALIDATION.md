# Public client-platform demonstration — validation

17 December 2026

The upgraded static HTML was loaded into Chromium through Playwright using `page.set_content` at viewports 390 × 844 and 1440 × 900. All the following scripted checks passed at both sizes:

- Company overview rendered; three service groups, four engagement cards and three team profiles.
- Sample technical scoping brief produced the proposed lead and deliverables; downloaded JSON contained the expected lead.
- Company template preview reflected the entered name as text and the selected modules; downloaded configuration JSON excluded the deselected module.
- Three technical research cards rendered.
- Bridgewell profile retrieval returned a page-4 reference; fictional procurement retrieval returned a procurement source.
- Approval, rejection, unsupported-question handling and the four expected session audit events.
- Three benchmark metric cards; all eleven navigation tabs fit the viewport without horizontal page overflow.
- No JavaScript exceptions during the scripted interactions.

The test used browser content injection because direct file and localhost navigation was blocked by the test environment. It did not validate GitHub Pages deployment, actual iOS Safari/Android devices, end-to-end contact email delivery, accessibility compliance, production security, or the accuracy of the expanded profile retrieval corpus. Existing Python acceptance and benchmark results are separate from these browser checks. This is an independent synthetic demonstration, not a production deployment.
