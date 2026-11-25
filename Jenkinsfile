pipeline {
    agent any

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
                echo 'Stage 2: Setting up test environment and executing test suite...'
                sh '''
                    python3 -m venv venv || virtualenv venv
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
                    docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest .
                """
            }
        }

        stage('Deployment') {
            steps {
                echo 'Stage 4: Deploying container with SQLite data persistence and health check...'
                sh """
                    # Stop and remove existing container if running
                    docker stop ${APP_NAME} || true
                    docker rm ${APP_NAME} || true

                    # Run new container with persistent volume for SQLite database
                    docker run -d \\
                        --name ${APP_NAME} \\
                        --restart unless-stopped \\
                        -p ${HOST_PORT}:${CONTAINER_PORT} \\
                        -v task_data:/app/data \\
                        ${IMAGE_NAME}:latest

                    # Verify application health
                    echo 'Verifying application health...'
                    sleep 5
                    curl --fail http://localhost:${HOST_PORT}/health || exit 1
                    echo 'Deployment successful! Application is healthy.'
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
            echo 'CI/CD pipeline failed. Inspect logs above for details.'
        }
    }
}
