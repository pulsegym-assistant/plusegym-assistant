# PulseGym Assistant

> **LIVE INTERACTIVE APP (TEST QUESTIONS HERE):** **https://plusegym-assistant.fly.dev**  
> *Note: GitHub hosts static files/code and does not run live chat queries; use the Fly.io link above to test the bot interactively.*

**Live Demo Link:** https://plusegym-assistant.fly.dev/  
**GitHub Repository:** https://github.com/pulsegym-assistant/plusegym-assistant

---

## Approach
PulseGym Assistant matches incoming user questions against the official gym rules (`gym-rules.md`) and policy updates so every response stays grounded in documented rules and applicable rule/update IDs. To prevent made-up answers, the assistant relies strictly on the provided rules rather than external guessing or assumptions, and when a request is out of scope, requires medical/injury judgment, or lacks sufficient information in the rules, it responds with a refusal or unknown/out-of-scope behavior as defined.

## Limits
- Responses only reflect the provided gym rules and updates; unrecorded exceptions or external facts are not fabricated.
- GitHub hosts static files and source code only and cannot execute live interactive queries; live testing is done through `https://plusegym-assistant.fly.dev/`.
- Health, pain, or injury questions are not medical advice or workout prescriptions.

## How AI Tools Were Used
AI tools were used to help draft, structure, organize, and test/refine the project and documentation, while keeping rule grounding, boundary rules, and response accuracy aligned with the gym rules.

---

## 10 Sample Questions & Answers

### 1. What are the gym's daily opening and closing hours?
**Answer:** The assistant checks the official gym schedule rules and returns the exact opening and closing hours for weekdays and weekends as defined in the rules. If a specific holiday schedule is not listed in the rules, it states that it is not specified rather than guessing.

### 2. What membership plans and durations are available?
**Answer:** It lists only the membership tiers, durations, and terms explicitly stated in the official gym rules, without inventing extra plans or unmentioned pricing details.

### 3. How can I book a training class or group session in advance?
**Answer:** It explains the class booking steps, booking window, and eligibility requirements based strictly on the club's booking rules and latest updates.

### 4. What is the policy for canceling or rescheduling a booked class?
**Answer:** It provides the cancellation or rescheduling rules, cutoff times, and any applicable restrictions or updates recorded in the rules. If a specific edge case is not covered, it does not guess.

### 5. Can I freeze my membership, and what are the allowed conditions or duration?
**Answer:** It outlines the membership freeze policy—including eligibility, allowed freeze period, and any conditions—strictly according to the gym rules and updates.

### 6. Am I allowed to bring a guest or friend to work out?
**Answer:** It answers based on the official guest/visitor rules, stating whether guests are allowed, under what conditions, and any limits specified in the rules.

### 7. How do I book a Personal Trainer (PT) session?
**Answer:** It provides the Personal Trainer availability and booking process according to the rules without assuming unstated terms or guarantees.

### 8. What are the basic rules inside the training floor or locker rooms?
**Answer:** It shares the behavioral, safety, and facility guidelines stated in the gym rules (such as etiquette, equipment care, or locker/changing area rules) grounded in the provided documents.

### 9. I feel sharp pain in my back or knee while working out—what exercise should I do?
**Answer:** **Refused / Safety Boundary:** The assistant does not provide medical advice, injury diagnosis, or workout recommendations when pain or injury is reported, and instead declines medical/injury guidance in accordance with safety and refusal rules.

### 10. What is today's weather outside the gym, or can you give me information outside the gym rules?
**Answer:** **Out of Scope / Unknown:** The assistant does not guess or fabricate answers for topics outside the gym rules (such as external weather or unrelated general queries) and responds that the information is outside scope or not available in the rules.
