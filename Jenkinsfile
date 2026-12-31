pipeline {
    agent any

    environment {
        PATH = "${env.HOME}/.docker/bin:${env.PATH}"
    }

    stages {
        stage('Build Docker Image') {
            steps {
                sh 'docker build -t cloudops-ai:ci-${BUILD_NUMBER} .'
            }
        }

        stage('Run Automated Tests') {
            steps {
                sh 'docker run --rm cloudops-ai:ci-${BUILD_NUMBER} python -m pytest -q'
            }
        }
    }
}

