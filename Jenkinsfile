
pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'vishwaveera24/aws-devops-api'
        EC2_HOST = '52.66.17.133'
    }

    stages {
        stage('Checkout Code') {
            steps {
                checkout scm
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    python3 -m venv jenkins-venv
                    . jenkins-venv/bin/activate
                    pip install fastapi httpx pytest
                    python -m pytest -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t $DOCKER_IMAGE:latest .'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push $DOCKER_IMAGE:latest
                        docker logout
                    '''
                }
            }
        }

        stage('Deploy with Automatic Rollback') {
            steps {
                sshagent(credentials: ['ec2-ssh-key']) {
                    sh '''
                        ssh -o StrictHostKeyChecking=no ubuntu@$EC2_HOST '
                            set -e

                            IMAGE="vishwaveera24/aws-devops-api:latest"
                            OLD_IMAGE=""

                            if sudo docker inspect devops-api >/dev/null 2>&1; then
                                OLD_IMAGE=$(sudo docker inspect --format="{{.Config.Image}}" devops-api)
                            fi

                            echo "Previous image: $OLD_IMAGE"

                            sudo docker pull "$IMAGE"

                            if [ -n "$OLD_IMAGE" ]; then
                                sudo docker tag "$OLD_IMAGE" vishwaveera24/aws-devops-api:rollback
                            fi

                            sudo docker rm -f devops-api 2>/dev/null || true

                            sudo docker run -d \
                                --name devops-api \
                                -p 80:8000 \
                                --restart unless-stopped \
                                "$IMAGE"

                            sleep 15

                            if sudo docker inspect --format="{{.State.Health.Status}}" devops-api | grep -q healthy; then
                                echo "New deployment is healthy!"
                            else
                                echo "Deployment failed. Rolling back..."

                                sudo docker rm -f devops-api || true

                                if sudo docker image inspect rollback-image:previous >/dev/null 2>&1; then
                                    sudo docker run -d \
                                        --name devops-api \
                                        -p 80:8000 \
                                        --restart unless-stopped \
                                        vishwaveera24/aws-devops-api:rollback

                                    echo "Previous version restored."
                                else
                                    echo "No previous image available for rollback."
                                    exit 1
                                fi

                                exit 1
                            fi
                        '
                    '''
                }
            }
        }
    }
}
