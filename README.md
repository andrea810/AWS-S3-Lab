# 🏥 Projeto LocalStack – Validação e Armazenamento de Exames Médicos

## 📘 Visão Geral

Este projeto simula, em ambiente **LocalStack**, um fluxo completo de processamento, validação e recuperação de exames médicos em formato PDF, garantindo integridade e segurança dos dados sensíveis.  
O sistema utiliza serviços AWS emulado localmente para representar um ecossistema seguro de **upload, validação, armazenamento e recuperação controlada de arquivos**.

---

## 🧩 Arquitetura Funcional

### 🔹 Serviços Utilizados (via LocalStack)

| Serviço                   | Função Principal                                                                     |
| ------------------------- | ------------------------------------------------------------------------------------ |
| **Amazon S3**             | Armazenamento temporário e definitivo dos arquivos PDF dos exames.                   |
| **AWS Lambda**            | Validação e processamento dos arquivos enviados e solicitados.                       |
| **Amazon DynamoDB**       | Armazenamento de metadados dos exames e dados de identificação do paciente.          |
| **Amazon SQS (opcional)** | Fila de eventos para acionar a Lambda em caso de uploads em massa (não obrigatório). |

---

## ⚙️ Fluxo do Sistema

### 1️⃣ **Upload do Exame**

1. O paciente (ou clínica) envia um **arquivo PDF** para o bucket `exames-recebidos`.
2. Um **evento S3** aciona a função **Lambda `valida_exame_upload`**.
3. Essa função:
   - Verifica se o arquivo é **PDF válido**.
   - Lê e extrai os **campos de identificação** (nome, CPF, número do exame).
   - Valida esses dados com informações no **DynamoDB** (registro do paciente).
   - Em caso de sucesso:
     - Move o arquivo para o bucket `exames-validados`.
     - Atualiza o registro do exame no DynamoDB com status “VALIDADO”.
   - Em caso de erro:
     - Move o arquivo para o bucket `exames-rejeitados`.
     - Registra o motivo da rejeição no DynamoDB.

---

### 2️⃣ **Armazenamento e Indexação**

- Os dados principais (metadados) são persistidos no **DynamoDB**, contendo:
  ```json
  {
    "id_exame": "UUID",
    "nome_paciente": "Maria da Silva",
    "cpf": "12345678900",
    "data_envio": "2025-10-15T10:00:00Z",
    "bucket_armazenado": "exames-validados",
    "chave_arquivo": "2025/10/15/exame_maria_silva.pdf",
    "status": "VALIDADO"
  }
  ```

### 3️⃣ **Recuperação de Exames**

1. O paciente solicita o **download do exame** informando seu **CPF e número do exame**.

2. Essa requisição aciona a **Lambda `valida_recuperacao_exame`**.

3. A função executa as seguintes etapas:

   - **Consulta no DynamoDB** para localizar o exame correspondente com base no CPF e ID do exame.
   - **Verificação de compatibilidade** entre os dados informados (nome, CPF, ID) e os metadados armazenados no DynamoDB.
   - **Validação do PDF**: a Lambda realiza uma checagem de assinatura digital e metadados internos do arquivo para confirmar a correspondência com o paciente.
   - **Autorização da recuperação**:
     - Se a validação for **bem-sucedida**:
       - É gerada uma **URL pré-assinada (S3 presigned URL)** com tempo limitado de validade, permitindo o download seguro do exame diretamente do bucket `exames-validados`.
       - O evento é registrado no DynamoDB como “DOWNLOAD_AUTORIZADO” com timestamp.
     - Se a validação for **rejeitada**:
       - A Lambda retorna uma mensagem de erro explicando o motivo (ex.: “Dados inconsistentes com o registro do paciente”).
       - Registra a tentativa inválida no DynamoDB com status “TENTATIVA_INVALIDA” para auditoria e rastreabilidade.

---

#### 🔒 Medidas de Segurança na Recuperação

| Camada                                | Descrição                                                                     |
| ------------------------------------- | ----------------------------------------------------------------------------- |
| **Lambda `valida_recuperacao_exame`** | Garante que apenas o paciente autenticado possa recuperar o arquivo.          |
| **Verificação cruzada**               | CPF, ID do exame e dados do PDF são comparados para evitar entrega incorreta. |
| **S3 Presigned URL**                  | URL temporária e segura, com expiração automática após o download.            |
| **Logs de Auditoria**                 | DynamoDB registra cada tentativa de acesso, válida ou inválida.               |

---

#### 🧠 Benefícios Técnicos

- **Integridade garantida:** Nenhum arquivo é entregue sem validação cruzada.
- **Auditoria completa:** Histórico de acessos mantido no DynamoDB.
- **Segurança local:** Todo o fluxo opera dentro do LocalStack, sem dependência de serviços externos.
