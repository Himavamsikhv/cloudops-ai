pipeline {
    agent any
    options {
        disableConcurrentBuilds()
    }
    environment {
        PATH = "${env.HOME}/.docker/bin:/opt/homebrew/bin:${env.PATH}"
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
        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    kind load docker-image cloudops-ai:ci-${BUILD_NUMBER} --name cloudops-ai
                    kubectl set image --local -f k8s/deployment.yaml cloudops-ai=cloudops-ai:ci-${BUILD_NUMBER} -o yaml > deployment-rendered.yaml
                    kubectl --context kind-cloudops-ai apply -f deployment-rendered.yaml
                    kubectl --context kind-cloudops-ai apply -f k8s/service.yaml
                    kubectl --context kind-cloudops-ai rollout status deployment/cloudops-ai --timeout=180s
                '''
            }
        }
    }
}
