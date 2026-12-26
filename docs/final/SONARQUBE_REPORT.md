# Final Sprint — SonarQube Quality and Technical Debt Report

**Project:** RescueBite — Neighborhood Surplus Food Market  
**Team:** 13  
**Analysis Branch:** `develop`  
**Tool:** SonarQube Cloud  
**Analysis Date:** 26 December 2026  
**Prepared by:** Tuğçe Ertem — QA & Test Automation  
**DevOps Integration:** Azra Dostbil

## 1. Overview

This report presents the static code analysis results of the RescueBite project during the Final Sprint.

SonarQube Cloud was integrated into the GitHub Actions CI workflow to evaluate code quality, security, reliability, maintainability, technical debt, test coverage, and code duplication.

The analysis was performed on the `develop` branch. The configured Quality Gate passed successfully.

**SonarQube Project:** [RescueBite on SonarQube Cloud](https://sonarcloud.io/project/overview?id=azra-428_rescuebite-surplus-food-market)

## 2. Overall Analysis Results

| Metric | Result |
|---|---|
| Quality Gate | Passed |
| Code Coverage | 93.0% |
| Code Duplications | 0.0% |
| Open Issues (displayed filters) | 0 |
| Analyzed Lines of Code | 533 |
| Maintainability Rating | A |
| Reliability Rating | A |
| Technical Debt | 0 |
| Technical Debt Ratio | 0.0% |
| Security Hotspots | 0 |

The analysis results indicate that the project satisfies the configured SonarQube Quality Gate conditions.

The reported 93.0% coverage is also above the project's minimum automated test coverage requirement of 50%.

## 3. Maintainability and Technical Debt Assessment

Maintainability measures how easily the analyzed code can be understood, modified, and maintained.

The SonarQube Measures dashboard reported the following results:

| Maintainability Metric | Result |
|---|---|
| Maintainability Rating | A |
| Maintainability Issues | 0 |
| Technical Debt | 0 |
| Technical Debt Ratio | 0.0% |
| Effort to Reach Rating A | 0 |

The Maintainability Rating of A indicates a favorable maintainability assessment according to SonarQube's configured rules.

The reported technical debt of zero means that SonarQube did not identify remediation effort for maintainability issues in the analyzed code.

However, these results do not guarantee that the application has no functional defects or future maintenance requirements.

## 4. Reliability and Security Assessment

### 4.1 Reliability

Reliability analysis evaluates potential defects that may affect the correct operation of the software.

| Reliability Metric | Result |
|---|---|
| Reliability Rating | A |
| Reliability Issues | 0 |
| Reliability Remediation Effort | 0 |

The analyzed code received a Reliability Rating of A, with no reported reliability issues.

### 4.2 Security

Security analysis identifies potential security-related problems and security hotspots requiring further review.

| Security Metric | Result |
|---|---|
| Security Hotspots | 0 |
| Security Hotspots Rating | A |
| Security Hotspots Reviewed | 100% |

SonarQube reported zero security hotspots and an A rating for the security hotspot assessment.

These findings represent the results of automated static analysis. They do not replace security testing, authentication testing, or manual code review.

## 5. Code Coverage and Duplication

### 5.1 Test Coverage

The overall code coverage reported by SonarQube was **93.0%**.

This result exceeds the minimum 50% coverage threshold established for the project.

Automated tests are executed through GitHub Actions, and coverage information is supplied to SonarQube.

Coverage measures how much of the instrumented code is exercised by automated tests. It does not, by itself, establish that all business requirements or user interface workflows have been verified.

### 5.2 Code Duplication

The SonarQube dashboard reported **0.0% duplicated code**.

This indicates that the analysis did not detect duplicated code blocks under the configured duplication rules.

## 6. Analysis Warning and Limitations

During the analysis, SonarQube displayed one configuration warning.

The warning stated that Python versions 3.10 through 3.15 were assumed as the default compatibility range.

A more precise Python version can be specified using the following SonarQube configuration property:

`sonar.python.version`

This warning did not prevent the analysis from completing or the Quality Gate from passing.

The reported metrics apply to the files included in the configured SonarQube analysis scope. Static analysis results should be considered alongside automated integration tests, E2E tests, and manual functional testing.

## 7. Evidence and References

The following evidence screenshots are stored in `docs/final/evidence/`.

### 7.1 SonarQube Overview

Shows the successful Quality Gate, overall code coverage, reported issues, and duplication results.

![SonarQube Overview](evidence/SONARQUBE_OVERVIEW.webp)

### 7.2 SonarQube Issues

Shows the issue results for the selected analysis branch and filters.

![SonarQube Issues](evidence/SONARQUBE_ISSUES.webp)

### 7.3 Analysis Warning

Documents the Python version configuration warning displayed by SonarQube.

![SonarQube Analysis Warning](evidence/SONARQUBE_WARNING.webp)

### 7.4 Additional References

- [SonarQube Overview](https://sonarcloud.io/project/overview?id=azra-428_rescuebite-surplus-food-market)
- [SonarQube Measures](https://sonarcloud.io/component_measures?id=azra-428_rescuebite-surplus-food-market)
- [SonarQube Issues](https://sonarcloud.io/project/issues?id=azra-428_rescuebite-surplus-food-market)
- [GitHub Actions CI](https://github.com/azra-428/rescuebite-surplus-food-market/actions)
- [Final QA Evidence Pull Request #99](https://github.com/azra-428/rescuebite-surplus-food-market/pull/99)

## 8. Conclusion

The RescueBite Final Sprint SonarQube analysis successfully passed the configured Quality Gate.

The project achieved 93.0% overall code coverage, 0.0% code duplication, an A maintainability rating, an A reliability rating, and zero reported technical debt.

No maintainability or reliability issues and no security hotspots were reported in the analyzed code.

The only observed analysis warning concerned the Python compatibility version configuration and did not affect the Quality Gate result.

Overall, the results provide positive static code quality evidence for the Final Sprint. Automated test results, functional verification, and project acceptance documentation remain complementary parts of the software quality assessment.
