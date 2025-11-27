# 🚀 API Serverless com Pulumi, AWS Lambda, API Gateway e DynamoDB

Este projeto implementa uma API totalmente **serverless**, construída de forma profissional utilizando:

- **Pulumi (Infra as Code)**
- **AWS Lambda (Python 3.11)**
- **Amazon API Gateway**
- **Amazon DynamoDB**
- **IAM Roles com permissões mínimas (least privilege)**

A API recebe dados via HTTP POST, processa em uma Lambda e armazena no DynamoDB.

---

## 📌 Funcionalidade

### Endpoint criado:
```
POST /items
```

### Request Body (JSON):
```json
{
  "name": "Seu Nome",
  "email": "seuemail@example.com"
}
```

### Resposta de Sucesso (201):
```json
{
  "message": "Item criado com sucesso",
  "id": "uuid-gerado"
}
```

Os dados são salvos na tabela DynamoDB com:
- `id` (UUID)
- `name`
- `email`
- `created_at` (ISO datetime)

---

## 🧱 Arquitetura da aplicação

```
API Gateway  →  Lambda (Python)  →  DynamoDB
             ↑
           Pulumi (IaC)
```

- API Gateway roteia as requisições para a Lambda.
- Lambda valida o JSON, cria o item e salva no DynamoDB.
- Toda infraestrutura é criada automaticamente via Pulumi.

---

## 🗂️ Estrutura do Projeto

```
meu_projeto_api/
│
├── infra/                 # Infraestrutura como Código (Pulumi)
│   ├── __main__.py
│   ├── Pulumi.yaml
│   ├── requirements.txt
│
└── app/                   # Código da AWS Lambda em Python
    └── handler.py
```

---

## ▶️ Como testar a API

Use Postman, Insomnia ou curl:

```bash
curl -X POST   "<API_URL>/items"   -H "Content-Type: application/json"   -d '{"name":"Teste","email":"teste@example.com"}'
```

Resposta esperada:

```json
{
  "message": "Item criado com sucesso",
  "id": "uuid"
}
```

---

## 💡 Próximos passos

- Criar rotas GET, PUT e DELETE
- Criar CI/CD com GitHub Actions + Pulumi
- Logging estruturado (CloudWatch)
- Testes automatizados

---

## 📄 Licença
Este projeto é apenas para fins educacionais e demonstração de arquitetura serverless com AWS e Pulumi.
