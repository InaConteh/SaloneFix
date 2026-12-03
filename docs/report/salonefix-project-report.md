# SALONEFIX: AN AI-POWERED INTEGRITY AND ACCOUNTABILITY PLATFORM FOR PUBLIC-SERVICE REPORTING IN SIERRA LEONE

**Phase One: The Human-First Foundation**

| | |
|---|---|
| **Students** | Ina M. E. Conteh (905004473) · Sahid A. G. Conteh (905004265) · Mark Lamin Ellie (905004456) |
| **Department** | Faculty of Information and Communication Technology (FICT) |
| **Faculty** | BSEM |
| **Institution** | Limkokwing University of Creative Technology, Sierra Leone |
| **Degree Programme** | Bachelor (Hons) in Software Engineering and Multimedia |
| **Supervisor** | Ing. Oluwatosin B. Ayorinde |
| **Submitted** | *(insert month and year of submission)* |

---

## Declaration

We declare that this project report, titled *SaloneFix: An AI-Powered Integrity and Accountability Platform for Public-Service Reporting in Sierra Leone*, is our own original work. All sources, technical documentation, libraries and supporting materials used in preparing it have been acknowledged. The system described in Chapters Two and Three was designed and implemented by us, and the results presented in Chapter Three were produced from the delivered build. This work has not been submitted for any other degree.

| Student | Signature | Date |
|---|---|---|
| Ina M. E. Conteh (905004473) | | |
| Sahid A. G. Conteh (905004265) | | |
| Mark Lamin Ellie (905004456) | | |

---

## Certification

This project report has been submitted with the knowledge and approval of the project supervisor and the relevant academic department of Limkokwing University of Creative Technology, Sierra Leone.

| Role | Name | Signature | Date |
|---|---|---|---|
| Project Supervisor | Ing. Oluwatosin B. Ayorinde | | |
| Head of Department | | | |
| External Examiner | | | |

---

## Dedication

To the residents of Freetown, who report the same pothole, the same blocked gutter and the same uncollected refuse year after year, and who keep reporting even when nothing comes back.

---

## Acknowledgements

We thank our supervisor, Ing. Oluwatosin B. Ayorinde, for guidance throughout the project and for insisting that the system be judged by what it does rather than by what it claims.

We thank the Faculty of Information and Communication Technology at Limkokwing University of Creative Technology, Sierra Leone, and Mr Sheku Deen Kamara, Year Leader, for facilitating our approach to public institutions.

We thank Freetown City Council, the Sierra Leone Roads Authority, the Sierra Leone Road Safety Authority and Guma Valley Water Company for their willingness to engage with a student project concerning their own working practices.

Finally we thank our families for their patience through a long build.

---

## Abstract

Public-service institutions in Freetown depend on citizen reports to find infrastructure faults, but a reporting channel alone does not produce reliable accountability data. Reports arrive duplicated, vaguely located or misrouted, and cases can be closed without evidence that the underlying problem was addressed. This project designed, built and evaluated **SaloneFix**, a web-based public-service incident reporting platform for Freetown, Sierra Leone, built on the principle that verification should precede institutional dispatch and that evidence should be required before closure.

The system was developed iteratively in Python and TypeScript, using FastAPI with SQLAlchemy and SQLite on the server and React with Vite on the client. It implements a complete, human-authored lifecycle: a resident submits a report with a category, description, location and optional photograph; a moderator verifies, rejects, requests clarification or links it to an incident; the incident is assigned to a responsible institution; an officer records progress and submits resolution evidence; a moderator reviews that evidence before closure; and the resident may dispute a resolution, which reopens the case. Every material decision writes an append-only audit event recording actor, timestamp, reason, previous state and new state.

A central methodological decision shapes the delivery. Artificial-intelligence and messaging integrations are present in the architecture as flag-gated adapters but are **disabled in the delivered build**, because the comparative evaluation the project ultimately intends requires a human-only baseline that cannot be measured once automated assistance is present. This report therefore documents and evaluates Phase One, the human-first foundation. The comparison of human-only, AI-only and hybrid verification required by the project's fourth objective was consequently not reached within the project period, and the four hypotheses that depend on it remain untested; Section 3.6 reports this directly rather than estimating a result.

Evaluation was technical rather than participant-based. The delivered build passes 47 backend tests in 22.03 seconds and 14 frontend tests, with a warning-free lint and a successful production build. Twelve of the fifteen specified acceptance cases are covered by individually named tests; the remaining three are exercised by an integration test and an end-to-end demonstration that completes an eleven-step lifecycle and produces a thirteen-event audit chain. Authorisation, media privacy, idempotency, rate limiting and audit integrity were verified, including that reading the audit log is itself audited. Participant usability evaluation was not conducted within the project period and is reported as outstanding, with the instruments prepared.

The contribution is a working, inspectable civic-reporting workflow for a low-resource setting, together with a frozen human-only baseline and the instruments needed to test, in a later phase, whether AI assistance improves on it.

**Keywords:** civic technology, Sierra Leone, public-service reporting, accountability, human-in-the-loop, audit trail, evidence verification, FastAPI, React

---

## Table of Contents

*To be regenerated in Word against final page numbers (References → Table of Contents → Update Field).*

| Section | |
|---|---|
| Declaration | ii |
| Certification | iii |
| Dedication | iv |
| Acknowledgements | v |
| Abstract | vi |
| Table of Contents | vii |
| List of Tables | viii |
| List of Figures | ix |
| List of Abbreviations | x |
| **Chapter One: Project Overview** | 1 |
| 1.1 Background of the Project | 1 |
| 1.2 Problem Statement | 2 |
| 1.3 Project Gap | 3 |
| 1.4 Aim of the Project | 4 |
| 1.5 Project Objectives | 4 |
| 1.6 Project Questions | 4 |
| 1.7 Research Hypotheses | 5 |
| 1.8 Significance of the Project | 5 |
| 1.9 Scope of the Project | 6 |
| 1.10 Limitations | 7 |
| 1.11 Definition of Key Terms | 8 |
| 1.12 Structure of the Report | 9 |
| **Chapter Two: Development Methodology** | 10 |
| **Chapter Three: Product Evaluation and Outcomes** | 24 |
| References | 34 |
| Appendices | 36 |

---

## List of Tables

| Table | Title |
|---|---|
| 1.1 | Phased delivery of the SaloneFix platform |
| 1.2 | Definition of key terms |
| 2.1 | Development increments and exit criteria |
| 2.2 | Requirement sources and design implications |
| 2.3 | Functional requirements |
| 2.4 | Non-functional requirements and how each was verified |
| 2.5 | Core data model |
| 2.6 | Incident lifecycle transitions and authorised actors |
| 2.7 | Technologies and tools used |
| 2.8 | Development sequence |
| 2.9 | Challenges encountered and responses |
| 3.1 | Feature inventory of the delivered build |
| 3.2 | Backend test execution results by module |
| 3.3 | Acceptance case coverage |
| 3.4 | Frontend test execution results |
| 3.5 | Production build output |
| 3.6 | Audit chain from the demonstration lifecycle |

---

## List of Figures

| Figure | Title |
|---|---|
| 2.1 | Use case diagram |
| 2.2 | Activity diagram for reporting and resolution |
| 2.3 | Domain class diagram |
| 2.4 | Entity relationship diagram |
| 2.5 | System architecture |
| 3.1 | Sign-in interface with development personas |
| 3.2 | Citizen reporting interface |
| 3.3 | Moderation workspace |
| 3.4 | Institutional operations workspace |
| 3.5 | Independent governance and audit trail |
| 3.6 | System administration interface |

---

## List of Abbreviations

| | |
|---|---|
| **AfDB** | African Development Bank |
| **API** | Application Programming Interface |
| **CI** | Continuous Integration |
| **CRUD** | Create, Read, Update, Delete |
| **EXIF** | Exchangeable Image File Format |
| **FCC** | Freetown City Council |
| **GPS** | Global Positioning System |
| **HTTP** | Hypertext Transfer Protocol |
| **JWT** | JSON Web Token |
| **MIME** | Multipurpose Internet Mail Extensions |
| **ORM** | Object Relational Mapper |
| **OWASP** | Open Worldwide Application Security Project |
| **RBAC** | Role-Based Access Control |
| **SLRA** | Sierra Leone Roads Authority |
| **SLRSA** | Sierra Leone Road Safety Authority |
| **SUS** | System Usability Scale |
| **TC** | Test Case |
| **UAT** | User Acceptance Testing |
| **UML** | Unified Modeling Language |
| **WCAG** | Web Content Accessibility Guidelines |

---

# CHAPTER ONE: PROJECT OVERVIEW

## 1.1 Background of the Project

Public-service institutions depend on reliable information to identify infrastructure problems, prioritise interventions, deploy field teams and communicate progress to the people they serve. A digital reporting platform can improve that flow of information by allowing residents to submit complaints about roads, drainage, waste, water access and public facilities. The existence of a reporting channel, however, does not by itself produce reliable accountability data.

