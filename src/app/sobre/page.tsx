import type { Metadata } from "next";

export const metadata: Metadata = { title: "Sobre" };

export default function SobrePage() {
  return (
    <section className="py-6 max-w-2xl">
      <h1 className="text-4xl mb-4">Sobre</h1>
      <p className="font-sans">Página em construção. Aqui vai a história do ateliê.</p>
    </section>
  );
}
