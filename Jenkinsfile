pipeline {
    agent any
    options {
        skipDefaultCheckout(true)
        timeout(time: 15, unit: 'MINUTES')
    }
    stages {
        stage('Install') {
            steps {
                deleteDir()
                checkout scm
                sh 'python3 -m venv .venv'
                sh '.venv/bin/python -m pip install -e ".[dev,documents,protocol,ui,reports]"'
                // Provision Linux OS libraries on the agent separately: playwright install-deps chromium.
                sh '.venv/bin/python -m playwright install chromium'
            }
        }
        stage('Validate') {
            steps {
                sh '.venv/bin/python scripts/check_template.py'
                sh '.venv/bin/ruff check .'
            }
        }
        stage('Demo regression') {
            parallel {
                stage('Local regression') {
                    steps {
                        sh '.venv/bin/python -m pytest automation/tests/api automation/tests/protocol tests --ignore=tests/test_playwright_integration.py --run-protocol --junitxml=artifacts/junit.xml --results-json=artifacts/results.json'
                        sh '.venv/bin/python scripts/check_gate.py artifacts/results.json CAT-001 CAT-002 CAT-003 CAT-004 CAT-005 CAT-006 CAT-007 CAT-008 PROTO-001'
                    }
                }
                stage('Playwright UI') {
                    steps {
                        sh '''.venv/bin/python -m pytest automation/tests/ui tests/test_playwright_integration.py \
                            --run-ui --browser chromium --tracing retain-on-failure --screenshot only-on-failure \
                            --output artifacts/ui/chromium/playwright --junitxml=artifacts/ui/chromium/junit.xml \
                            --results-json=artifacts/ui/chromium/results.json --alluredir=artifacts/ui/chromium/allure-results'''
                        sh '.venv/bin/python scripts/check_gate.py artifacts/ui/chromium/results.json UI-001'
                    }
                }
            }
        }
    }
    post {
        always {
            junit allowEmptyResults: false, testResults: 'artifacts/**/junit.xml'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'artifacts/**'
        }
    }
}