Citizen reporting treats residents as distributed sensors who observe and describe local conditions (Goodchild, 2007). Research on transparency initiatives has consistently found that disclosure alone does not produce accountability: information must be credible, it must reach an actor with the capacity to respond, and that response must be observable (Fung, Graham and Weil, 2007). Reviews of technology-enabled citizen voice reach the same conclusion, finding that responsiveness depends on institutional conditions rather than on the technology itself (Peixoto and Fox, 2016). The relationship runs both ways: residents who receive a response are substantially more likely to report again, while those whose reports are ignored withdraw (Sjoberg, Mellon and Peixoto, 2017).

The value of a civic-reporting system therefore depends on whether submitted reports are accurate, sufficiently specific, non-duplicative, geographically useful and connected to verifiable action. Low-quality submissions create operational noise. Duplicate reports can make a single incident appear more widespread than it is. A report may be misrouted to an institution that cannot act on it. More seriously, a case may be marked resolved without adequate evidence that the underlying problem was addressed. Together these weaknesses create a trust gap in both directions: residents stop reporting because they do not believe reports lead to action, and institutions stop relying on the platform because they consider its data unreliable.

This project sits within Sierra Leone's wider movement toward digital government and more transparent public institutions. The Open Government Partnership identifies citizen participation, transparency, public access to information and feedback mechanisms among Sierra Leone's open-government commitments (Open Government Partnership, 2021–2023). The World Bank has emphasised strengthening community-level participation so that citizens can influence and monitor decisions affecting services (World Bank, 2026), and its digital-economy diagnostic describes digital technologies as an opportunity for public-service innovation while identifying infrastructure and digital-capacity constraints that condition what is realistic (World Bank, 2021). The African Development Bank's DIGEST project similarly links digital solutions with governance efficiency and public-sector transformation (African Development Bank, 2025).

SaloneFix responds to this context. It is designed not merely to collect complaints but to check the quality of a report before it reaches an institution, to require evidence before a case can be closed, and to make the institutional response reconstructable afterwards. The design places these decisions with accountable people rather than with automation, and records each one.

One framing point requires correction at the outset. Early project material described the platform as a means of producing a "100% trustworthy dataset". That claim is not defensible. No platform can guarantee absolute truth when inputs can be manipulated, when image metadata can be stripped or altered, and when conditions change between observation and inspection. This project therefore adopts the weaker and more defensible objective of producing higher-confidence, more auditable and more operationally useful civic-reporting data.

## 1.2 Problem Statement

Existing public-service reporting processes tend to focus on receiving and forwarding complaints rather than on checking the quality of the information before institutional action is taken. Five related problems follow.

**First, the noise problem.** Residents or automated systems may submit low-quality, duplicated, mislocated or deliberately false reports. Such noise reduces the signal-to-noise ratio of the reporting dataset and causes institutions to spend limited field resources on cases that do not warrant them.

**Second, the single-source verification gap.** One image and one description are often insufficient to establish that a problem exists, that it is where it was reported, and that it remains unresolved. A report may consequently be routed to an inappropriate institution or assigned an inappropriate priority.

**Third, the automation-error problem.** Automated classification fails in ways that are hard to see. An image may be unclear, the text may contradict the image, or a model may assign a category confidently and wrongly. Routing every prediction automatically allows such errors into the institutional workflow without human review.

This third problem is not hypothetical, and one form of it is worth stating precisely because it would otherwise be invisible to a reviewer. In an offline trial conducted outside the delivered build, a zero-shot image-text model returned a confidence of 0.913 for the roads category on an image depicting nothing recognisable. The cause is structural rather than a defect in the model: a confidence computed across a fixed set of categories is a relative ranking constrained to sum to one, so it must nominate a winner and has no way to express *none of these*. The same model's independent absolute match score for that image and category was 0.001. The trial used synthetic images and therefore yields no performance figure of any kind, but it demonstrates the failure mode exactly — a confidence that reads as decisive can carry no information about whether the image belongs to any category at all. Any confidence placed in front of a moderator must therefore express absolute match, not only rank order.

**Fourth, weak resolution evidence.** A case may be closed using an image that is old, captured elsewhere, or that does not demonstrate completion. Without evidence requirements and a durable record of who decided what, the public-facing status of a case can diverge from the actual state of the problem on the ground.

**Fifth, the absence of a transparent history.** A conventional database permits records and status changes to be edited or deleted without trace. This prevents supervisors, auditors and residents from reconstructing how a report moved through the system and who was responsible at each step.

The central problem is therefore not the absence of a reporting platform. It is the absence of an affordable, context-appropriate mechanism for improving data precision, evidence integrity and institutional accountability across the reporting lifecycle.

## 1.3 Project Gap

Existing civic-reporting systems demonstrate parts of what is needed. FixMyStreet shows that a location and a category are enough to identify a responsible authority and route a report to it. Ushahidi shows that crowdsourced information can be collected through multiple channels and organised at scale under role-based workflows. SeeClickFix shows that an intake-to-closure lifecycle works operationally where institutional capacity exists to receive it. Sabi Salone demonstrates, in Sierra Leone specifically, the value of information that can be traced back to its source.

What none of them combines in a single workflow is the set of properties this project targets:

- verification by a person occurring **before** institutional dispatch, rather than routing first and discovering quality problems in the field;
- a structural distinction between a resident's **report** and the **incident** an institution acts on, so that several reports about one problem become one unit of work without any report being discarded;
- an evidence requirement on **closure** — a case in a category that demands photographic proof cannot be closed without it — rather than evidence requirements only at submission;
- a resident route to **dispute** a resolution and reopen a case, closing the feedback loop that comparable systems leave weakest;
- an **append-only lifecycle record**, inspectable by an independent auditor, in which even reading the record is itself recorded.

A second gap is methodological. A system can claim to improve accountability without demonstrating which of its components produces the improvement. Establishing that requires a baseline measured before any automated assistance exists — which is precisely what this project set out to build and freeze.

## 1.4 Aim of the Project

The aim of this project is to design, develop and evaluate SaloneFix, an AI-powered public-service reporting platform that improves the precision, verifiability and accountability of civic reports in Sierra Leone through multimodal verification, spatial corroboration, metadata-assisted evidence checks and human oversight.

## 1.5 Project Objectives

1. To investigate the information, verification, privacy and operational workflow requirements for an AI-assisted public-service reporting platform in Freetown, Sierra Leone.
2. To review and analyse existing digital reporting and civic-accountability approaches, and to identify the technical and operational gaps that SaloneFix is designed to address.
3. To design and develop a verify-first SaloneFix prototype integrating text, image and location capture, spatial clustering, metadata-assisted evidence review, AI-assisted classification, human moderation, institutional assignment and audit logging.
4. To implement and compare three verification approaches — a human-only baseline, an AI-only model, and the SaloneFix hybrid model — and to evaluate them using classification accuracy, precision, recall, false-positive rate, duplicate reduction, resolution-evidence rejection rate, verification confidence and moderator workload.
5. To assess the usability, privacy, fairness, technical limitations and overall suitability of the prototype for potential future pilot deployment.

## 1.6 Project Questions

**Main question.** To what extent does a hybrid human-and-AI verification model improve data precision and institutional accountability compared with standard digital reporting in a low-resource urban context?

**Supporting questions.**

1. What functional, operational, privacy and verification requirements should guide an AI-assisted public-service reporting platform in Sierra Leone?
2. To what extent does spatial corroboration improve the identification and prioritisation of genuine public-service incidents compared with treating reports individually?
3. To what extent can available image metadata assist a human reviewer in detecting inconsistent or unverifiable resolution evidence?
4. How does a multimodal model perform when image, text and spatial context are considered together rather than independently?
5. To what extent does the hybrid model improve data precision and institutional accountability compared with human-only and AI-only models?
6. What usability, infrastructure, privacy and fairness risks must be addressed before deployment in a real public-service environment?

## 1.7 Research Hypotheses

The following hypotheses are stated for testing, not assumed to hold. Section 3.6 reports the extent to which the project was able to test them.

- **H1.** The hybrid model will achieve higher report-classification precision than the AI-only model.
- **H2.** The hybrid model will reduce false-positive and duplicate-report rates relative to an unverified digital-reporting baseline.
- **H3.** Metadata-assisted resolution checks will surface a measurable proportion of inconsistent resolution submissions that a status-only workflow would not detect.
- **H4.** Human review of low-confidence or conflicting cases will reduce serious routing errors relative to fully automatic routing.

## 1.8 Significance of the Project

For residents, the project offers a clearer channel for reporting public-service problems and for seeing what institutions did in response, including the evidence on which a case was closed and a route to contest it.

For public institutions, it offers better-structured incoming information, fewer duplicate field visits through moderator-confirmed incident formation, explicit ownership of each case, and a case history a supervisor can inspect.

For oversight bodies and researchers, it offers a reconstructable record of institutional handling, with auditor access that is itself logged.

The technical contribution is a working demonstration that the verify-first workflow can be implemented in a form light enough to run in a low-resource setting — a single-process application with no external service dependencies — while still enforcing server-side authorisation, private media handling and an append-only audit trail.

