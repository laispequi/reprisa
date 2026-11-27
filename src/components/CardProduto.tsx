import Link from "next/link";
import { formatarPreco, type Produto } from "@/lib/produtos";

export function CardProduto({ produto }: { produto: Produto }) {
  return (
    <Link href={`/produto/${produto.slug}`} className="group block">
      <div
        className="arco h-52 flex items-end justify-center pb-6 transition-transform group-hover:-translate-y-1"
        style={{ background: produto.cor }}
      >
        <span className="text-ferrugem text-sm">foto em breve</span>
      </div>
      <h3 className="mt-3 text-lg">{produto.nome}</h3>
      <p className="text-coral text-sm font-sans">{formatarPreco(produto.preco)}</p>
    </Link>
  );
}
