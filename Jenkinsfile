
pipeline {
    agent any

    triggers {
        githubPush()
    }

    environment {
        APP_NAME        = 'technova-task-manager'
        IMAGE_NAME      = 'technova-task-manager'
        IMAGE_TAG       = "${BUILD_NUMBER}"
        CONTAINER_PORT  = '5000'
        HOST_PORT       = '5000'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Stage 1: Checking out source code...'
                checkout scm
            }
        }

        stage('Test') {
            steps {
                echo 'Stage 2: Running Python test cases...'
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    python3 -m pytest -v
                '''
            }
        }

        stage('Docker Build') {
            steps {
                echo "Stage 3: Building Docker image ${IMAGE_NAME}:${IMAGE_TAG}..."
                sh """
                    docker build -t ${IMAGE_NAME}:${IMAGE_TAG} \
                                 -t ${IMAGE_NAME}:latest .
                """
            }
        }

        stage('Deployment') {
            steps {
                echo 'Stage 4: Deploying application...'
                sh """
                    # Remove old containers occupying port 5000
                    docker rm -f taskflow-app || true
                    docker rm -f ${APP_NAME} || true

                    # Deploy latest Docker image
                    docker run -d \
                        --name ${APP_NAME} \
                        --restart unless-stopped \
                        -p ${HOST_PORT}:${CONTAINER_PORT} \
                        -v task_data:/app/data \
                        ${IMAGE_NAME}:latest

                    # Wait for application startup
                    sleep 5

                    # Health check
                    echo 'Checking application health...'
                    curl --fail http://localhost:${HOST_PORT}/health

                    echo 'Deployment successful!'
                """
            }
        }
    }

    post {
        always {
            echo 'Pipeline execution finished.'
        }

        success {
            echo 'CI/CD pipeline passed successfully!'
        }

        failure {
            echo 'CI/CD pipeline failed. Check Console Output.'
        }
    }
}