The methodological contribution is the deliberate sequencing: a complete human-only system, delivered and measured first, so that any later claim about automated assistance can be tested against a real baseline rather than asserted.

The project does not claim that software reforms public institutions. Its contribution is a prototype, and evidence about one mechanism that may support more accountable institutional workflows.

## 1.9 Scope of the Project

The project covers a working prototype for public-service incident reporting in Freetown, Sierra Leone. Four categories are implemented and seeded: damaged roads and potholes, drainage and flooding, waste management, and public facilities. Three responding institutions are configured: Freetown City Council, the Sierra Leone Roads Authority and Guma Valley Water Company. Six user roles are implemented: citizen, moderator, institutional officer, auditor, administrator, and the unauthenticated public view.

**Included.** Resident registration and report submission with category, description, location and optional photograph; location capture with a recorded precision classification and a landmark fallback; a safe public tracking view; a moderation queue with verify, reject, request-clarification, merge and escalate decisions, each requiring a recorded reason; incident formation and the linking of multiple reports to one incident; assignment to a responsible institution with a due date; officer progress transitions; resolution evidence with photographs; moderator review of that evidence before closure; resident dispute and case reopening; an append-only audit trail with auditor access; in-app notifications; administrative provisioning of staff accounts and institutions; and a read-only baseline metrics export.

**Phased delivery.** The platform is delivered in three phases. This is a methodological choice, not a scheduling convenience: the comparative evaluation the project ultimately intends requires a human-only baseline, and that baseline cannot be obtained if automated assistance is present from the start.

**Table 1.1 Phased delivery of the SaloneFix platform**

| Phase | Content | Status in this report |
|---|---|---|
| 1. Human-First Foundation | The complete lifecycle under human authority, with AI and messaging integrations disabled by configuration | **Delivered and evaluated here** |
| 2. Human-Only MVP and Baseline | Controlled scenarios, participant acceptance testing and measurement of the human-only baseline, which is then frozen | Instrumentation delivered; participant measurement outstanding |
| 3. Hybrid Human and AI | AI adapters introduced behind feature flags, producing recommendations a human may accept, correct or ignore, evaluated against the frozen baseline | **Not reached.** Required by Objective 4; see Section 3.6 |

**Excluded.** The project does not provide a nationwide production service, replace emergency services, make findings of dishonesty against any person or institution, guarantee that an incident is genuine, or make institutional decisions without an accountable human. Artificial-intelligence classification and WhatsApp messaging are **not** part of the delivered build: they exist in the architecture as adapter boundaries and configuration flags, both set to disabled, and the system is fully operable in that state. Multi-worker production deployment, managed database hosting and object storage are outside the delivered scope.

## 1.10 Limitations

**The comparison required by Objective 4 was not performed.** Objectives 3 and 4 commit the project to implementing AI-assisted classification and to comparing a human-only baseline, an AI-only model and the hybrid model against one another. Neither the AI-only nor the hybrid configuration was implemented within the project period, and the human-only baseline was not measured from participant sessions. Hypotheses H1 to H4 are therefore untested. Section 3.6 reports this directly, and Section 1.9 explains the sequencing constraint that governs when the comparison can legitimately be run: a human-only baseline cannot be recovered once moderators have seen machine recommendations, so running the comparison out of order would have produced a result that could not be interpreted.

**Participant evaluation was not completed.** The technical evaluation in Chapter Three was produced from the delivered build. Usability and acceptance measurement with residents and institutional staff was not carried out within the project period. The instruments were prepared and are included as appendices, but no participant data is reported, and no claim about usability is made.

**The delivered persistence layer is a prototype choice.** The system runs on SQLite with a single application process. This is appropriate for demonstration and testing and is explicitly not a production configuration. Two consequences follow and are stated rather than concealed: the rate limiter and the notification dispatcher hold state in process, so a multi-worker deployment would need a shared store; and baseline metrics are computed in Python over whole tables, which is acceptable at prototype volumes but would require database-side aggregation on a production dataset.

**Spatial corroboration is socially biased.** Confidence derived from nearby reports favours areas where more residents have smartphones, connectivity or the motivation to report, and is inappropriate for genuinely isolated incidents; complaint volume reflects reporting propensity as much as underlying need (Kontokosta and Hong, 2021). A single report of a real problem in an under-connected neighbourhood must not be treated as less credible because it stands alone. For this reason corroboration in the delivered system is advisory: it surfaces candidates to a moderator and never links reports automatically.

**Image metadata is weak evidence, and the delivered system deliberately discards it.** Metadata can be removed by messaging applications, stripped by editing software or absent entirely, so its absence says nothing about anyone's honesty. The delivered build strips metadata from every uploaded image on ingestion to protect the location privacy of the person reporting. Any future metadata-assisted checking must therefore operate at the moment of ingestion, before sanitisation, and persist only a derived finding. The privacy protection was chosen over the forensic capability.

**Three evaluation measures cannot be derived from system data.** Correct-category rate, correct-routing rate and usability require adjudicated human labels or a survey instrument. The metrics export declares these unavailable rather than estimating them, and this report does the same.

**Institutional access was limited.** Requirements were derived from the specification pack, the comparative review and the project's own analysis. Formal interviews with Freetown City Council and the Sierra Leone Roads Authority were requested through the University but had not been completed at the time of writing, so the routing matrix and evidence rules remain subject to institutional confirmation.

## 1.11 Definition of Key Terms

**Table 1.2 Definition of key terms**

| Term | Definition as used in this report |
|---|---|
| **Civic technology** | Digital technology supporting communication, participation, public services or accountability between citizens and institutions. |
| **Report** | A single resident submission describing an observed problem. Reports are preserved as submitted and are never silently discarded. |
| **Incident** | A case created by a moderator, to which one or more reports are linked and against which institutional work is assigned. |
| **Merge** | The recorded human decision to link a report to an existing incident. The report is marked merged and retained in full; nothing is deleted. |
| **Spatial corroboration** | Increased confidence in an incident when independent reports occur within a defined radius and appear to describe the same problem. Advisory only. |
| **Location precision** | A recorded classification of how a report's position was obtained — exact, approximate or user-entered — carried alongside the coordinates. |
| **Resolution evidence** | The record an officer submits to show work was completed, with photographs where the category requires them. Once submitted it is never overwritten or deleted. |
| **Dispute** | A resident's recorded objection to a resolution, which moves the incident to a disputed state for review. |
| **Append-only audit event** | A protected record of a material action, capturing actor, timestamp, reason, previous state and new state, which cannot be silently altered or deleted. |
| **Feature flag** | A configuration setting that enables or disables an optional component. In the delivered build `AI_ENABLED` and `WHATSAPP_ENABLED` are both false. |
| **Signed media URL** | A time-limited link that authorises one viewer to retrieve one private image without the image ever being publicly served. |
| **Idempotency key** | A client-generated identifier that lets a retried submission be recognised rather than creating a duplicate record. |
| **Human-only baseline** | The measured performance of the complete workflow with every automated component disabled, frozen as the reference for later comparison. |

## 1.12 Structure of the Report

**Chapter One** introduces the problem, states the aim, objectives, project questions and hypotheses, and sets the scope and limitations.

**Chapter Two** documents how the system was built: the development approach, requirement analysis, data-collection methods, functional and non-functional requirements, the system design with its diagrams, the technologies actually used, the development sequence, the testing methodology, and the challenges encountered with the responses to them.

**Chapter Three** presents the delivered system and the results obtained from it: the feature inventory, the interfaces, the test execution results, acceptance-case coverage, the demonstration lifecycle and its audit chain, and the state of user evaluation. It presents results without interpreting them.
---

# CHAPTER TWO: DEVELOPMENT METHODOLOGY

This chapter documents how SaloneFix was built. It describes the development approach taken, how requirements were derived, the methods used to gather information, the functional and non-functional requirements that resulted, the system design, the technologies actually used, the sequence in which the system was developed, the testing methodology applied, and the technical challenges encountered with the responses to them.

## 2.1 Development Approach

An **iterative and incremental** approach was used. Each increment moved from requirement through design, implementation and test before the next began, and each increment left the system in a runnable state. This suited a project in which the workflow itself — who may do what, and in what order — was the main design risk, because it allowed the lifecycle to be exercised end to end early and corrected before features were layered on top.

A strictly sequential approach was rejected because the state machine could not be fully specified in advance; several transitions, in particular the handling of a disputed resolution, were only settled once an earlier increment made the consequences visible. A purely exploratory approach was equally unsuitable, because authorisation and audit rules needed to be fixed and enforced rather than discovered.

Three increments were planned, and their exit criteria were defined before work began.

**Table 2.1 Development increments and exit criteria**

| Increment | Scope | Exit criterion | Outcome |
|---|---|---|---|
| 1. Human-first foundation | Submission, moderation, incident formation, assignment, progress, resolution evidence, evidence review, dispute, reopening, audit | The complete lifecycle and all role boundaries pass automated acceptance tests with automation disabled | **Met** |
| 2. Human-only baseline | Baseline instrumentation, controlled scenarios, participant usability sessions, measurement frozen | Metrics export operational and baseline measured from participant sessions | **Partly met** — instrumentation delivered and tested; participant measurement outstanding |
| 3. Hybrid human and AI | Optional AI recommendations behind flags, evaluated against the frozen baseline | Recommendations produced, fallback verified, results compared with baseline | **Not started** — specified as future work |

