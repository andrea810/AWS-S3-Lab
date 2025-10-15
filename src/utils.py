from PyPDF2 import PdfReader

def extrair_dados_pdf(caminho_pdf):
    reader = PdfReader(caminho_pdf)
    texto = "".join(page.extract_text() for page in reader.pages)
    
    # Simulação de extração de campos
    dados = {
        "id_paciente": "12345",
        "nome": "Maria da Silva",
        "cpf": "123.456.789-00",
        "arquivo": caminho_pdf
    }
    return dados

def validar_campos_paciente(dados):
    return all(campo in dados and dados[campo] for campo in ["id_paciente", "nome", "cpf"])
