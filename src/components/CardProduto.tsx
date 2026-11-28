import Image from "next/image";
import Link from "next/link";
import { formatarPreco, type Produto } from "@/lib/produtos";

export function CardProduto({ produto }: { produto: Produto }) {
  const capa = produto.fotos?.[0];
  return (
    <Link href={`/produto/${produto.slug}`} className="group block">
      <div
        className="arco relative h-52 flex items-end justify-center pb-6 overflow-hidden transition-transform group-hover:-translate-y-1"
        style={{ background: produto.cor }}
      >
        {capa ? (
          <Image src={capa} alt={produto.nome} fill sizes="(min-width: 768px) 25vw, 50vw" className={capa.includes("/real-") ? "object-cover" : "object-contain p-3"} />
        ) : (
          <span className="text-ferrugem text-sm">foto em breve</span>
        )}
      </div>
      <h3 className="mt-3 text-lg">{produto.nome}</h3>
      <p className="text-coral text-sm font-sans">{formatarPreco(produto.preco)}</p>
    </Link>
  );
}
