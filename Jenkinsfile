
pipeline {
    agent any

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        DOCKER_EXE = 'C:\\Users\\Lenovo\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin\\docker.exe'
        AZ_EXE = 'C:\\Program Files\\Microsoft SDKs\\Azure\\CLI2\\wbin\\az.cmd'
        PYTHON_EXE = 'C:\\Users\\Lenovo\\AppData\\Local\\Programs\\Python\\Python313\\python.exe'
        IMAGE = 'farishtakhan/phishguard-ai'
        RESOURCE_GROUP = 'rg-phishguard-cicd'
        WEB_APP = 'phishguard-container-farishta-2026'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                bat '''
                "%DOCKER_EXE%" build -t %IMAGE%:%BUILD_NUMBER% .
                '''
            }
        }

        stage('Test Application') {
            steps {
                bat '''
                "%DOCKER_EXE%" run --rm --entrypoint python %IMAGE%:%BUILD_NUMBER% -m compileall -q app.py src
                '''
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    bat '''
                    @echo off
                    echo %DOCKER_TOKEN% | "%DOCKER_EXE%" login -u "%DOCKER_USER%" --password-stdin
                    "%DOCKER_EXE%" push %IMAGE%:%BUILD_NUMBER%
                    "%DOCKER_EXE%" tag %IMAGE%:%BUILD_NUMBER% %IMAGE%:latest
                    "%DOCKER_EXE%" push %IMAGE%:latest
                    "%DOCKER_EXE%" logout
                    '''
                }
            }
        }

        stage('Deploy to Azure') {
            steps {
                withCredentials([file(
                    credentialsId: 'azure-service-principal',
                    variable: 'AZURE_CREDENTIALS'
                )]) {
                    script {
                        def azure = new groovy.json.JsonSlurperClassic().parseText(
                            readFile(file: env.AZURE_CREDENTIALS)
                        )

                        withEnv([
                            "AZURE_APP_ID=${azure.clientId}",
                            "AZURE_PASSWORD=${azure.clientSecret}",
                            "AZURE_TENANT=${azure.tenantId}",
                            "AZURE_SUBSCRIPTION=${azure.subscriptionId}"
                        ]) {
                            bat '''
                            @echo off
                            "%AZ_EXE%" login --service-principal -u "%AZURE_APP_ID%" -p "%AZURE_PASSWORD%" --tenant "%AZURE_TENANT%"
                            "%AZ_EXE%" account set --subscription "%AZURE_SUBSCRIPTION%"
                            "%AZ_EXE%" webapp config container set --name "%WEB_APP%" --resource-group "%RESOURCE_GROUP%" --docker-custom-image-name "%IMAGE%:%BUILD_NUMBER%" --docker-registry-server-url "https://index.docker.io"
                            "%AZ_EXE%" webapp config appsettings set --name "%WEB_APP%" --resource-group "%RESOURCE_GROUP%" --settings WEBSITES_PORT=8080
                            "%AZ_EXE%" webapp restart --name "%WEB_APP%" --resource-group "%RESOURCE_GROUP%"
                            "%AZ_EXE%" logout
                            '''
                        }
                    }
                }
            }
        }
    }

    post {
        always {
            echo 'Jenkins pipeline finished. Check the stage results above.'
        }
    }
}
