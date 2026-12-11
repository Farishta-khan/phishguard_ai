
@NonCPS
def parseAzureCredentials(String json) {
    def parsed = new groovy.json.JsonSlurperClassic().parseText(json)
    return [
        clientId: parsed.clientId.toString(),
        clientSecret: parsed.clientSecret.toString(),
        tenantId: parsed.tenantId.toString(),
        subscriptionId: parsed.subscriptionId.toString()
    ]
}

pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        timestamps()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        DOCKER_EXE = 'C:\\Users\\Lenovo\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin\\docker.exe'
        AZ_EXE = 'C:\\Program Files\\Microsoft SDKs\\Azure\\CLI2\\wbin\\az.cmd'
        IMAGE = 'farishtakhan/phishguard-ai'
        RESOURCE_GROUP = 'rg-phishguard-cicd'
        WEB_APP = 'phishguard-container-farishta-2026'
        APP_URL = 'https://phishguard-container-farishta-2026-c6c5fxctbzgsevh8.eastasia-01.azurewebsites.net'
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
                "%DOCKER_EXE%" build -t %IMAGE%:validation-%BUILD_NUMBER% .
                if errorlevel 1 exit /b 1
                '''
            }
        }

        stage('Test Application') {
            steps {
                bat '''
                "%DOCKER_EXE%" run --rm --entrypoint python %IMAGE%:validation-%BUILD_NUMBER% -m compileall -q app.py src
                if errorlevel 1 exit /b 1
                '''
            }
        }

        stage('Publish Docker Image') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    bat '''
                    @echo off
                    powershell -NoProfile -Command "$env:DOCKER_TOKEN | & $env:DOCKER_EXE login -u $env:DOCKER_USER --password-stdin"
                    if errorlevel 1 exit /b 1

                    "%DOCKER_EXE%" pull %IMAGE%:latest
                    if errorlevel 1 exit /b 1

                    "%DOCKER_EXE%" tag %IMAGE%:latest %IMAGE%:%BUILD_NUMBER%
                    if errorlevel 1 exit /b 1

                    "%DOCKER_EXE%" push %IMAGE%:%BUILD_NUMBER%
                    if errorlevel 1 exit /b 1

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
                        def azure = parseAzureCredentials(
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

                            "%AZ_EXE%" login --service-principal -u "%AZURE_APP_ID%" -p "%AZURE_PASSWORD%" --tenant "%AZURE_TENANT%" --output none
                            if errorlevel 1 exit /b 1

                            "%AZ_EXE%" account set --subscription "%AZURE_SUBSCRIPTION%"
                            if errorlevel 1 exit /b 1

                            "%AZ_EXE%" webapp config container set --name "%WEB_APP%" --resource-group "%RESOURCE_GROUP%" --docker-custom-image-name "%IMAGE%:%BUILD_NUMBER%" --docker-registry-server-url "https://index.docker.io"
                            if errorlevel 1 exit /b 1

                            "%AZ_EXE%" webapp config appsettings set --name "%WEB_APP%" --resource-group "%RESOURCE_GROUP%" --settings WEBSITES_PORT=8080
                            if errorlevel 1 exit /b 1

                            "%AZ_EXE%" webapp restart --name "%WEB_APP%" --resource-group "%RESOURCE_GROUP%"
                            if errorlevel 1 exit /b 1

                            "%AZ_EXE%" logout
                            '''
                        }
                    }
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                powershell '''
                $success = $false

                for ($i = 1; $i -le 6; $i++) {
                    try {
                        $response = Invoke-WebRequest -Uri $env:APP_URL -UseBasicParsing -TimeoutSec 20

                        if ($response.StatusCode -eq 200) {
                            Write-Host "Deployment verified. HTTP 200."
                            $success = $true
                            break
                        }
                    }
                    catch {
                        Write-Host "Application is starting. Attempt $i of 6."
                        Start-Sleep -Seconds 20
                    }
                }

                if (-not $success) {
                    throw "Deployment verification failed."
                }
                '''
            }
        }
    }

    post {
        success {
            echo 'Jenkins pipeline completed and Azure deployment was verified.'
        }
        failure {
            echo 'Pipeline failed. Review the failed stage in Console Output.'
        }
    }
}