The decision that most shaped the build was to treat the **human-first boundary as an architectural rule rather than a configuration preference**. The core domain never calls an optional service to complete a required state transition. A report can be submitted, reviewed, assigned, progressed, resolved, disputed, reopened and closed with every optional adapter switched off. This was enforced by a dedicated acceptance test rather than left to discipline, and it is why the delivered build runs with `AI_ENABLED` and `WHATSAPP_ENABLED` both set to false without any loss of function.

Version control was Git, hosted on GitHub, with a continuous-integration workflow running the database migrations, the backend test suite, the frontend linter, the frontend tests and the production build on every push. Feature work was carried out in isolated worktrees, each with its own database file, media directory and ports, so that an experiment could not corrupt the working checkout.

## 2.2 Requirement Analysis

Requirements were derived from three sources: the problems stated in Chapter One, the comparative review of existing systems, and a specification pack maintained as the project's source of truth covering product requirements, design, technical architecture, workflow, security and privacy, testing, delivery and research protocol.

From the comparative review, three requirements were prioritised because no reviewed system combined them: verification before institutional dispatch, review of completion evidence before closure, and an auditable route for a resident to contest a resolution.

Analysis of the actors produced the needs below, each of which drove a concrete design decision.

**Table 2.2 Requirement sources and design implications**

| Source or need | Design implication |
|---|---|
| A resident must be able to report and then find out what happened | Capture category, description, location and optional photograph; issue a reference; expose a safe tracking view that does not leak other people's data |
| A resident may not have accurate positioning | Record a location precision classification alongside coordinates and accept a typed landmark as a valid fallback, not a degraded submission |
| Several residents report one problem | Separate the report object from the incident object; let a moderator link them; retain every report in full |
| An institution must own a case | Assign each incident to one institution with a due date; restrict officer visibility to their own institution's work |
| A closed case must be justifiable | Require resolution evidence, with a photograph where the category demands one, and make a moderator approve it before closure |
| A resident may disagree that work was done | Provide a dispute action that moves the incident to a disputed state and allows reopening |
| Oversight must be possible after the fact | Write an append-only audit event for every material action, and log auditor reads as well |
| Evidence is sensitive | Store media privately, strip metadata on ingestion, and serve only through authenticated or signed, expiring links |
| Roles must not be self-assigned | Make public registration always produce a citizen; require an administrator to provision every staff account |

## 2.3 Data Collection Methods

Three methods were used, and one planned method was not completed.

**Document analysis** was the primary method. The project's specification pack was analysed to extract the lifecycle states, the authorised actor for each transition, the privacy rules and the fifteen acceptance cases. This produced the state machine implemented in the services layer and the test suite described in Section 2.8.

**Comparative system analysis** examined FixMyStreet, Ushahidi, SeeClickFix and Sabi Salone through their public documentation and the published literature, to identify which capabilities were already well established and which were not.

**Instrument design** produced structured questionnaires for both stakeholder groups: an institutional instrument for Freetown City Council, the Sierra Leone Roads Authority, the Sierra Leone Road Safety Authority and Guma Valley Water Company, covering intake channels, what makes a report actionable, jurisdiction and assignment, prioritisation, progress recording, resolution evidence, citizen feedback, records and oversight, privacy, roles and technology constraints; and a resident instrument covering current reporting behaviour, device and connectivity reality, clarity of the submission flow, location capture, status tracking, fairness and privacy. A usability instrument incorporating scripted tasks and the System Usability Scale (Brooke, 1996) was also prepared. These instruments are listed in the appendices.

**Interviews and participant sessions were not completed.** Formal requests for research support were submitted to the institutions through the University, but interviews had not taken place at the time of writing. This is a stated limitation. Requirements that would have been confirmed by interview — in particular the routing matrix between institutions and the evidence rules per category — were therefore derived from the specification and remain subject to institutional confirmation.

**Ethical position.** Both instruments carry a participant information and consent page. Two constraints were written into them and are binding on any future use: no question may ask about or record the honesty or conduct of any named person, and no question may present the prototype as an adopted or forthcoming government service. These follow from the project's own rule that a finding of dishonesty is never attached to any person, and from the undertakings given in the University's request letters.

## 2.4 System Requirements

### 2.4.1 Functional requirements

Each requirement below is implemented in the delivered build. The acceptance criterion column states the behaviour that was tested.

**Table 2.3 Functional requirements**

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR01 | Register and authenticate | Public registration creates a citizen account only; a role cannot be chosen by the client; credentials are verified and a signed token issued |
| FR02 | Submit a report | Category, description and location are captured, location precision is recorded, an optional photograph is accepted, and a reference is returned |
| FR03 | Fall back on location | A report without usable coordinates is accepted with a typed landmark, and the precision classification records how the position was obtained |
| FR04 | Attach media safely | Uploads are validated by file signature, limited in size, stripped of metadata and stored privately; an invalid upload is rejected without damaging the report |
| FR05 | Track a report safely | A resident can retrieve the status of their own report without exposure of other reporters' data or exact coordinates |
| FR06 | Moderate submissions | A moderator can verify, reject, request clarification, merge or escalate, with a reason recorded for every consequential decision |
| FR07 | Form and link incidents | A moderator can create an incident and link further reports to it; linked reports are marked merged and retained in full |
| FR08 | Assign to an institution | A verified incident can be assigned to one responding institution with a due date; the assignment is recorded |
| FR09 | Progress assigned work | An officer can accept an assignment and move the incident through progress states, only for incidents assigned to their own institution |
| FR10 | Submit resolution evidence | An officer can create a resolution record and attach photographs to it; submitted evidence is never overwritten or deleted |
| FR11 | Review evidence before closure | A moderator approves or rejects resolution evidence; approval is refused for a category requiring a photograph when none is attached |
| FR12 | Dispute and reopen | A resident linked to the incident can dispute a resolution, moving it to a disputed state; a reviewer can reopen the case, preserving prior events |
| FR13 | Inspect the lifecycle | An auditor can reconstruct the full history of a case; the act of reading the audit log is itself recorded |
| FR14 | Provision staff and institutions | An administrator can create and deactivate staff accounts and manage institutions, and cannot deactivate or demote their own account |
| FR15 | Notify material events | Material lifecycle events create in-app notifications for the affected user; a user can read and mark only their own |
| FR16 | Export a baseline | An administrator or auditor can export human-only baseline metrics over a time window, with measures that require human labelling declared unavailable rather than estimated |

### 2.4.2 Non-functional requirements

**Table 2.4 Non-functional requirements and how each was verified**

| Attribute | Requirement | How it was verified |
|---|---|---|
| Authorisation | Role and object-level checks enforced on the server, following the approach to access control in the OWASP Application Security Verification Standard (OWASP Foundation, no date); interface gating is presentation only | Tests assert that an officer cannot act on another institution's incident, that a citizen sees only their own incidents with other reporters' data redacted, and that unauthorised status changes are rejected and logged |
| Media privacy | Media never publicly served; retrieval requires an authenticated session or a signed, expiring token; metadata stripped on ingestion | Tests assert that unauthenticated retrieval without a valid token fails and that a sanitised image is stored |
| Input validation | Uploads validated by magic bytes and size, not by declared type; request bodies schema-validated | Tests assert that an invalid media upload is rejected with a typed error and that a missing description produces an actionable validation error |
| Idempotency | A retried submission must not create a duplicate record | Tests assert that repeating a submission with the same idempotency key yields one record |
| Rate limiting | Authentication, registration, report creation and media upload are rate limited | A test asserts a stable `429 RATE_LIMITED` response under repeated requests |
| Auditability | Every material action writes an append-only event with actor, timestamp, reason, previous and new state | The demonstration lifecycle reconstructs a complete chain; a test asserts audit completeness falls below one when an event is missing |
| Resilience | The human workflow remains available when optional adapters are disabled or failing | Dedicated tests assert that the complete workflow succeeds with AI disabled and that an unavailable provider leaves the human path intact |
| Error handling | Failures return a typed envelope carrying an error code, message, details and request identifier; internal detail stays in the log | Implemented through a typed exception hierarchy with handlers registered at the application factory |
| Accessibility | WCAG 2.2 AA targeted: real buttons, labelled inputs, status conveyed by text rather than colour alone | Component tests cover the status badge; the interface uses semantic controls and labelled inputs throughout |
| Observability | Structured JSON logs to standard output, every record carrying a request identifier, excluding secrets and image content | Implemented in the logging module and applied through request middleware |
| Maintainability | Strict layering of endpoints over services over models; optional integrations behind adapter boundaries | Business rules, state transitions and audit writes reside only in the services layer |

## 2.5 System Design

The design separates five concerns: who the actor is and what they may do; what the resident submitted; what the institution is working on; what evidence exists; and what happened, in order.

