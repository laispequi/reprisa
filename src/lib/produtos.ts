// Catálogo da loja. Será migrado para o painel / Supabase nas próximas fases.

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

export const categorias = ["Áudio", "TV e vídeo", "Games", "Telefonia", "Escritório", "Decoração"] as const;
export type Categoria = (typeof categorias)[number];

export const produtos: Produto[] = [
  {
    slug: "disquetes-porta-copos",
    nome: "Disquetes Porta-Copos",
    categoria: "Games",
    preco: 89.9,
    resumo: "Lembra dos disquetes dos jogos? Eles voltaram, agora segurando o seu copo.",
    cor: "#F5C4B3",
    fotos: ["/produtos/real-disquetes.webp", "/produtos/disquetes-1.webp", "/produtos/disquetes-2.webp"],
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
    fotos: ["/produtos/real-vitrola.webp", "/produtos/vitrola-1.webp", "/produtos/vitrola-2.webp", "/produtos/discos.webp"],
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
    fotos: ["/produtos/real-jukebox.webp", "/produtos/jukebox-1.webp", "/produtos/jukebox-2.webp", "/produtos/discos.webp"],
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
    fotos: ["/produtos/real-basquete.webp", "/produtos/basquete-1.webp", "/produtos/basquete-2.webp"],
    destaques: [
      "Lançador de lâmina: aperte o botão e solte",
      "A bola volta sozinha para o lançador",
      "Tabela com aro, rede e laterais em grade",
      "13 x 24 x 27 cm",
    ],
    podeVender: true,
  },
  {
    slug: "cinzeiro-vinil",
    nome: "Cinzeiro Vinil",
    categoria: "Decoração",
    preco: null,
    resumo: "Um disco de vinil que virou cinzeiro de enfeite, com rótulo de paródia.",
    cor: "#FAC775",
    fotos: ["/produtos/real-cinzeiro-vinil.webp", "/produtos/cinzeiro-vinil-1.webp"],
    destaques: [
      "Disco preto com sulcos brancos e 3 apoios na borda",
      "Rótulo de paródia: Último Trago, de Bituca & Os Isqueiros",
      "Peça decorativa: não use com cigarro aceso",
      "12 cm de diâmetro",
    ],
    podeVender: true,
  },
  {
    slug: "cinzeiro-boteco",
    nome: "Cinzeiro de Boteco",
    categoria: "Decoração",
    preco: null,
    resumo: "O cinzeiro redondo da mesa de bar, com o medalhão da Cerveja Reprisa Pilsen.",
    cor: "#F5C4B3",
    fotos: ["/produtos/real-cinzeiro-boteco.webp", "/produtos/cinzeiro-boteco-1.webp"],
    destaques: [
      "3 apoios na borda, como o de boteco",
      "Medalhão Cerveja Reprisa Pilsen no fundo",
      "Peça decorativa: não use com cigarro aceso",
      "12 x 2,6 cm",
    ],
    podeVender: true,
  },
];

export function buscarProduto(slug: string) {
  return produtos.find((p) => p.slug === slug);
}

export function formatarPreco(preco: number | null) {
  if (preco === null) return "Preço em breve";
  return preco.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}
