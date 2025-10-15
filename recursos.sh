#!/bin/bash
# ==============================================
# Script de configuração de ambiente LocalStack
# ==============================================
# Descrição: Configuração de recursos AWS no LocalStack
# ==============================================

# Configura o endpoint LocalStack
export AWS_ENDPOINT="--endpoint-url=http://localhost:4566"
export AWS_REGION="us-east-1"

echo "🚀 Iniciando criação de recursos no LocalStack..."
echo "================================================="

# 1️⃣ Criar Bucket S3
echo "📦 Criando bucket S3: pdfs-pacientes"
aws s3api create-bucket \
  --bucket pdfs-pacientes \
  $AWS_ENDPOINT

# 2️⃣ Criar Tabela DynamoDB
echo "📚 Criando tabela DynamoDB: Pacientes"
aws dynamodb create-table \
  --table-name Pacientes \
  --attribute-definitions \
      AttributeName=id_paciente,AttributeType=S \
  --key-schema \
      AttributeName=id_paciente,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  $AWS_ENDPOINT

# 3️⃣ Criar função Lambda (upload e validação)
echo "⚙️ Criando função Lambda: ValidaUpload"
zip -j ../src/lambda_upload.zip ../src/lambda_upload.py
aws lambda create-function \
  --function-name ValidaUpload \
  --runtime python3.9 \
  --role arn:aws:iam::000000000000:role/lambda-role \
  --handler lambda_upload.lambda_handler \
  --zip-file fileb://../src/lambda_upload.zip \
  $AWS_ENDPOINT

# 4️⃣ Criar função Lambda (recuperação de arquivo)
echo "📥 Criando função Lambda: RecuperaArquivo"
zip -j ../src/lambda_recuperar.zip ../src/lambda_recuperar.py
aws lambda create-function \
  --function-name RecuperaArquivo \
  --runtime python3.9 \
  --role arn:aws:iam::000000000000:role/lambda-role \
  --handler lambda_recuperar.lambda_handler \
  --zip-file fileb://../src/lambda_recuperar.zip \
  $AWS_ENDPOINT

# 5️⃣ Adicionar trigger S3 → Lambda (upload)
echo "🔔 Adicionando evento de trigger S3 → Lambda"
aws s3api put-bucket-notification-configuration \
  --bucket pdfs-pacientes \
  --notification-configuration '{
      "LambdaFunctionConfigurations": [
          {
              "LambdaFunctionArn": "arn:aws:lambda:us-east-1:000000000000:function:ValidaUpload",
              "Events": ["s3:ObjectCreated:*"]
          }
      ]
  }' \
  $AWS_ENDPOINT

# 6️⃣ Adicionar permissão para Lambda ser acionada pelo S3
aws lambda add-permission \
  --function-name ValidaUpload \
  --statement-id s3invoke \
  --action "lambda:InvokeFunction" \
  --principal s3.amazonaws.com \
  --source-arn arn:aws:s3:::pdfs-pacientes \
  $AWS_ENDPOINT

echo "✅ Estrutura criada com sucesso no LocalStack!"
echo "================================================="
echo "Recursos disponíveis:"
echo " - Bucket: pdfs-pacientes"
echo " - Tabela: Pacientes"
echo " - Lambda: ValidaUpload"
echo " - Lambda: RecuperaArquivo"
echo "================================================="