A resident selects a category, describes the problem and provides a location, either from device positioning or as a typed landmark. A photograph is optional. The application records how the location was obtained, issues a reference and places the report in the moderation queue. A moderator may verify it, reject it with a reason, request clarification, escalate it, or link it to an existing incident. A verified report becomes or joins an incident, which is assigned to one responding institution with a due date. The assigned officer accepts the work, records progress and submits resolution evidence with photographs where the category requires them. A moderator reviews that evidence and either approves closure or rejects it. A resident linked to the incident may dispute the resolution, which moves the incident to a disputed state from which a reviewer may reopen it. Every material step writes an audit event.

### 2.5.1 Use case diagram

Figure 2.1 shows the five authenticated roles and the public view. A resident submits, tracks and disputes. A moderator reviews submissions, forms and links incidents, assigns them, reviews resolution evidence and decides disputes. An institutional officer accepts and progresses assigned work and submits completion evidence. An administrator provisions staff accounts and institutions. An auditor reads the lifecycle history without the ability to alter it.

![Use case diagram](figures/fig-2-1-use-case.png)

**Figure 2.1 Use case diagram**

### 2.5.2 Activity diagram

Figure 2.2 follows a report from intake through moderation, assignment and resolution. Clarification returns the report to the queue. Rejection ends the dispatch path with a recorded reason. Rejected resolution evidence returns to the assigned officer. An upheld dispute reopens the incident. Every transition records actor, time and reason.

![Activity diagram for reporting and resolution](figures/fig-2-2-activity.png)

**Figure 2.2 Activity diagram for reporting and resolution**

### 2.5.3 Class diagram

Figure 2.3 shows the principal domain objects and the services that act on them. The architectural rule visible in the diagram is that services, not entities and not endpoints, own the state transitions and write the audit events. Endpoints parse input, resolve the current user and call a service.

![Domain class diagram](figures/fig-2-3-class.png)

**Figure 2.3 Domain class diagram**

### 2.5.4 Entity relationship diagram

Figure 2.4 shows the data model. The structural decision that carries the most weight is the separation of **Report** from **Incident**: one incident references many reports, and a report links to at most one incident. This is what allows duplicate reporting to be consolidated into a single unit of institutional work without any resident's submission being discarded.

![Entity relationship diagram](figures/fig-2-4-er.png)

**Figure 2.4 Entity relationship diagram**

**Table 2.5 Core data model**

| Entity | Principal fields |
|---|---|
| User | Identifier, name, contact, hashed password, role, institution reference, active flag |
| Institution | Identifier, name, code, contact details |
| Category | Identifier, code, display name, whether resolution evidence is required |
| Report | Identifier, reference, reporter, category, description, latitude, longitude, location precision, landmark, status, linked incident, submission channel, timestamps |
| Incident | Identifier, title, summary, category, status, priority, location, assigned institution, due date, timestamps |
| MediaAsset | Identifier, owning report or resolution evidence, stored object key, media type, size, upload timestamp |
| ModerationDecision | Identifier, report, moderator, decision type, reason, timestamp |
| Assignment | Identifier, incident, institution, assigning actor, status, due date, timestamps |
| ResolutionEvidence | Identifier, incident, submitting officer, description, review status, reviewer, review note, timestamps |
| Dispute | Identifier, incident, raising resident, reason, status, resolving actor, timestamps |
| Notification | Identifier, user, incident or report, channel, message, read flag, timestamp |
| AuditEvent | Identifier, actor, action, entity type and identifier, reason, previous state, new state, timestamp |

### 2.5.5 Lifecycle and authorisation

The state machine is the heart of the system, and both its states and its permitted actors are enforced in the services layer. An invalid transition raises a state-conflict error rather than silently succeeding.

A report moves through `SUBMITTED`, `UNDER_REVIEW`, and then to one of `VERIFIED`, `NEEDS_CLARIFICATION`, `MERGED`, `REJECTED` or `ESCALATED`. An incident moves through `VERIFIED`, `ASSIGNED`, `IN_PROGRESS`, `RESOLUTION_UNDER_REVIEW`, `RESOLVED` and `CLOSED`, with `DISPUTED` and `ESCALATED` as alternative paths. Location precision is recorded as `EXACT`, `APPROXIMATE`, `USER_ENTERED` or `UNAVAILABLE`.

**Table 2.6 Incident lifecycle transitions and authorised actors**

| Transition | Authorised actor |
|---|---|
| Submit report | Citizen |
| Begin review, verify, reject, request clarification, merge, escalate | Moderator |
| Create incident and assign to institution | Moderator or administrator |
| Accept assignment, move to in progress | Officer of the assigned institution |
| Submit resolution evidence and attach media | Officer of the assigned institution |
| Approve or reject resolution evidence | Moderator |
| Dispute a resolution | Citizen linked to the incident |
| Reopen a disputed incident | Moderator or administrator |
| Close | Authorised reviewer |
| Read audit history | Auditor or administrator |
| Provision staff and institutions | Administrator |

### 2.5.6 System architecture

Figure 2.5 shows the architecture: a **modular monolith**, chosen over microservices because a single deployable unit is simpler to run and test and because the domain boundaries can be preserved in module structure without the operational cost of distribution.

The web client issues authenticated requests to the application interface. The application is divided into modules for authentication and access control, reports, moderation, incidents, assignment, resolution and disputes, notifications, audit, and media. A relational database holds the operational records and the local filesystem holds the sanitised images, with retrieval mediated by signed, expiring links. Case state changes and their audit events are written together.

Optional integrations sit behind adapter boundaries outside the required path. Neither the AI adapter nor the messaging adapter is enabled in the delivered build, and neither is reachable from a required state transition.

![System architecture](figures/fig-2-5-architecture.png)

**Figure 2.5 System architecture**

### 2.5.7 User interface design

The client is a single-page application that switches the whole view by the signed-in user's role rather than routing by address, which keeps the authorisation story simple: the interface never offers an action the server would refuse.

The resident interface is designed for a phone first. It presents the four categories as large labelled cards, accepts a description, offers device positioning with a landmark fallback, and makes the photograph explicitly optional. The moderation workspace presents three columns — the original citizen evidence, the operational context including nearby reports and open incidents, and the decision panel, where a written reason is required before a decision can be recorded. The officer workspace lists only the institution's own assigned cases and shows the evidence rule applying to each category. The auditor view is a filterable, read-only event log. The administrator view provisions accounts and institutions.

Styling uses a token file of CSS custom properties. Accessibility targets WCAG 2.2 AA (World Wide Web Consortium, 2024): real buttons, inputs bound to labels, decorative icons hidden from assistive technology, and status conveyed by text and shape rather than colour alone.

## 2.6 Technologies and Tools

The table below lists what the delivered build actually uses. Choices were constrained by two project conditions: the system had to run without paid infrastructure, and it had to remain operable with every optional service disabled.

**Table 2.7 Technologies and tools used**

| Layer | Technology | Why it was chosen |
|---|---|---|
| Server framework | FastAPI with Uvicorn (Python 3.12) | Schema validation and generated API documentation from type annotations, with low operational weight |
| Data access | SQLAlchemy 2.0 | Mature object-relational mapping with explicit transaction control, needed so a state change and its audit event commit together |
| Database | SQLite | Zero-configuration and file-based, so the system runs anywhere without a database server. A prototype choice, stated as such |
| Schema migration | Alembic | Versioned, reviewable migrations, applied automatically at startup |
| Validation | Pydantic 2 with pydantic-settings | Request and response schemas and typed configuration from environment variables |
| Authentication | python-jose (JWT, HS256) with passlib and bcrypt | Signed, expiring bearer tokens with salted password hashing |
| Image handling | Pillow | Validation by file signature, size enforcement and metadata stripping on ingestion |
| Web client | React 19 with TypeScript, built by Vite | Component model with compile-time type checking against the server schemas; Vite provides fast builds and a development proxy |
| Client icons | lucide-react | Consistent icon set with accessible markup |
| Server testing | pytest with httpx | In-process testing of the full request path against an in-memory database |
| Client testing | Vitest with Testing Library | Behaviour-focused component tests in the same toolchain as the build |
| Linting | oxlint | Fast static analysis; the build requires it to be warning-free |
| Version control | Git and GitHub | Branching with isolated worktrees; pull-request workflow |
| Continuous integration | GitHub Actions | Runs migrations, server tests, lint, client tests and the production build on every push |
| Containerisation | Docker and Docker Compose | Reproducible staging and demonstration environment with a non-root image |

Three technologies that an earlier draft of this report named were **not** used, and the record is corrected here: the client is React with Vite and not Next.js; the database is SQLite and not PostgreSQL with PostGIS; media is stored on the local filesystem and not in S3-compatible object storage; and browser-level end-to-end testing with Playwright was not set up. Section 2.9 addresses the consequences.

## 2.7 System Development

Development proceeded in the order below. Each row was completed, tested and left runnable before the next began.

**Table 2.8 Development sequence**

