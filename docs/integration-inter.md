# MIDAS — Banco Inter

Instituição escolhida pelo titular. Conta em abertura; nenhuma autenticação ou saldo verificado.

Documentação oficial: https://developers.inter.co/docs/sandbox e https://developers.inter.co/docs/introducao/nossas-apis e https://developers.inter.co/duvidas-frequentes

Etapa 1: titular ativa conta PJ e cria integração no Internet Banking; utilizar sandbox primeiro. Selecionar somente permissões de consulta de saldo e extrato e, em etapa posterior, cobranças Pix. Não habilitar transferências ou pagamentos de saída.

Etapa 2: guardar Client ID, Client Secret, certificado e chave privada exclusivamente em armazenamento de segredos do servidor autorizado, jamais no GitHub, navegador ou chat. Separar sandbox e produção. Implementar OAuth e mTLS, expiração e renovação de token, timeouts, logs sem credenciais ou dados financeiros identificáveis.

Etapa 3: testar autenticação e consultas sandbox; reconciliar transações fictícias. Validar produção com consulta de leitura autorizada, comparar saldo com extrato pelo titular. Cobranças em produção somente após homologação; não confundir orçamento com pagamento confirmado.

Marketplace: Workana e 99Freelas sem API pública de propostas confirmada. Utilizar interface oficial com sessão autenticada pelo titular e respeitar termos; não contornar CAPTCHA nem enviar spam. Manter pagamentos dentro do marketplace quando exigido.

Estado: roteiro documentado; integração bancária e marketplaces ainda não ativos. Nenhuma despesa autorizada nesta etapa.
