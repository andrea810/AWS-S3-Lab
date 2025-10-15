import json
import boto3
from pdf_utils import extrair_dados_pdf, validar_campos_paciente

s3 = boto3.client('s3', endpoint_url="http://localhost:4566")
dynamodb = boto3.resource('dynamodb', endpoint_url="http://localhost:4566")
tabela = dynamodb.Table('Pacientes')

def lambda_handler(event, context):
    bucket = event['Records'][0]['s3']['bucket']['name']
    chave = event['Records'][0]['s3']['object']['key']

    # Baixa o PDF do bucket S3 local
    arquivo_local = f"/tmp/{chave}"
    s3.download_file(bucket, chave, arquivo_local)

    # Extrai e valida dados do PDF
    dados = extrair_dados_pdf(arquivo_local)
    if not validar_campos_paciente(dados):
        return {
            'statusCode': 400,
            'body': json.dumps({'erro': 'Campos inválidos no PDF'})
        }

    # Grava no DynamoDB
    tabela.put_item(Item=dados)

    return {
        'statusCode': 200,
        'body': json.dumps({'mensagem': 'Arquivo validado e salvo com sucesso'})
    }
