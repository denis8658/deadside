# deadside

API REST + WebSocket em FastAPI para monitorar um servidor Deadside hospedado na GPORTAL. A aplicação reúne dados de FTP, cache local, parsing de logs e um canal em tempo real para alimentar dashboards e painéis de operação.

## Para que serve

Esta API foi criada para ajudar a:
- acompanhar o status do servidor em tempo real;
- observar jogadores online e histórico de eventos;
- ler logs do servidor de forma estruturada;
- consultar arquivos e conteúdo relevante;
- preparar a base para um frontend de monitoramento ou painel de controle.

## Funcionalidades principais

- integração com FTP para varrer arquivos e logs;
- cache local em memória para reduzir acessos repetidos ao servidor remoto;
- parser simples de eventos de log, como join, leave, kill e error;
- canal WebSocket para receber atualizações em tempo real;
- estrutura pronta para evoluir para um dashboard completo.

## Requisitos

- Python 3.10+
- Dependências listadas em [requirements.txt](requirements.txt)

## Instalação

```bash
cd c:\Users\denis\deadside
C:/Users/denis/AppData/Local/python/pythoncore-3.14-64/python.exe -m pip install -r requirements.txt
```

## Como executar

```bash
cd c:\Users\denis\deadside
C:/Users/denis/AppData/Local/python/pythoncore-3.14-64/python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

A API ficará disponível em:
- http://127.0.0.1:8000/docs para a documentação Swagger
- http://127.0.0.1:8000/server/info para um teste rápido

## Endpoints REST

### Servidor
- GET /server/info
  - Retorna o estado geral do servidor e a conexão com o cache.
- GET /server/config
  - Retorna a configuração básica do endpoint FTP usada pela aplicação.

### Jogadores
- GET /players/online
  - Lista os jogadores atualmente considerados online.
- GET /players/history
  - Retorna o histórico recente de eventos processados.

### Logs
- GET /logs/recent
  - Retorna os eventos recentes do parser.
- GET /logs/raw
  - Retorna o conteúdo bruto recente capturado do cache.

### Mundo
- GET /world/state
  - Endpoint de exemplo para futura integração com estado do mundo.

### Arquivos
- GET /files
  - Lista os arquivos detectados pelo scan do FTP.
- GET /files/content?path=/caminho/do/arquivo
  - Retorna o conteúdo do arquivo armazenado em cache.
- POST /files/upload
  - Endpoint reservado para upload futuro.
- POST /files/edit
  - Atualiza o conteúdo de um arquivo em cache para testes locais.

### RCON
- POST /rcon/command
  - Envia um comando RCON para execução futura.
  - Exige password no corpo da requisição.
- POST /server/restart
  - Requisição de reinício do servidor, ainda em fluxo de controle.

## WebSocket

### Canal
- WS /ws/live

### Para que serve
- enviar eventos em tempo real para um frontend;
- transmitir alterações de status, logs e jogadores online.

### Exemplo em JavaScript

```javascript
const socket = new WebSocket("ws://127.0.0.1:8000/ws/live");

socket.onopen = () => console.log("Conectado");
socket.onmessage = (event) => console.log(JSON.parse(event.data));
socket.onerror = (err) => console.error(err);
```

## Exemplo de uso com curl

```bash
curl http://127.0.0.1:8000/server/info
curl http://127.0.0.1:8000/logs/recent
curl http://127.0.0.1:8000/players/online
```

## Variáveis de ambiente

- DEADSIDE_FTP_HOST
- DEADSIDE_FTP_PORT
- DEADSIDE_FTP_USER
- DEADSIDE_FTP_PASSWORD
- DEADSIDE_CORS_ALLOW_ORIGINS

Para desenvolvimento local e testes com navegador, você pode definir:

```bash
DEADSIDE_CORS_ALLOW_ORIGINS=*
```

A API responderá com cabeçalhos CORS adequados para permitir chamadas do frontend diretamente no navegador.

## Deploy no Railway

1. Conecte este repositório ao Railway.
2. Selecione o serviço Python.
3. O Railway usará automaticamente o arquivo [Procfile](Procfile) para iniciar a aplicação.
4. Defina as variáveis de ambiente abaixo no painel do Railway:
   - DEADSIDE_FTP_HOST
   - DEADSIDE_FTP_PORT
   - DEADSIDE_FTP_USER
   - DEADSIDE_FTP_PASSWORD
   - MISE_PYTHON_GITHUB_ATTESTATIONS=false

A aplicação será exposta automaticamente na URL do serviço.

## Observações

- As senhas do FTP não são expostas nas respostas da API.
- O projeto está estruturado para evoluir para um dashboard real com autenticação, mais regras de parsing e integração completa com RCON.
