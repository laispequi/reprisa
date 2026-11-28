import { Suspense } from "react";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { buscarProduto, formatarPreco, produtos } from "@/lib/produtos";

export function generateStaticParams() {
  return produtos.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata(props: PageProps<"/produto/[slug]">) {
  const { slug } = await props.params;
  return { title: buscarProduto(slug)?.nome ?? "Produto" };
}

export default function ProdutoPage(props: PageProps<"/produto/[slug]">) {
  return (
    <Suspense fallback={<div className="py-6 h-[500px]" />}>
      <ProdutoConteudo params={props.params} />
    </Suspense>
  );
}

async function ProdutoConteudo({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const produto = buscarProduto(slug);
  if (!produto) notFound();

  return (
    <section className="py-6">
      <Link href="/loja" className="text-coral hover:underline text-sm">← Voltar para a loja</Link>
      <div className="grid md:grid-cols-2 gap-10 mt-6">
        <div>
          <div className="arco relative h-80 md:h-[460px] flex items-end justify-center pb-8 overflow-hidden" style={{ background: produto.cor }}>
            {produto.fotos?.length ? (
              <Image src={produto.fotos[0]} alt={produto.nome} fill priority sizes="(min-width: 768px) 50vw, 100vw" className={produto.fotos[0].includes("/real-") ? "object-cover" : "object-contain p-6"} />
            ) : (
              <span className="text-ferrugem">foto em breve</span>
            )}
          </div>
          {produto.fotos && produto.fotos.length > 1 && (
            <div className="grid grid-cols-3 gap-3 mt-3">
              {produto.fotos.slice(1).map((f) => (
                <div key={f} className="relative h-36 rounded-2xl overflow-hidden" style={{ background: produto.cor }}>
                  <Image src={f} alt={produto.nome} fill sizes="(min-width: 768px) 16vw, 33vw" className={f.includes("/real-") ? "object-cover" : "object-contain p-2"} />
                </div>
              ))}
            </div>
          )}
        </div>
        <div>
          <p className="text-ferrugem text-sm">{produto.categoria}</p>
          <h1 className="text-4xl mt-1">{produto.nome}</h1>
          <p className="text-coral text-2xl mt-3 font-sans">{formatarPreco(produto.preco)}</p>
          <p className="mt-6 font-sans leading-relaxed text-lg">{produto.resumo}</p>
          {produto.descricao?.map((par, i) => (
            <p key={i} className="mt-4 font-sans leading-relaxed">{par}</p>
          ))}
          {produto.destaques && (
            <ul className="mt-6 space-y-2 font-sans">
              {produto.destaques.map((d) => (
                <li key={d} className="flex gap-2"><span className="text-coral">●</span>{d}</li>
              ))}
            </ul>
          )}
          <button
            disabled
            title="O carrinho entra na fase de compra"
            className="mt-8 bg-marrom text-creme px-8 py-3 rounded-full opacity-60 cursor-not-allowed"
          >
            Adicionar ao carrinho
          </button>
          <p className="mt-3 text-sm font-sans">
            Quer em outra cor ou tamanho? <Link href="/encomendas" className="text-coral underline">Faça uma encomenda</Link>.
          </p>
          {produto.creditos && (
            <p className="mt-8 text-xs font-sans text-ferrugem">
              {produto.creditos.length > 1 ? "Modelos 3D originais de" : "Modelo 3D original de"}{" "}
              {produto.creditos.map((c, i) => (
                <span key={c.url}>
                  {i > 0 && " e "}
                  <a href={c.url} target="_blank" rel="noopener noreferrer" className="underline">{c.autor}</a>
                  {` (${c.licenca})`}
                </span>
              ))}
              {produto.creditos.length > 1 ? ", impressos e finalizados" : ", impresso e finalizado"} no ateliê Reprisa.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
