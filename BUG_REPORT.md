# Bug Report - Pretty Good AI Voice Agent Testing

**Generated:** 2026-02-16 02:59:13

## Executive Summary

- **Total Test Calls:** 2
- **Total Bugs Found:** 5
- **Average Bugs per Call:** 2.5

### Bugs by Severity

- **Critical:** 0
- **High:** 1
- **Medium:** 2
- **Low:** 2

## Test Coverage

- **Unique Scenarios Tested:** 2
- **Total Conversation Turns:** 29

### Scenarios Distribution

- edge_case_confusing: 1 call(s)
- scheduling: 1 call(s)


## Top Issues by Category

### Missing Confirmations (2 issues)

- **[HIGH]** Agent did not confirm which Thursday (there could be multiple Thursdays)
- **[MEDIUM]** Agent did not confirm patient's phone number for appointment reminder

### User Experience (2 issues)

- **[LOW]** Pharmacy confirmation was based on assumption rather than verification
- **[LOW]** Agent didn't ask about preferred contact method for appointment reminders

### Comprehension Failures (1 issues)

- **[MEDIUM]** Agent didn't acknowledge patient's initial confusion or help them clarify their needs proactively



## Detailed Bug List

### HIGH Priority

**BUG-001** - Missing Confirmations

- **Description:** Agent did not confirm which Thursday (there could be multiple Thursdays)
- **Evidence:** "Agent said 'Thursday at 3 PM' without specifying the date (e.g., 'Thursday, February 20th')"
- **Turn:** 13

### MEDIUM Priority

**BUG-002** - Comprehension Failures

- **Description:** Agent didn't acknowledge patient's initial confusion or help them clarify their needs proactively
- **Evidence:** "Patient was clearly confused: 'Or was it a refill I needed?' but agent just asked for name instead of helping clarify"
- **Turn:** 2

**BUG-004** - Missing Confirmations

- **Description:** Agent did not confirm patient's phone number for appointment reminder
- **Evidence:** "No request for contact information throughout the conversation"
- **Turn:** None

### LOW Priority

**BUG-003** - User Experience

- **Description:** Pharmacy confirmation was based on assumption rather than verification
- **Evidence:** "Patient said 'I think?' when mentioning CVS, but agent confirmed without double-checking"
- **Turn:** 11

**BUG-005** - User Experience

- **Description:** Agent didn't ask about preferred contact method for appointment reminders
- **Evidence:** "Conversation ended without discussing how patient wants to be reminded"
- **Turn:** 12



## Recommendations

### Recommendation 1: Conversation Flow

**Issue:** 2 missing confirmation issues

**Recommendation:** Implement mandatory confirmation steps for critical details (appointments, medications, personal info).

### Recommendation 2: Natural Language Understanding

**Issue:** 1 comprehension failures detected

**Recommendation:** Improve intent recognition and entity extraction. Consider adding more training examples for common patient phrasings.



## Appendix: Bug Analysis by Severity

### HIGH (1 issues)

- **Missing Confirmations**: Agent did not confirm which Thursday (there could be multiple Thursdays)

### MEDIUM (2 issues)

- **Comprehension Failures**: Agent didn't acknowledge patient's initial confusion or help them clarify their needs proactively
- **Missing Confirmations**: Agent did not confirm patient's phone number for appointment reminder

### LOW (2 issues)

- **User Experience**: Pharmacy confirmation was based on assumption rather than verification
- **User Experience**: Agent didn't ask about preferred contact method for appointment reminders



---

*This report was generated automatically from 2 test calls.*
