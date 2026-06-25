# Construye el paquete de despliegue de la Lambda (build/lambda) con las dependencias
# compiladas para Linux x86_64, usando la imagen base oficial de AWS Lambda Python.
#
# Se ejecuta antes de `sst deploy`. El recurso aws.lambda.Function en infra/agents-service.ts
# empaqueta build/lambda con $asset(...). No se usa el builder de Python de SST porque no
# empaqueta correctamente en Windows.
#
# Uso:  pwsh scripts/build-lambda.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$src = "packages/functions/src/chatbot"
$out = "build/lambda"

Remove-Item -Recurse -Force $out -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $out | Out-Null

# 1. Dependencias para Linux x86_64 dentro del contenedor de Lambda
docker run --rm --entrypoint bash -v "${PWD}:/work" -w /work `
  public.ecr.aws/lambda/python:3.12 `
  -c "pip install --no-cache-dir -r build/requirements-lambda.txt -t build/lambda -q"
if ($LASTEXITCODE -ne 0) { throw "pip install fallo" }

# 2. Codigo de la aplicacion en la raiz del paquete (junto a las deps)
$skip = @('__pycache__', 'requirements.txt', 'Dockerfile', '.dockerignore', '.gitignore', 'sst.pyi')
Get-ChildItem $src -Force | Where-Object { $_.Name -notin $skip } | ForEach-Object {
  Copy-Item $_.FullName -Destination "$out/$($_.Name)" -Recurse -Force
}

# 3. Adelgazar: boto3/botocore ya vienen en el runtime de Lambda; quitar caches y metadatos
Remove-Item -Recurse -Force "$out/boto3", "$out/botocore" -ErrorAction SilentlyContinue
Get-ChildItem $out -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem $out -Directory | Where-Object { $_.Name -match '^(boto3|botocore)-.*\.dist-info$' } | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

$mb = (Get-ChildItem $out -Recurse -File | Measure-Object Length -Sum).Sum / 1MB
Write-Output ("build/lambda listo: {0:N1} MB sin comprimir" -f $mb)
