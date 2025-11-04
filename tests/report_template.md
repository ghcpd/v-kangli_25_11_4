# Task Loop Test Report Template

## Summary
- Date: {{DATE}}
- Commit: {{COMMIT_SHA}}
- Branch: {{BRANCH}}
- Executor: {{USER}}

## Environment
- Python Version: {{PYTHON_VERSION}}
- Platform: {{PLATFORM}}
- Dependencies Hash: {{REQUIREMENTS_HASH}}

## Test Results
| Category | Total | Passed | Failed | Skipped | Duration |
|----------|-------|--------|--------|---------|----------|
| Unit     | {{UNIT_TOTAL}} | {{UNIT_PASSED}} | {{UNIT_FAILED}} | {{UNIT_SKIPPED}} | {{UNIT_DURATION}} |
| Integration | {{INT_TOTAL}} | {{INT_PASSED}} | {{INT_FAILED}} | {{INT_SKIPPED}} | {{INT_DURATION}} |
| Overall  | {{ALL_TOTAL}} | {{ALL_PASSED}} | {{ALL_FAILED}} | {{ALL_SKIPPED}} | {{ALL_DURATION}} |

## Detailed Failures
```text
{{FAILURE_LOGS}}
```

## Performance Metrics
| Metric | Value |
|--------|-------|
| Avg Edit Process Time (ms) | {{AVG_EDIT_MS}} |
| Max Edit Process Time (ms) | {{MAX_EDIT_MS}} |
| Conflict Detection Time (ms) | {{CONFLICT_DETECT_MS}} |

## Artifacts
- Coverage Report: {{COVERAGE_PATH}}
- SocketIO Traffic Log: {{SOCKET_LOG_PATH}}
- Data Snapshot: {{DATA_SNAPSHOT_PATH}}

## Notable Observations
- {{OBSERVATION_1}}
- {{OBSERVATION_2}}

## Recommended Actions
1. {{ACTION_ITEM_1}}
2. {{ACTION_ITEM_2}}

---
Generated using Task Loop test template.
