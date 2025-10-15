import json
import boto3
import fitz  # PyMuPDF para leitura de texto do PDF (simulado)
import io

# Configuração para LocalStack
s3 = boto3.client('s3', endpoint_url="http://localhost:4566")
dynamodb = boto3.resource('dynamodb', endpoint_url="http://localhost:4566")
tabela = dynamodb.Table('Pacientes')

def lambda_handler(event, context):
    """
    Evento de entrada esperado:
    {
        "id_paciente": "12345678900",
        "nome": "João da Silva",
        "data_nascimento": "1980-05-12"
    }
    """

    # 1️⃣ Validação de entrada
    id_paciente = event.get('id_paciente')
    nome = event.get('nome')
    data_nascimento = event.get('data_nascimento')

    if not all([id_paciente, nome, data_nascimento]):
        return {
            'statusCode': 400,
            'body': json.dumps({"erro": "Campos obrigatórios: id_paciente, nome, data_nascimento"})
        }

    # 2️⃣ Buscar o paciente no DynamoDB
    resposta = tabela.get_item(Key={'id_paciente': id_paciente})
    if 'Item' not in resposta:
        return {
            'statusCode': 404,
            'body': json.dumps({"erro": "Paciente não encontrado"})
        }

    paciente = resposta['Item']
    bucket = "pdfs-pacientes"
    chave_pdf = paciente['arquivo_pdf']

    # 3️⃣ Ler o PDF do S3 e verificar dados de identificação
    arquivo = s3.get_object(Bucket=bucket, Key=chave_pdf)
    conteudo = arquivo['Body'].read()

    texto_pdf = extrair_texto_pdf(conteudo)

    # Simples verificação textual no PDF (poderia usar regex em casos reais)
    if nome not in texto_pdf or data_nascimento not in texto_pdf:
        return {
            'statusCode': 403,
            'body': json.dumps({"erro": "Dados do solicitante não conferem com o PDF"})
        }

    # 4️⃣ Gerar URL pré-assinada de download
    url = s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': bucket, 'Key': chave_pdf},
        ExpiresIn=3600
    )

    return {
        'statusCode': 200,
        'body': json.dumps({
            "mensagem": "Validação concluída com sucesso",
            "url_download": url
        })
    }

def extrair_texto_pdf(arquivo_bytes):
    """
    Extrai texto básico de um PDF.
    """
    texto_total = ""
    with fitz.open(stream=io.BytesIO(arquivo_bytes), filetype="pdf") as pdf:
        for pagina in pdf:
            texto_total += pagina.get_text()
    return texto_total
