import type { Metadata } from "next";
import { Catalogo } from "@/components/Catalogo";

export const metadata: Metadata = { title: "Loja" };

export default function LojaPage() {
  return (
    <section className="py-6">
      <h1 className="text-4xl mb-6">Loja</h1>
      <Catalogo />
    </section>
  );
}
