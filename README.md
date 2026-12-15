# Agro Auto Post

Publica automaticamente os vídeos da pasta Google Drive "SUPLEMENTO - ANIMAL" no AITV (canal TradicaoAgro2), um por dia, às 21:00 no horário de Brasília (00:00 UTC).

## Secrets do repositório

Em Settings > Secrets and variables > Actions > New repository secret:

- `GOOGLE_SA_JSON`: conteúdo completo do JSON da conta de serviço Google (com acesso de leitura à pasta Drive).
- `AITV_USERNAME`: login do AITV (ex.: `tradicaoagro2_gmail.com`).
- `AITV_PASSWORD`: senha do AITV.

## Conta de serviço Google

1. Em Google Cloud, crie/abra um projeto e ative a "Google Drive API".
2. Crie uma conta de serviço e crie uma chave JSON (Keys > Add key > JSON).
3. No Drive, abra a pasta "SUPLEMENTO - ANIMAL" > Compartilhar > adicione o e-mail da conta de serviço como Editor.
4. Copie o JSON inteiro para o segredo `GOOGLE_SA_JSON`.

## Primeiro envio

1. Abra a aba Actions > "Post video daily" > Run workflow.
2. Acompanhe o log: o script baixa o vídeo mais antigo ainda não postado, envia ao AITV, aguarda a publicação, adiciona o comentário com o link e registra o ID no `state.json`.
3. Confira no AITV se o vídeo ficou público e se a descrição contém o link clicável.

## Arquivos

- `post.py`: lógica de envio.
- `requirements.txt`: dependências.
- `state.json`: controle dos vídeos já publicados.
- `.github/workflows/post.yml`: agendamento diário.
