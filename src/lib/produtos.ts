// Catálogo de EXEMPLO para montar o layout. Será substituído pelos produtos
// reais (cadastrados no painel / Supabase) nas próximas fases.

export type Produto = {
  slug: string;
  nome: string;
  categoria: Categoria;
  preco: number | null; // null = preço ainda não definido
  resumo: string;
  cor: string; // cor do placeholder enquanto não há foto
  descricao?: string[]; // parágrafos da página do produto
  destaques?: string[];
  creditos?: { autor: string; url: string; licenca: string }[]; // criadores dos modelos 3D
  // Uso interno (não aparece no site): situação da licença comercial
  podeVender?: boolean | "pendente";
};

export const categorias = ["Áudio", "TV e vídeo", "Games", "Telefonia", "Escritório"] as const;
export type Categoria = (typeof categorias)[number];

export const produtos: Produto[] = [
  { slug: "mini-tv-de-tubo", nome: "Mini TV de tubo", categoria: "TV e vídeo", preco: null, resumo: "Exemplo de produto.", cor: "#F5C4B3" },
  { slug: "porta-fita-cassete", nome: "Porta-fita cassete", categoria: "Áudio", preco: null, resumo: "Exemplo de produto.", cor: "#FAC775" },
  { slug: "toca-fitas-portatil", nome: "Toca-fitas portátil", categoria: "Áudio", preco: null, resumo: "Exemplo de produto.", cor: "#F0997B" },
  { slug: "telefone-de-disco", nome: "Telefone de disco", categoria: "Telefonia", preco: null, resumo: "Exemplo de produto.", cor: "#F5C4B3" },
  { slug: "fliperama-de-mesa", nome: "Fliperama de mesa", categoria: "Games", preco: null, resumo: "Exemplo de produto.", cor: "#FAC775" },
  { slug: "videogame-portatil", nome: "Videogame portátil", categoria: "Games", preco: null, resumo: "Exemplo de produto.", cor: "#F0997B" },
  {
    slug: "disquetes-porta-copos",
    nome: "Disquetes Porta-Copos",
    categoria: "Games",
    preco: 89.9,
    resumo: "Lembra dos disquetes dos jogos? Eles voltaram, agora segurando o seu copo.",
    cor: "#F5C4B3",
    descricao: [
      "Para alguns, é só um porta-copos. Para quem viveu os anos 90, é a prateleira do quarto, o computador da família e aquela pilha de disquetes que a gente não deixava ninguém encostar.",
      "Cada porta-copos tem o tamanho de um disquete 3,5\" de verdade, com etiqueta para escrever o jogo que marcou a sua infância.",
    ],
    destaques: [
      "Kit com 6 disquetes porta-copos",
      "Tamanho real de disquete 3,5\" (9 x 9,4 cm)",
      "Etiqueta em branco para personalizar",
      "Disquetes coloridos",
    ],
    // Modelo de NOT a lizard (domínio público), ajustado para 90 x 94 x 3,2 mm.
    // A caixa do One Maker Show é só vitrine do ateliê: NÃO entra no kit nem nas fotos de venda.
    creditos: [
      { autor: "NOT a lizard", url: "https://makerworld.com/pt/models/726284-floppy-disk-coaster-no-ams", licenca: "domínio público" },
    ],
    podeVender: true,
  },
  { slug: "radio-relogio", nome: "Rádio-relógio", categoria: "Áudio", preco: null, resumo: "Exemplo de produto.", cor: "#FAC775" },
];

export function buscarProduto(slug: string) {
  return produtos.find((p) => p.slug === slug);
}

export function formatarPreco(preco: number | null) {
  if (preco === null) return "Preço em breve";
  return preco.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}