| Step | What was built |
|---|---|
| 1. Foundation | Application factory, typed configuration, structured logging with request identifiers, typed exception hierarchy and error envelope, health endpoint |
| 2. Identity | User and institution models, password hashing, token issue and verification, role dependencies, seeded personas and categories |
| 3. Intake | Report model with location precision, submission endpoint with idempotency, rate limiting, safe public tracking |
| 4. Media | Signature-based validation, size cap, metadata stripping, private storage, signed expiring retrieval links |
| 5. Moderation | Queue, the five decision types with mandatory reasons, report status transitions, audit writes |
| 6. Incidents | Incident model, formation from a verified report, linking further reports, nearby-report candidates for moderator review |
| 7. Assignment | Institution assignment with due date, officer acceptance, progress transitions, institution-scoped visibility |
| 8. Resolution | Evidence records, photograph attachment, category evidence rule enforced at approval, moderator review |
| 9. Dispute | Resident dispute action, disputed state, reopening with history preserved |
| 10. Audit and oversight | Append-only event store, auditor read access with reads themselves audited, filterable event view |
| 11. Administration | Staff and institution provisioning, self-protection rules, pagination across list endpoints |
| 12. Notifications | In-app notification records on material events, per-user read access |
| 13. Baseline instrumentation | Read-only metrics export over a time window, with human-labelled measures declared unavailable |
| 14. Migration and packaging | Alembic baseline and subsequent revisions, Docker images, continuous-integration workflow |

A rule observed throughout: **every material action writes its audit event inside the same transaction as the state change it records**. An audit trail that can be written separately from the action is an audit trail that can disagree with the data.

## 2.8 Testing Methodology

Four levels of testing were applied, and the suite was written alongside the implementation rather than after it.

**Unit and service testing** covers validation rules, permitted transitions, the category evidence rule and metric computation in isolation.

**Integration testing** exercises the full request path — routing, schema validation, authorisation, service logic, persistence and the response envelope — against an in-memory database seeded fresh for each test. Role fixtures issue tokens for a citizen, a moderator, an officer of Freetown City Council, an officer of the Sierra Leone Roads Authority, an administrator and an auditor, so that cross-institution and cross-role access can be tested directly. An automatic fixture resets the rate limiter between tests so that limiting can be asserted deterministically without affecting other cases.

**System testing** exercises complete workflows across roles, including the full lifecycle with a dispute and reopening.

**Acceptance testing** implements the fifteen specified test cases as individually named tests, so that each specification case maps to an executable check rather than to a claim.

Three testing principles were adopted deliberately. Every new endpoint required at least a happy-path test, a forbidden-role test and, where a state machine was involved, an invalid-state test. Tests never contact a live service; the client suite replaces the network layer. And a failing suite blocks the branch: continuous integration runs migrations, the server tests, the linter, the client tests and the production build on every push.

A separate end-to-end demonstration script drives the services directly through a complete lifecycle and prints the resulting audit chain. Its purpose is different from the test suite's: it produces human-readable evidence that the whole workflow holds together, which Section 3.7 presents.

## 2.9 Challenges Encountered and Solutions

**Table 2.9 Challenges encountered and responses**

| Challenge | Response |
|---|---|
| **Evidence metadata is both useful and dangerous.** Image metadata could support verification, but it also discloses exactly where the person reporting was standing. | Privacy was chosen over forensic capability. Every upload is stripped of metadata on ingestion. The consequence is accepted and stated: any future metadata checking must run before sanitisation and persist only a derived finding. |
| **Nearby reports may or may not be the same problem.** Automatic clustering would sometimes merge genuinely separate incidents and would penalise a lone report of a real problem. | Clustering was made advisory. The system surfaces candidates; only a recorded human decision links a report to an incident, and a linked report is retained in full rather than absorbed. |
| **Serving private evidence to authorised viewers.** Media had to be inspectable by moderators and auditors without ever becoming publicly reachable. | Media is never served statically. Retrieval requires either an authenticated session with a legitimate relationship to the case or a signed, expiring token embedded in the response. No anonymous fallback exists. |
| **A role check is not an ownership check.** Early in development an officer with a valid role could retrieve incidents belonging to another institution, and a citizen could read other citizens' reports. | Authorisation was split into two layers: a role dependency at the endpoint and an ownership or assignment re-check inside the service. Citizen-facing responses additionally redact other reporters' reports and round coordinates. Both failures are now covered by tests. |
| **Retried submissions created duplicates.** On an unreliable connection a resubmitted report produced a second record. | An idempotency key generated per submission is honoured on report creation and on both media upload paths, so a retry resolves to the original record. |
| **Audit completeness had to be falsifiable.** An audit trail is only trustworthy if its absence can be detected. | Audit events are written in the same transaction as the state change, and a test asserts that the completeness measure falls below one when an event is missing — so the measure can fail. |
| **Measures that cannot honestly be computed.** Correct-category rate, correct-routing rate and usability require human labelling, and estimating them from system data would have been fabrication. | The metrics export declares these measures unavailable and names what they require. A test asserts that they are declared unavailable rather than guessed. |
| **Phase discipline under pressure.** Enabling AI partially would have been easy and would have destroyed the baseline. | The human-first boundary was made architectural and testable: an acceptance test asserts the complete workflow succeeds with AI disabled, and another asserts human fallback when a provider is unavailable. |
| **Parallel schema changes produced divergent migration heads.** Feature branches generated migrations independently. | Divergent heads are merged with an explicit merge revision rather than by renumbering files, preserving each branch's history. |
---

# CHAPTER THREE: PRODUCT EVALUATION AND OUTCOMES

This chapter presents the delivered system and the results obtained from it. Following the University's guidance, it reports what was built and what was measured without interpreting the meaning of those results.

All results in this chapter were produced by executing the delivered build. Test counts, timings, build output and the audit chain are taken from actual runs, and the interface figures are screenshots of the running application.

## 3.1 Developed System

SaloneFix is a web application for reporting, verifying, assigning, resolving and auditing public-service incidents in Freetown. It consists of a Python server exposing a versioned HTTP interface and a TypeScript single-page client, with a file-based relational database and private local media storage.

The delivered build implements the complete lifecycle under human authority. A resident submits a report; a moderator reviews it and either verifies it, rejects it, requests clarification, escalates it or links it to an existing incident; a verified report forms or joins an incident; the incident is assigned to one of three configured institutions; an officer of that institution accepts it, records progress and submits resolution evidence with photographs; a moderator reviews that evidence and approves or rejects closure; a resident may dispute a resolution, moving the case to a disputed state from which it can be reopened. Every material action writes an append-only audit event.

Four incident categories are seeded — roads and potholes, drainage and flooding, waste management, and public facilities — each configured to require photographic resolution evidence. Three institutions are configured: Freetown City Council, the Sierra Leone Roads Authority and Guma Valley Water Company. Five authenticated roles are implemented, together with an unauthenticated tracking view.

The build runs with `AI_ENABLED` and `WHATSAPP_ENABLED` both set to false. The application header and footer state this condition to the user on every screen.

## 3.2 System Features

**Table 3.1 Feature inventory of the delivered build**

| Feature | Status in the delivered build |
|---|---|
| Citizen registration and sign-in | Implemented. Public registration always produces a citizen account; the client cannot select a role |
| Report submission | Implemented. Category, description, location and optional photograph, with an idempotency key per submission |
| Location capture with fallback | Implemented. Device positioning classified as exact or approximate by accuracy, with a typed landmark fallback recorded as user-entered |
| Photograph attachment | Implemented. Validated by file signature, size-capped, metadata stripped, stored privately |
| Safe public tracking | Implemented. Status retrievable without exposure of other reporters' data or exact coordinates |
| Moderation queue and decisions | Implemented. Verify, reject, request clarification, merge and escalate, each requiring a written reason |
| Incident formation and linking | Implemented. Reports linked by moderator decision; linked reports marked merged and retained |
| Nearby-report candidates | Implemented as advisory. Candidates displayed to the moderator; no automatic linking |
| Institutional assignment | Implemented. One responsible institution per incident, with due date and officer acceptance |
| Officer progress tracking | Implemented. Institution-scoped visibility; progress expressed through status transitions |
| Resolution evidence and review | Implemented. Photographs attached to evidence records; approval refused where a category requires a photograph and none is attached |
| Dispute and reopening | Implemented. Resident dispute moves the incident to disputed; a reviewer can reopen with history preserved |
| Append-only audit trail | Implemented. Actor, timestamp, reason, previous and new state for every material action; auditor reads are themselves audited |
| Administration | Implemented. Staff and institution provisioning, with administrators unable to deactivate or demote themselves |
| Notifications | Implemented, in-app only. Material events create per-user notification records |
| Baseline metrics export | Implemented, read-only. Measures requiring human labelling are declared unavailable rather than estimated |
| AI recommendation module | **Not enabled.** Present as an adapter boundary and configuration flag, set to disabled |
| WhatsApp channel | **Not enabled.** Present as an adapter boundary and configuration flag, set to disabled |

## 3.3 System Interface

The figures below are screenshots of the running build. Two have been redacted: Figure 3.3 conceals a photograph of an identifiable person present in the development database, and Figure 3.6 conceals the names and telephone numbers of real registrants. The redactions are marked on the images.

