# Reprisa — plano da loja

Loja online de réplicas em 3D de objetos dos anos 80 e 90, feitas no ateliê.

## Decisões tomadas

- **Visual:** pôster anos 70/80 (sol poente em faixas, letreiro estilo vinil, tons âmbar/coral/marrom). Fontes: Monoton (destaque) e Righteous (títulos). Prévia em `previa-aprovada.html`.
- **Vendas:** checkout completo no site (carrinho, frete, Pix/cartão/boleto).
- **Mercado Livre:** site e ML sincronizados — cadastro, estoque e pedidos unificados num painel.
- **Encomendas personalizadas:** formulário para o cliente descrever a peça; resposta com orçamento.
- **Catálogo no lançamento:** 20 a 100 peças (precisa de categorias e filtros).
- **Marca:** nome **Reprisa** (reprisa.com.br livre em 27/11/2026 — registrar). Logo a definir. Falta conferir marca no INPI e @ no Instagram. "Rebobina" foi descartado: já existe a Rebobina 3D (rebobina3d.com.br), mesmo ramo.
- **Cuidado:** réplicas de objetos de marcas famosas podem esbarrar em direitos de marca/imagem, principalmente no Mercado Livre. Preferir peças "inspiradas em", sem logos nem nomes registrados.

## Tecnologia

| Parte | Ferramenta |
|---|---|
| Site | Next.js, hospedado na Vercel |
| Banco, fotos, login do painel | Supabase |
| Pagamento no site | Mercado Pago Checkout Pro (mesma conta do ML) |
| Frete no site | Melhor Envio |
| Mercado Livre | API oficial do ML (anúncios, estoque, pedidos por notificação) |

## Fases

1. **Identidade** — nome, logo no estilo 70/80, registro do domínio .com.br (Registro.br).
2. **Vitrine** — home, catálogo com categorias/filtros, página de produto (fotos, variações), sobre o ateliê, encomenda personalizada, trocas/FAQ/privacidade (LGPD).
3. **Compra** — carrinho, cálculo de frete, pagamento, e-mail de confirmação.
4. **Painel** — cadastro de peças (fotos, preço, estoque, atributos do ML), pedidos do site e do ML com status (pago, produzindo, enviado).
5. **Mercado Livre** — conectar a conta, publicar anúncios a partir do painel, sincronizar estoque e receber pedidos.
6. **Lançamento** — testes com pagamentos de teste, domínio, publicação.

## O que a Lais fornece

- [x] Nome: Reprisa
- [ ] Fotos das peças
- [ ] Planilha de produtos: nome, preço, variações, peso, medidas
- [ ] CEP de origem dos envios
- [ ] Conta Mercado Pago e conta Melhor Envio
- [ ] Conta de vendedor no Mercado Livre + aplicativo no portal de desenvolvedores do ML

## Onde fica o código

- Código: `C:\Users\lais.morais\Projetos\reprisa` (git), enviado a um repositório privado no GitHub para abrir também no Mac.
- iCloud (`iCloudDrive\Site`): só este plano e a prévia aprovada. O código não fica no iCloud porque a pasta `node_modules` é diferente no PC e no Mac e o npm a recria dentro da pasta sincronizada.
