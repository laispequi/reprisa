// Catálogo de EXEMPLO para montar o layout. Será substituído pelos produtos
// reais (cadastrados no painel / Supabase) nas próximas fases.

export type Produto = {
  slug: string;
  nome: string;
  categoria: Categoria;
  preco: number | null; // null = preço ainda não definido
  resumo: string;
  cor: string; // cor de fundo do arco (atrás da foto ou no lugar dela)
  fotos?: string[]; // imagens em /public/produtos (a primeira é a capa)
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
    fotos: ["/produtos/disquetes-1.webp", "/produtos/disquetes-2.webp"],
    descricao: [
      "Para alguns, é só um porta-copos. Para quem viveu os anos 90, é a prateleira do quarto, o computador da família e aquela pilha de disquetes que a gente não deixava ninguém encostar.",
      "Cada porta-copos tem o tamanho de um disquete 3,5\" de verdade, com etiqueta de paródia de um jogo clássico. Eles vêm guardados numa caixa com o sol listrado e o logo Reprisa.",
    ],
    destaques: [
      "Kit com 12 disquetes porta-copos e caixa",
      "Tamanho real de disquete 3,5\" (9 x 9,4 cm)",
      "Etiquetas com paródias de jogos clássicos",
      "Caixa com o sol listrado e o logo Reprisa",
      "Disquetes coloridos",
    ],
    // Modelo de NOT a lizard (domínio público), ajustado para 90 x 94 x 3,2 mm.
    // A caixa do One Maker Show é só vitrine do ateliê: NÃO entra no kit nem nas fotos de venda.
    creditos: [
      { autor: "NOT a lizard", url: "https://makerworld.com/pt/models/726284-floppy-disk-coaster-no-ams", licenca: "domínio público" },
    ],
    podeVender: true,
  },
  {
    slug: "vitrola-reprisa",
    nome: "Vitrola Reprisa",
    categoria: "Áudio",
    preco: null,
    resumo: "Uma vitrola de maleta que guarda 6 discos porta-copos.",
    cor: "#FAC775",
    fotos: ["/produtos/vitrola-1.webp", "/produtos/vitrola-2.webp", "/produtos/discos.webp"],
    destaques: [
      "6 discos porta-copos (9,2 cm) com sulcos brancos",
      "Rótulos com paródias de álbuns de verdade",
      "Vitrola de 15 x 11,5 x 4,6 cm",
      "Os mesmos discos servem na Jukebox Reprisa",
    ],
    podeVender: true,
  },
  {
    slug: "jukebox-reprisa",
    nome: "Jukebox Reprisa",
    categoria: "Áudio",
    preco: null,
    resumo: "Uma jukebox de verdade em miniatura, com 6 discos porta-copos guardados dentro.",
    cor: "#F0997B",
    fotos: ["/produtos/jukebox-1.webp", "/produtos/jukebox-2.webp", "/produtos/discos.webp"],
    destaques: [
      "6 discos porta-copos (9,2 cm) com sulcos brancos",
      "Rótulos com paródias de álbuns de verdade",
      "Jukebox de 13,2 x 17,2 x 5,2 cm",
      "Os mesmos discos servem na Vitrola Reprisa",
    ],
    podeVender: true,
  },
  {
    slug: "basquete-reprisa",
    nome: "Basquete Reprisa",
    categoria: "Games",
    preco: null,
    resumo: "O basquete de fliperama em versão de mesa: aperta, solta e cesta!",
    cor: "#F5C4B3",
    fotos: ["/produtos/basquete-1.webp", "/produtos/basquete-2.webp"],
    destaques: [
      "Lançador de lâmina: aperte o botão e solte",
      "A bola volta sozinha para o lançador",
      "Tabela com aro, rede e laterais em grade",
      "13 x 24 x 27 cm",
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
