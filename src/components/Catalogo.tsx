"use client";

import { useState } from "react";
import { CardProduto } from "@/components/CardProduto";
import { categorias, produtos, type Categoria } from "@/lib/produtos";

export function Catalogo() {
  const [filtro, setFiltro] = useState<Categoria | null>(null);
  const lista = filtro ? produtos.filter((p) => p.categoria === filtro) : produtos;

  const botao = (ativo: boolean) =>
    `px-4 py-1.5 rounded-full border border-marrom text-sm ${ativo ? "bg-marrom text-creme" : "hover:bg-creme-2"}`;

  return (
    <>
      <div className="flex flex-wrap gap-2 mb-8">
        <button className={botao(filtro === null)} onClick={() => setFiltro(null)}>Todos</button>
        {categorias.filter((c) => produtos.some((p) => p.categoria === c)).map((c) => (
          <button key={c} className={botao(filtro === c)} onClick={() => setFiltro(c)}>{c}</button>
        ))}
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-5">
        {lista.map((p) => (
          <CardProduto key={p.slug} produto={p} />
        ))}
      </div>
    </>
  );
}
