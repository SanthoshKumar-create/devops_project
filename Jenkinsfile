pipeline {
    agent any
    options { timestamps(); disableConcurrentBuilds() }

    environment {
        IMAGE_NAME = 'YOUR_DOCKERHUB_USERNAME/python-devops-app'
        K8S_NAMESPACE = 'default'
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Install Dependencies and Test') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    pytest -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}"
                    sh 'docker build -t $IMAGE_NAME:$IMAGE_TAG .'
                }
            }
        }

        stage('Push Image to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push "$IMAGE_NAME:$IMAGE_TAG"
                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([file(
                    credentialsId: 'eks-kubeconfig',
                    variable: 'KUBECONFIG_FILE'
                )]) {
                    sh '''
                        export KUBECONFIG="$KUBECONFIG_FILE"
                        kubectl apply -n "$K8S_NAMESPACE" -f k8s/configmap.yaml
                        kubectl apply -n "$K8S_NAMESPACE" -f k8s/deployment.yaml
                        kubectl apply -n "$K8S_NAMESPACE" -f k8s/service.yaml
                        kubectl set image deployment/python-app python-app="$IMAGE_NAME:$IMAGE_TAG" -n "$K8S_NAMESPACE"
                        kubectl rollout status deployment/python-app -n "$K8S_NAMESPACE" --timeout=180s
                        kubectl rollout status deployment/nginx -n "$K8S_NAMESPACE" --timeout=180s
                        kubectl get pods,svc -n "$K8S_NAMESPACE"
                    '''
                }
            }
        }
    }

    post {
        success { echo 'CI/CD pipeline completed successfully!' }
        failure { echo 'Pipeline failed. Check the stage logs above.' }
        always { sh 'docker image prune -f || true' }
    }
}
