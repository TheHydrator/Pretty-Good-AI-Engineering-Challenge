# Bug Report - Pretty Good AI Voice Agent Testing

**Generated:** 2026-02-15 23:16:28

## Executive Summary

- **Total Test Calls:** 8
- **Total Bugs Found:** 9
- **Average Bugs per Call:** 1.12

### Bugs by Severity

- **Critical:** 0
- **High:** 3
- **Medium:** 5
- **Low:** 1

## Test Coverage

- **Unique Scenarios Tested:** 8
- **Total Conversation Turns:** 88

### Scenarios Distribution

- scheduling: 1 call(s)
- edge_case_urgent: 1 call(s)
- edge_case_technical: 1 call(s)
- edge_case_complex: 1 call(s)
- cancellation: 1 call(s)
- refill: 1 call(s)
- rescheduling: 1 call(s)
- insurance: 1 call(s)


## Top Issues by Category

### Incorrect Responses (3 issues)

- **[HIGH]** The agent incorrectly refers to 'Rohit' and 'license Pro' which are not relevant to the conversation.
- **[HIGH]** The agent incorrectly refers to 'license Pro' instead of 'Lisinopril'.
- **[HIGH]** The agent incorrectly refers to 'lucida pearl' instead of 'Lisinopril'.

### Awkward Phrasing (2 issues)

- **[MEDIUM]** The phrase 'Got it, Rohit to help you all need your date of birth' is awkward and confusing.
- **[MEDIUM]** The phrase 'how often do you take within a pearl' is awkward and unclear.

### Missing Confirmations (2 issues)

- **[MEDIUM]** The agent does not confirm the medication name and dosage before proceeding with the refill.
- **[MEDIUM]** The agent does not confirm the patient's last refill date or the number of days left before proceeding.

### User Experience (1 issues)

- **[MEDIUM]** The conversation flow is poor with excessive repetition and lack of clarity.

### Policy Violations (1 issues)

- **[LOW]** The agent accepts an incorrect date of birth for 'demo purposes', which could be a potential policy violation.



## Detailed Bug List

### HIGH Priority

**BUG-001** - Incorrect Responses

- **Description:** The agent incorrectly refers to 'Rohit' and 'license Pro' which are not relevant to the conversation.
- **Evidence:** "Turn 3 - Agent: Got it, Rohit to help you all need your date of birth."
- **Turn:** 3

**BUG-002** - Incorrect Responses

- **Description:** The agent incorrectly refers to 'license Pro' instead of 'Lisinopril'.
- **Evidence:** "Turn 13 - Agent: Got it. When did you last have your license Pro refilled?"
- **Turn:** 13

**BUG-003** - Incorrect Responses

- **Description:** The agent incorrectly refers to 'lucida pearl' instead of 'Lisinopril'.
- **Evidence:** "Turn 15 - Agent: Thanks how many days of lucida pearl. Do you have left?"
- **Turn:** 15

### MEDIUM Priority

**BUG-004** - Awkward Phrasing

- **Description:** The phrase 'Got it, Rohit to help you all need your date of birth' is awkward and confusing.
- **Evidence:** "Turn 3 - Agent: Got it, Rohit to help you all need your date of birth."
- **Turn:** 3

**BUG-005** - Awkward Phrasing

- **Description:** The phrase 'how often do you take within a pearl' is awkward and unclear.
- **Evidence:** "Turn 11 - Agent: What's the dosage and how often do you take within a pearl?"
- **Turn:** 11

**BUG-006** - Missing Confirmations

- **Description:** The agent does not confirm the medication name and dosage before proceeding with the refill.
- **Evidence:** "Turn 12 - Patient: I take Lisinopril 10 mg once a day. Thank you for helping me with this!"
- **Turn:** 12

**BUG-007** - Missing Confirmations

- **Description:** The agent does not confirm the patient's last refill date or the number of days left before proceeding.
- **Evidence:** "Turn 16 - Patient: I have about 5 days left of my Lisinopril. Thank you for processing the refill!"
- **Turn:** 16

**BUG-008** - User Experience

- **Description:** The conversation flow is poor with excessive repetition and lack of clarity.
- **Evidence:** "Turn 9 - Agent: Got it. Can you tell me the name of the medication? You need refilled?"
- **Turn:** 9

### LOW Priority

**BUG-009** - Policy Violations

- **Description:** The agent accepts an incorrect date of birth for 'demo purposes', which could be a potential policy violation.
- **Evidence:** "Turn 5 - Agent: I noticed your birthday doesn't matter records, but for demo purposes, I'll accept it."
- **Turn:** 5



## Recommendations



## Appendix: Bug Analysis by Severity

### HIGH (3 issues)

- **Incorrect Responses**: The agent incorrectly refers to 'Rohit' and 'license Pro' which are not relevant to the conversation.
- **Incorrect Responses**: The agent incorrectly refers to 'license Pro' instead of 'Lisinopril'.
- **Incorrect Responses**: The agent incorrectly refers to 'lucida pearl' instead of 'Lisinopril'.

### MEDIUM (5 issues)

- **Awkward Phrasing**: The phrase 'Got it, Rohit to help you all need your date of birth' is awkward and confusing.
- **Awkward Phrasing**: The phrase 'how often do you take within a pearl' is awkward and unclear.
- **Missing Confirmations**: The agent does not confirm the medication name and dosage before proceeding with the refill.
- **Missing Confirmations**: The agent does not confirm the patient's last refill date or the number of days left before proceeding.
- **User Experience**: The conversation flow is poor with excessive repetition and lack of clarity.

### LOW (1 issues)

- **Policy Violations**: The agent accepts an incorrect date of birth for 'demo purposes', which could be a potential policy violation.



---

*This report was generated automatically from 8 test calls.*
