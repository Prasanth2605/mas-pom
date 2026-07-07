pipeline {
    agent any

    options {
        timestamps()
    }

    stages {
        stage('Install dependencies') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python -m venv .venv'
                        sh '. .venv/bin/activate && pip install -r requirements.txt'
                        sh '. .venv/bin/activate && playwright install --with-deps chromium'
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
                script {
                    if (isUnix()) {
                        sh '. .venv/bin/activate && pytest'
                    } else {
                        bat '.venv\\Scripts\\pytest'
                    }
                }
            }
        }
    }

    post {
        always {
            // Requires the "Allure Jenkins Plugin" and an "Allure Commandline"
            // tool named to match below configured under Manage Jenkins > Tools.
            allure includeProperties: false,
                   jdk: '',
                   results: [[path: 'reports/allure-results']]
        }
    }
}