![Sign-in interface with development personas](figures/fig-3-1-login.jpg)

**Figure 3.1 Sign-in interface with development personas.** Sign-in and citizen self-registration. The one-click persona panel appears only when the demonstration flag is enabled and is not present in a production configuration.

![Citizen reporting interface](figures/fig-3-2-citizen.jpg)

**Figure 3.2 Citizen reporting interface.** The four categories as labelled cards, a description field, location capture offering device positioning or a landmark description, and an explicitly optional photograph with a stated size limit and a notice that location and camera metadata are stripped automatically. The header states the operating phase: *Human-First Foundation (AI & WhatsApp Disabled)*.

![Moderation workspace](figures/fig-3-3-moderator.jpg)

**Figure 3.3 Moderation workspace.** Three columns: the original citizen evidence including coordinates and recorded precision; the operational context showing nearby reports within a radius and the open incident cases; and the decision panel, where a written justification is required before any of verify, create incident, merge, request clarification, escalate or reject can be recorded.

![Institutional operations workspace](figures/fig-3-4-officer.jpg)

**Figure 3.4 Institutional operations workspace.** An officer sees only their own institution's assigned cases. The detail pane shows the work order, location, due date, the linked citizen reports with their individual statuses — one verified, one merged — and the resolution evidence, annotated with the rule that the category requires at least one photograph of completed work before a moderator can approve the resolution.

![Independent governance and audit trail](figures/fig-3-5-auditor.jpg)

**Figure 3.5 Independent governance and audit trail.** The append-only record, filterable by case and entity, showing timestamp, actor with role, action, entity and the recorded human reason. The topmost entries are `AUDIT_ACCESSED` events, recording the auditor's own inspection of the log.

![System administration interface](figures/fig-3-6-admin.jpg)

**Figure 3.6 System administration interface.** Staff provisioning and the account register showing role, institution and status. Names and contact details are redacted. The footer states the phase and the accessibility target.

## 3.4 Testing Results

### 3.4.1 Server test execution

The backend suite was executed against the delivered build. **All 47 tests passed in 22.03 seconds.** No test was skipped and none failed.

**Table 3.2 Backend test execution results by module**

| Module | Tests | Result | Coverage area |
|---|---|---:|---|
| `test_acceptance_tc_suite.py` | 5 | All passed | Audit access, AI-disabled operation, provider-failure fallback, idempotency, location exposure |
| `test_auth.py` | 5 | All passed | Sign-in success and failure, citizen registration, profile retrieval, cross-origin configuration |
| `test_baseline_metrics.py` | 15 | All passed | Metrics authorisation, window handling, unavailable-measure declaration, workload attribution, audit completeness |
| `test_lifecycle_and_disputes.py` | 3 | All passed | Unauthorised status change, cross-institution refusal, complete lifecycle with dispute and audit |
| `test_moderation.py` | 2 | All passed | Moderation queue and verification, incident creation and duplicate merging |
| `test_notifications.py` | 2 | All passed | Notification creation on material events, per-user read restriction |
| `test_reports.py` | 6 | All passed | Submission, validation, location fallback, media acceptance and rejection, safe tracking |
| `test_security_and_admin.py` | 9 | All passed | Media authorisation, idempotency, role self-assignment, provisioning, pagination, rate limiting, citizen redaction |
| **Total** | **47** | **47 passed, 0 failed** | Execution time 22.03 s |

### 3.4.2 Acceptance case coverage

Fifteen acceptance cases are specified. Twelve are covered by individually named tests. Three — TC-008, TC-009 and TC-010 — have no individually named test; the behaviour they specify is exercised by the full-lifecycle integration test and by the end-to-end demonstration reported in Section 3.7, both of which pass.

**Table 3.3 Acceptance case coverage**

| Case | Specified behaviour | Named test | Result |
|---|---|---|---|
| TC-001 | Valid report submission | `test_tc_001_valid_report_submission` | Pass |
| TC-002 | Missing description | `test_tc_002_missing_description_validation_error` | Pass |
| TC-003 | Missing location | `test_tc_003_location_fallback` | Pass |
| TC-004 | Invalid media | `test_tc_004_invalid_media_upload_rejected`; `test_tc_004_valid_media_upload_sanitized` | Pass |
| TC-005 | Moderator verifies report | `test_tc_005_moderator_queue_and_verify`; `test_tc_005_safe_public_tracking` | Pass |
| TC-006 | Moderator merges duplicate | `test_tc_006_moderator_creates_incident_and_merges_duplicate` | Pass |
| TC-007 | Unauthorised status change | `test_tc_007_unauthorized_status_change_rejected` | Pass |
| TC-008 | Officer submits evidence | *No named test.* Exercised by `test_complete_demonstration_lifecycle_with_dispute_and_audit` and the demonstration script | Pass, indirectly |
| TC-009 | Citizen disputes resolution | *No named test.* Exercised as above | Pass, indirectly |
| TC-010 | Reviewer reopens case | *No named test.* Exercised as above | Pass, indirectly |
| TC-011 | Audit read access | `test_tc_011_audit_read_access_restricted_and_logged` | Pass |
| TC-012 | AI disabled | `test_tc_012_ai_disabled_complete_human_workflow_succeeds` | Pass |
| TC-013 | AI provider unavailable | `test_tc_013_future_ai_provider_unavailable_human_fallback` | Pass |
| TC-014 | Repeated submit request | `test_tc_014_repeated_submit_request_idempotency` | Pass |
| TC-015 | Public map access | `test_tc_015_public_map_access_exact_restricted_location_not_exposed` | Pass |

Coverage by named test is therefore **12 of 15 cases (80%)**, with the remaining three covered indirectly.

### 3.4.3 Client test execution and build

**Table 3.4 Frontend test execution results**

| Measure | Result |
|---|---|
| Test files | 3 (`src/api/client.test.ts`, `src/components/StatusBadge.test.tsx`, `src/pages/LoginView.test.tsx`) |
| Tests | 14 passed, 0 failed |
| Execution time | 13.02 s |
| Static analysis | oxlint completed with no warnings and no errors |

**Table 3.5 Production build output**

| Measure | Result |
|---|---|
| Build tool | Vite 8.3.0 with TypeScript project build |
| Modules transformed | 1,874 |
| HTML | 0.49 kB (0.32 kB compressed) |
| Stylesheet | 4.32 kB (1.52 kB compressed) |
| JavaScript | 329.49 kB (91.77 kB compressed) |
| Build time | 1.64 s |
| Result | Succeeded |

The compressed payload of approximately 94 kB is recorded here because it bears on usability over constrained mobile connections.

## 3.5 User Evaluation

**No participant evaluation was conducted, and no participant data is reported.**

The evaluation instruments were prepared and are listed in the appendices: an institutional questionnaire for Freetown City Council, the Sierra Leone Roads Authority, the Sierra Leone Road Safety Authority and Guma Valley Water Company; a resident questionnaire; and a usability instrument comprising scripted tasks against the running build, per-task success and timing records, and the ten-item System Usability Scale (Brooke, 1996). Formal requests for research support were submitted to the institutions through the University.

Participant sessions had not taken place at the time of writing. Accordingly, no task-completion rate, error count, task time or usability score is presented. Three measures defined in the project's evaluation protocol — correct-category rate, correct-routing rate and usability score — require adjudicated human labels or a survey instrument and therefore remain unmeasured. The metrics export built into the system declares these measures unavailable rather than estimating them, and this report does the same.

What was evaluated instead is reported in Sections 3.4 and 3.7: the functional correctness, authorisation, privacy, evidence and audit behaviour of the delivered build, measured by execution.

## 3.6 Comparative Evaluation of Verification Approaches

**The comparison specified in Objective 4 was not performed, and no comparative result is reported.**

Objective 4 commits the project to implementing and comparing three verification approaches against identical criteria. Their status in the delivered build is as follows.

**Human-only baseline.** The configuration exists and is the delivered build: the complete lifecycle operating with every automated component disabled, verified by the tests in Section 3.4. The instrumentation needed to measure it — a read-only metrics export over a defined window — is implemented and tested. The baseline itself was not measured, because measurement requires participant sessions that were not conducted (Section 3.5).

**AI-only model.** Not implemented. No classification model was integrated into the system, and no offline predictions were generated against a labelled evaluation set.

**Hybrid model.** Not implemented. The AI adapter exists in the architecture as a boundary and a configuration flag set to disabled; no recommendation has ever been produced for, or shown to, a moderator.

Consequently none of the measures named in Objective 4 — classification accuracy, precision, recall, false-positive rate, duplicate reduction, resolution-evidence rejection rate, verification confidence and moderator workload — is reported for any configuration, and **hypotheses H1 to H4 remain untested**.

Two reasons account for this, and they are different in kind. The first is ordinary: the project period ended before the work was reached. The second is methodological and would have applied regardless of time. A human-only baseline is only valid if it is measured before any moderator has seen a machine recommendation, because a moderator's unassisted judgement cannot be observed afterwards. Implementing the hybrid configuration ahead of the baseline would therefore have produced a comparison with no valid reference, and the project's own build rules prohibit enabling AI before the baseline is frozen. Reporting an estimated or partial comparison was rejected for the same reason the three human-labelled measures in Section 3.5 are declared unavailable rather than inferred.

