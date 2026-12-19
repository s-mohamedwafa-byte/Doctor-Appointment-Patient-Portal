# Member 2 — Phase 5 Documentation
## Doctor Appointment & Patient Portal

### 1. Overview

This document describes the implementation, testing, and evaluation of Member 2's assigned requirements.

### 2. Functional Requirements

#### FR-05: Browse Doctors
- Patients can view a list of registered active doctors.
- Doctor names, specializations, and descriptions are displayed.
- Doctors are displayed in alphabetical order.

#### FR-06: Search Doctors
- Patients can search for doctors by name or specialization.
- Search results display matching doctors.
- The search uses parameterized SQL queries.

#### FR-07: View Doctor Details
- Patients can view a selected doctor's details.
- The page displays the doctor's name, specialization, contact information, and description.
- Patients can navigate to available slots and appointment booking.

#### FR-08: View Available Slots
- Patients can view available appointment dates and times.
- Available slots are displayed in chronological order.
- Unavailable slots are excluded.
- A message is displayed when no available slots exist.

### 3. Automated Testing

Six automated tests were added in:

`tests/test_doctor_features.py`

| Test | Description |
|---|---|
| test_browse_doctors | Checks doctor listing |
| test_search_doctors | Checks doctor search |
| test_doctor_details | Checks doctor details |
| test_doctor_not_found | Checks invalid doctor IDs |
| test_doctor_available_slots | Checks available slots |
| test_doctor_without_available_slots | Checks empty availability |

The shared test configuration was updated in `tests/conftest.py` to use an isolated temporary database.

**Result:** 10 tests passed (including 4 existing tests).

### 4. Performance Testing — NFR-01

Locust was used to simulate concurrent users accessing MediPortal.

Test configuration:
- Concurrent users: 50
- Spawn rate: 5 users per second
- Test duration: Approximately 2 minutes

Results:
- Total requests: 4,381
- Failed requests: 0
- Average response time: 6.11 ms
- 95th percentile response time: 9 ms
- Maximum response time: 343 ms

**Result:** The measured response time met the requirement of keeping at least 95% of requests below 3 seconds.

### 5. Usability Testing — NFR-04

Five participants tested the application.

Each participant attempted to:
1. Register a patient account.
2. Search for a doctor by specialization.
3. Book an available appointment.

Results:

| Participant | Result |
|---|---|
| P1 | Pass |
| P2 | Pass |
| P3 | Pass |
| P4 | Pass |
| P5 | Pass |

Successful participants: 5 out of 5.

Success rate: 100%.

**Result:** The usability target of at least 4 successful participants out of 5 was achieved.

### 6. Evidence

Performance and usability screenshots are stored in:

- `screenshots/member2/performance/`
- `screenshots/member2/usability/`

### 7. Conclusion

Member 2 implemented and tested the assigned doctor browsing, searching, details, and availability features.

All six new doctor-related automated tests passed, and the recorded performance and usability results met their respective targets.