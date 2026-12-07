#Requires -Version 5.1
<#
.SYNOPSIS
    Deploys (creates or updates) the foundation stack that owns the pipeline bucket.
    Safe to rerun: CloudFormation applies only the differences.
#>
[CmdletBinding()]
param(
    [string]$StackName = 'capstone-lambda-foundation',
    [string]$Region = 'us-east-1',
    [string]$Profile = 'default',
    [string]$BucketName = 'capstone-lambda-104044935482'
)

$ErrorActionPreference = 'Stop'
$template = Join-Path $PSScriptRoot '..\infra\foundation.yaml' | Resolve-Path

aws cloudformation deploy `
    --stack-name $StackName `
    --template-file $template `
    --parameter-overrides "BucketName=$BucketName" `
    --tags project=capstone-sake component=lambda-pipeline `
    --no-fail-on-empty-changeset `
    --region $Region --profile $Profile
if ($LASTEXITCODE -ne 0) { throw "Foundation deploy failed (exit $LASTEXITCODE)." }

aws cloudformation describe-stacks --stack-name $StackName --region $Region --profile $Profile `
    --query 'Stacks[0].Outputs[].[OutputKey,OutputValue]' --output table
