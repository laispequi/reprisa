import Link from "next/link";
import { CardProduto } from "@/components/CardProduto";
import { produtos } from "@/lib/produtos";
import { site } from "@/lib/site";

export default function Home() {
  return (
    <>
      <section className="grid md:grid-cols-[1.1fr_1fr] gap-8 items-center py-6 md:py-12">
        <div>
          <h1 className="font-letreiro text-coral text-[clamp(44px,9vw,92px)] leading-none">
            {site.nome.toUpperCase()}
          </h1>
          <p className="text-[clamp(20px,3vw,30px)] mt-3 mb-6">{site.chamada}</p>
          <Link href="/loja" className="inline-block bg-marrom text-creme px-7 py-3 rounded-full hover:bg-ferrugem">
            Ver a coleção
          </Link>
        </div>
        <div className="sol h-56 md:h-80" aria-hidden="true">
          <span className="bg-ambar" />
          <span className="bg-coral" />
          <span className="bg-ferrugem" />
          <span className="bg-marrom" />
        </div>
      </section>

      <section className="py-8">
        <div className="flex items-baseline justify-between mb-6">
          <h2 className="text-3xl">Destaques</h2>
          <Link href="/loja" className="text-coral hover:underline">Ver tudo</Link>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-5">
          {produtos.slice(0, 4).map((p) => (
            <CardProduto key={p.slug} produto={p} />
          ))}
        </div>
      </section>
    </>
  );
}