One observation bearing on Objective 4 was recorded outside the delivered build and is noted here for completeness rather than as a result. In an offline trial using synthetic images, a zero-shot image-text model returned a confidence of 0.913 for the roads category on an image depicting nothing recognisable, while its independent absolute match score for the same pair was 0.001. The trial yields no performance figure, and no accuracy claim is made from it.

## 3.7 Summary of Outcomes

### 3.7.1 Lifecycle demonstration

The end-to-end demonstration script was executed against the delivered build. It completed an eleven-step lifecycle: two citizen reports submitted; moderator verification; incident creation; the second report merged into the incident as a duplicate; assignment to Freetown City Council; officer acceptance and transition to in-progress; resolution evidence submitted; a photograph attached to that evidence; moderator approval of the resolution; a citizen dispute; and moderator reopening of the case.

The run produced a **thirteen-event audit chain** with no gaps.

**Table 3.6 Audit chain from the demonstration lifecycle**

| # | Actor and role | Action | Recorded reason |
|---:|---|---|---|
| 1 | Citizen | `REPORT_SUBMITTED` | Citizen report submitted |
| 2 | Citizen | `REPORT_SUBMITTED` | Citizen report submitted |
| 3 | Moderator | `MODERATION_VERIFY` | Verified as hazardous road surface defect requiring immediate civil works |
| 4 | Moderator | `INCIDENT_CREATED` | Incident case created by moderator |
| 5 | Moderator | `MODERATION_MERGE` | Duplicate report for same physical crater at Kissy Road |
| 6 | Moderator | `INCIDENT_ASSIGNED` | Assigned to Freetown City Council |
| 7 | Officer | `ASSIGNMENT_ACCEPTED` | Assignment accepted |
| 8 | Officer | `INCIDENT_STATUS_IN_PROGRESS` | Assignment accepted by institution officer |
| 9 | Officer | `RESOLUTION_EVIDENCE_SUBMITTED` | Officer submitted resolution evidence for verification |
| 10 | Officer | `RESOLUTION_EVIDENCE_MEDIA_ATTACHED` | Officer attached photo evidence to resolution record |
| 11 | Moderator | `RESOLUTION_APPROVED` | Work completion report meets municipal road restoration criteria |
| 12 | Citizen | `RESOLUTION_DISPUTED` | The asphalt subsided and washed away during morning rainfall. The pothole is still open and hazardous |
| 13 | Moderator | `INCIDENT_REOPENED` | Citizen dispute verified with reported aggregate breakdown. Reopening case for road crew dispatch |

Every entry carries an identified actor, a role, a timestamp and a written human reason. The script reported the demonstration as passing with complete audit integrity.

Independently, the auditor interface was opened against the same database and displayed 46 events across all cases, including `AUDIT_ACCESSED` entries recording the auditor's own reads.

### 3.7.2 Summary

The delivered build implements the complete public-service reporting lifecycle under human authority, for four categories and three institutions, across five authenticated roles.

All 47 server tests and all 14 client tests pass. Static analysis is clean and the production build succeeds. Twelve of fifteen specified acceptance cases are covered by individually named tests, and the remaining three are exercised indirectly by an integration test and the demonstration script.

The demonstration completed an eleven-step lifecycle including duplicate merging, evidence-backed resolution, citizen dispute and reopening, producing a thirteen-event audit chain in which every entry carries an actor, a timestamp and a recorded reason.

Authorisation was verified at both role and object level, including refusal of cross-institution access and redaction of other reporters' data from citizen-facing responses. Media was verified as reachable only through an authenticated session or a signed, expiring link. Idempotency, rate limiting and the category evidence rule were verified by execution. Operation with artificial intelligence disabled, and continued human operation when an optional provider is unavailable, were each verified by a dedicated acceptance test.

Participant usability evaluation was not conducted. Three protocol measures requiring human labelling remain unmeasured and are declared as such. The three-way comparison of verification approaches required by Objective 4 was not performed, and hypotheses H1 to H4 remain untested.
---

## REFERENCES

African Development Bank (2025) *Sierra Leone – Digital Innovation for Government Efficiency and Sector Transformation (DIGEST)*. Available at: https://mapafrica.afdb.org/en/projects/46002-P-SL-GB0-003

Brooke, J. (1996) 'SUS: a "quick and dirty" usability scale', in Jordan, P.W., Thomas, B., Weerdmeester, B.A. and McClelland, I.L. (eds.) *Usability Evaluation in Industry*. London: Taylor & Francis, pp. 189–194.

Fung, A., Graham, M. and Weil, D. (2007) *Full Disclosure: The Perils and Promise of Transparency*. Cambridge: Cambridge University Press.

Goodchild, M.F. (2007) 'Citizens as sensors: the world of volunteered geography', *GeoJournal*, 69(4), pp. 211–221. Available at: https://doi.org/10.1007/s10708-007-9111-y

Kontokosta, C.E. and Hong, B. (2021) 'Bias in smart city governance: how socio-spatial disparities in 311 complaint behavior impact the fairness of data-driven decisions', *Sustainable Cities and Society*, 64, 102503. Available at: https://doi.org/10.1016/j.scs.2020.102503

Open Government Partnership (2021–2023) *Citizen Participation in Parliament (SL0030): Sierra Leone Action Plan 2021–2023*. Available at: https://www.opengovpartnership.org/members/sierra-leone/commitments/sl0030/

OWASP Foundation (no date) *Application Security Verification Standard (ASVS)*. Available at: https://owasp.org/www-project-application-security-verification-standard/

Peixoto, T. and Fox, J. (2016) 'When does ICT-enabled citizen voice lead to government responsiveness?', *IDS Bulletin*, 47(1), pp. 23–40. Available at: https://doi.org/10.19088/1968-2016.104

Sjoberg, F.M., Mellon, J. and Peixoto, T. (2017) 'The effect of bureaucratic responsiveness on citizen participation', *Public Administration Review*, 77(3), pp. 340–351. Available at: https://doi.org/10.1111/puar.12697

World Bank (2021) *Sierra Leone Digital Economy Diagnostic*. Available at: https://openknowledge.worldbank.org/entities/publication/1ef37484-3de5-553a-b58e-9867d6f146ed

World Bank (2026) *Strengthening Citizen Participation in Sierra Leone: A Policy and Institutional Roadmap*. Available at: https://documents.worldbank.org/en/publication/documents-reports/documentdetail/099022726040510797

World Wide Web Consortium (2024) *Web Content Accessibility Guidelines (WCAG) 2.2*. Available at: https://www.w3.org/TR/WCAG22/

### Technical documentation

Alembic (no date) *Alembic Documentation*. Available at: https://alembic.sqlalchemy.org/

FastAPI (no date) *FastAPI Documentation*. Available at: https://fastapi.tiangolo.com/

Pydantic (no date) *Pydantic Documentation*. Available at: https://docs.pydantic.dev/

React (no date) *React Documentation*. Available at: https://react.dev/

SQLAlchemy (no date) *SQLAlchemy 2.0 Documentation*. Available at: https://docs.sqlalchemy.org/

SQLite (no date) *SQLite Documentation*. Available at: https://www.sqlite.org/docs.html

Vite (no date) *Vite Documentation*. Available at: https://vite.dev/

Vitest (no date) *Vitest Documentation*. Available at: https://vitest.dev/

---

## APPENDICES

| Appendix | Contents | Status |
|---|---|---|
| **A** | Resident questionnaire — current reporting behaviour, device and connectivity, clarity of the submission flow, location capture, status tracking, review fairness and disputes, privacy, feedback channels. Includes participant information and consent page | Prepared |
| **B** | Institutional stakeholder questionnaire for FCC, SLRA, SLRSA and Guma Valley Water Company — intake channels, actionable reports, location, duplicates, jurisdiction and assignment, prioritisation, progress recording, resolution evidence, citizen feedback, records and oversight, privacy, roles, technology, views on automated assistance. Includes consent page, interview probes and response record | Prepared |
| **C** | Usability evaluation instrument — scripted tasks against the running build, per-task success and timing records, the ten-item System Usability Scale with its scoring rule, and post-test debrief | Prepared |
| **D** | Acceptance test case matrix — the fifteen specified cases with expected results and the named test implementing each (Table 3.3) | Included |
| **E** | Database schema — entities, keys and relationships (Table 2.5 and Figure 2.4) | Included |
| **F** | Selected source code — application factory, authorisation dependencies, the incident state-transition service, the media sanitiser and the audit service | To be attached |
| **G** | Test execution output — full backend and frontend test run logs and the lifecycle demonstration transcript | To be attached |
| **H** | Institutional request letters submitted through the University | Included |
| **I** | Data collection and model evaluation protocol — sequencing gate, open dataset register with licences, local sampling targets, labelling and adjudication procedure, storage and privacy rules, dataset splitting, baseline freezing and reporting rules | Prepared |
