pipeline {
    // Runs on any agent with Python 3 + root/sudo (for playwright --with-deps).
    // If your agents lack root, use the official Playwright image instead
    // (requires the "Docker Pipeline" plugin). Keep the image tag in step with
    // the playwright version pip installs, and drop --with-deps below:
    //
    //   agent { docker { image 'mcr.microsoft.com/playwright/python:v1.48.0-jammy' } }
    agent any

    options {
        timestamps()
    }

    parameters {
        // Exported to the build as an environment variable; read by config.py.
        choice(name: 'ENV', choices: ['prod', 'staging'], description: 'Target environment')
    }

    stages {
        stage('Install dependencies') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python -m venv .venv'
                        sh '. .venv/bin/activate && pip install -r requirements.txt'
                        // --with-deps needs root (apt-get). Non-root agents must
                        // already have Chromium's system libraries installed.
                        sh '''
                            . .venv/bin/activate
                            if [ "$(id -u)" = "0" ]; then
                                playwright install --with-deps chromium
                            else
                                playwright install chromium
                            fi
                        '''
                    } else {
                        bat 'python -m venv .venv'
                        bat '.venv\\Scripts\\pip install -r requirements.txt'
                        bat '.venv\\Scripts\\playwright install chromium'
                    }
                }
            }
        }

        stage('Run tests') {
            steps {
                echo "Running tests against ENV=${params.ENV}"
                script {
                    if (isUnix()) {
                        sh '. .venv/bin/activate && pytest --junitxml=reports/junit.xml'
                    } else {
                        bat '.venv\\Scripts\\pytest --junitxml=reports\\junit.xml'
                    }
                }
            }
        }
    }

    post {
        always {
            // Pass/fail trends in Jenkins' built-in test results view.
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'

            // Requires the "Allure Jenkins Plugin" and an "Allure Commandline"
            // tool configured under Manage Jenkins > Tools.
            allure includeProperties: false,
                   jdk: '',
                   results: [[path: 'reports/allure-results']]
        }
        cleanup {
            // Requires the "Workspace Cleanup" plugin. Runs after reports are archived.
            cleanWs()
        }
    }
}
