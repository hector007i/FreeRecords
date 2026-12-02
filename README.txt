FREERECORDS — APLICAÇÃO FULL-STACK
=================================

O QUE ESTA VERSÃO TEM
- Site público com listagem de recordes aprovados e filtros.
- Formulário com upload de evidência (PNG, JPG, WEBP, MP4, MOV; até 25 MB).
- Banco de dados SQLite criado automaticamente.
- Painel administrativo para aprovar/rejeitar envios.
- Páginas de detalhes dos recordes aprovados.
- Os envios ficam privados enquanto aguardam análise.

RODAR NO COMPUTADOR
1. Instale Python 3.10 ou superior.
2. Extraia o ZIP e abra um terminal dentro da pasta freerecords_full.
3. Instale as dependências:
   python -m pip install -r requirements.txt
4. Configure as credenciais do administrador ANTES de iniciar:
   Windows PowerShell:
     $env:ADMIN_USER="seu_usuario"
     $env:ADMIN_PASSWORD="uma_senha_forte"
     $env:SECRET_KEY="uma_chave_longa_e_aleatoria"
   macOS/Linux:
     export ADMIN_USER="seu_usuario"
     export ADMIN_PASSWORD="uma_senha_forte"
     export SECRET_KEY="uma_chave_longa_e_aleatoria"
5. Inicie:
   python app.py
6. Abra no navegador:
   http://127.0.0.1:5000
7. Painel administrativo:
   http://127.0.0.1:5000/admin

PUBLICAR NA INTERNET
Este pacote ainda NÃO está hospedado/publicado. Para ficar acessível a todos,
é necessário publicar em um serviço de hospedagem que mantenha o disco persistente
para o SQLite e os uploads, ou trocar SQLite por banco gerenciado e armazenamento
de arquivos persistente. Configure ADMIN_USER, ADMIN_PASSWORD e SECRET_KEY como
variáveis secretas no provedor. Use HTTPS. Não publique com senha padrão.
O Procfile está incluído para provedores compatíveis com Gunicorn.

IMPORTANTE
- A base de dados e os arquivos enviados ficam no servidor onde a aplicação roda.
- Em hospedagens com sistema de arquivos efêmero, SQLite e uploads podem sumir
  após reinicializações/deploys. Escolha armazenamento persistente ou serviços gerenciados.
- Esta é uma primeira versão funcional, não um serviço já operando na internet.
- O projeto é independente, não oficial e não afiliado à Garena/Free Fire.
