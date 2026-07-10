# deadside

API FastAPI para monitorar um servidor Deadside com integração a FTP, cache local, parsing de logs e WebSocket em tempo real.

## Para que serve

Esta API foi criada para ajudar a:
- acompanhar o estado do servidor em tempo real;
- observar jogadores online e eventos recentes;
- consultar logs de forma estruturada;
- acessar arquivos e conteúdo relevante;
- servir de base para um frontend de monitoramento.

## Funcionalidades principais

- integração com FTP para varrer arquivos e logs;
- cache local em memória para reduzir acessos repetidos;
- parser simples de eventos de log como join, leave, kill e error;
- canal WebSocket para atualizações em tempo real;
- estrutura pronta para evoluir para um dashboard completo.

## Requisitos

- Python 3.10+
- Dependências listadas em requirements.txt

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
- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/server/info

## Endpoints REST

### Servidor
- GET /server/info
- GET /server/config

### Jogadores
- GET /players/online
- GET /players/history

### Logs
- GET /logs/recent
- GET /logs/raw

### Mundo
- GET /world/state

### Arquivos
- GET /files
- GET /files/content?path=/caminho/do/arquivo
- POST /files/upload
- POST /files/edit

### RCON
- POST /rcon/command
- POST /server/restart

## WebSocket

- WS /ws/live

### Exemplo em JavaScript

```javascript
const socket = new WebSocket("ws://127.0.0.1:8000/ws/live");
socket.onopen = () => console.log("Conectado");
socket.onmessage = (event) => console.log(JSON.parse(event.data));
```

## Variáveis de ambiente

- DEADSIDE_FTP_HOST
- DEADSIDE_FTP_PORT
- DEADSIDE_FTP_USER
- DEADSIDE_FTP_PASSWORD
