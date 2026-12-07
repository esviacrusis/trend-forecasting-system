#Requires -Version 5.1
<#
.SYNOPSIS
    Builds the artifacts and deploys (creates or updates) the Lambda stack. Safe to rerun.
    Packaged code goes to <pipeline bucket>/deploy-artifacts/; nothing outside AWS_Lambda_Pipeline is written.
#>
[CmdletBinding()]
param(
    [int]$ImageReservedConcurrency = -1,
    [switch]$ForceLayer
)

$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
$config = Get-Content (Join-Path $root 'config.json') -Raw | ConvertFrom-Json
if ($ImageReservedConcurrency -lt 0) { $ImageReservedConcurrency = [int]$config.image_reserved_concurrency }
$python = Join-Path $root '.venv-aws\Scripts\python.exe'
$sam = (Get-Command sam -ErrorAction SilentlyContinue).Source
if (-not $sam) { $sam = 'C:\Program Files\Amazon\AWSSAMCLI\bin\sam.cmd' }

$buildArgs = @((Join-Path $PSScriptRoot 'build_artifacts.py'))
if ($ForceLayer) { $buildArgs += '--force-layer' }
& $python @buildArgs
if ($LASTEXITCODE -ne 0) { throw "Build failed (exit $LASTEXITCODE)." }

$emails = @($config.alert_emails)
$overrides = @(
    "FoundationStack=$($config.foundation_stack)",
    "SourceBucket=$($config.source_bucket)",
    "SourcePrefix=$($config.source_prefix)",
    "ImageReservedConcurrency=$ImageReservedConcurrency",
    "AlertBudgetUsd=$($config.alert_budget_usd)",
    "AlertEmail1=$($emails[0])"
)
if ($emails.Count -gt 1) { $overrides += "AlertEmail2=$($emails[1])" }

& $sam deploy `
    --template-file (Join-Path $root 'infra\template.yaml') `
    --stack-name $config.pipeline_stack `
    --s3-bucket $config.bucket --s3-prefix deploy-artifacts `
    --capabilities CAPABILITY_IAM `
    --parameter-overrides $overrides `
    --tags project=capstone-sake component=lambda-pipeline `
    --region $config.region --profile $config.profile `
    --no-confirm-changeset --no-fail-on-empty-changeset
if ($LASTEXITCODE -ne 0) { throw "sam deploy failed (exit $LASTEXITCODE)." }
