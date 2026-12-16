# CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001 Default content.
- [ ] T002 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002 Serve the chain trade log tool.
- [x] T003 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003 Pack extends only the core ontology.
- [x] T004 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004 Surface completeness.
- [ ] T005 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R005 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [x] T006 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006 Give each source of a shared record type its own field map and keep the record-type map as their union.
- [ ] T007 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007 Commit the narration source (docs/video/script.json + scene.json) and the scene content digest record.
- [ ] T008 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008 Bind the contract test, embed the video by release asset URL in README.md and keep the digest record in step with the sources.
