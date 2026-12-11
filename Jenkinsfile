
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 45, unit: 'MINUTES')
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        IMAGE = 'farishtakhan/phishguard-ai'
        RESOURCE_GROUP = 'rg-phishguard-cicd'
        WEB_APP = 'phishguard-container-farishta-2026'
        APP_URL = 'https://phishguard-container-farishta-2026-c6c5fxctbzgsevh8.eastasia-01.azurewebsites.net'

        DOCKER_EXE = 'C:\\Users\\Lenovo\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin\\docker.exe'
        AZ_EXE = 'C:\\Program Files\\Microsoft SDKs\\Azure\\CLI2\\wbin\\az.cmd'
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
                "%DOCKER_EXE%" build -t "%IMAGE%:validation-%BUILD_NUMBER%" .
                if errorlevel 1 exit /b 1
                '''
            }
        }

        stage('Test Application') {
            steps {
                bat '''
                "%DOCKER_EXE%" run --rm --entrypoint python "%IMAGE%:validation-%BUILD_NUMBER%" -m compileall -q app.py src
                if errorlevel 1 exit /b 1
                '''
            }
        }

        stage('Publish Docker Image') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USERNAME',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    script {
                        bat '''
                        echo %DOCKER_TOKEN% | "%DOCKER_EXE%" login --username "%DOCKER_USERNAME%" --password-stdin
                        if errorlevel 1 exit /b 1

                        "%DOCKER_EXE%" tag "%IMAGE%:validation-%BUILD_NUMBER%" "%IMAGE%:%BUILD_NUMBER%"
                        if errorlevel 1 exit /b 1
                        '''

                        try {
                            timeout(time: 20, unit: 'MINUTES') {
                                retry(3) {
                                    bat '"%DOCKER_EXE%" push "%IMAGE%:%BUILD_NUMBER%"'
                                }
                            }
                        } finally {
                            bat '"%DOCKER_EXE%" logout'
                        }
                    }
                }
            }
        }

        stage('Deploy to Azure') {
            steps {
                withCredentials([file(
                    credentialsId: 'azure-service-principal',
                    variable: 'AZURE_CREDENTIALS'
                )]) {
                    writeFile file: 'deploy-azure.ps1', text: '''
$ErrorActionPreference = "Stop"

$c = Get-Content -Raw -Path $env:AZURE_CREDENTIALS | ConvertFrom-Json
$image = "$($env:IMAGE):$($env:BUILD_NUMBER)"

& $env:AZ_EXE login --service-principal -u $c.clientId -p $c.clientSecret --tenant $c.tenantId --output none
if ($LASTEXITCODE -ne 0) { throw "Azure login failed." }

& $env:AZ_EXE account set --subscription $c.subscriptionId
if ($LASTEXITCODE -ne 0) { throw "Azure subscription selection failed." }

& $env:AZ_EXE webapp config container set --name $env:WEB_APP --resource-group $env:RESOURCE_GROUP --docker-custom-image-name $image --docker-registry-server-url https://index.docker.io
if ($LASTEXITCODE -ne 0) { throw "Azure container configuration failed." }

& $env:AZ_EXE webapp config appsettings set --name $env:WEB_APP --resource-group $env:RESOURCE_GROUP --settings WEBSITES_PORT=8080
if ($LASTEXITCODE -ne 0) { throw "Azure app settings update failed." }

& $env:AZ_EXE webapp restart --name $env:WEB_APP --resource-group $env:RESOURCE_GROUP
if ($LASTEXITCODE -ne 0) { throw "Azure restart failed." }

& $env:AZ_EXE logout
'''
                    bat 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File deploy-azure.ps1'
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                writeFile file: 'verify-deployment.ps1', text: '''
$ErrorActionPreference = "Stop"

$success = $false

for ($i = 1; $i -le 12; $i++) {
    try {
        Write-Host "Checking application. Attempt $i of 12."

        $response = Invoke-WebRequest -Uri $env:APP_URL -UseBasicParsing -TimeoutSec 20

        if ($response.StatusCode -eq 200) {
            Write-Host "Deployment verified. HTTP 200."
            $success = $true
            break
        }
    }
    catch {
        Write-Host "Application is still starting or unavailable."
        Write-Host $_.Exception.Message
    }

    if ($i -lt 12) {
        Start-Sleep -Seconds 15
    }
}

if (-not $success) {
    throw "Deployment verification failed."
}
'''
                bat 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File verify-deployment.ps1'
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Docker image published and Azure deployment verified.'
        }

        failure {
            echo 'FAILURE: Check the first failed stage in Console Output.'
        }

        always {
            echo 'Jenkins pipeline execution finished.'
        }
    }
}
