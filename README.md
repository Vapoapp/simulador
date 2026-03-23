# Simulador Operacional

Projeto pronto para subir no GitHub e publicar no Render.

## Arquivos
- `app.py`: backend Flask com proxy para a API da Windy
- `templates/index.html`: seu simulador com botão de atualização automática
- `requirements.txt`: dependências
- `render.yaml`: configuração básica para deploy no Render

## Rodar local
```bash
pip install -r requirements.txt
python app.py
```

Abra:
```bash
http://127.0.0.1:5000
```

## O que foi adicionado
- Backend Flask para evitar erro de CORS
- Endpoint `/meteo?lat=...&lon=...`
- Painel "Atualização automática via Windy"
- Botão para buscar dados automáticos
- Preenchimento automático de vento e onda
- Card com status operacional GO / ATENÇÃO / NO GO

## Observação
A corrente não foi automatizada neste pacote porque o endpoint usado aqui foi focado em vento e ondas.
