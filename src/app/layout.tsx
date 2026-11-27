import type { Metadata } from "next";
import Link from "next/link";
import { Monoton, Righteous } from "next/font/google";
import { site } from "@/lib/site";
import "./globals.css";

const monoton = Monoton({ variable: "--font-monoton", weight: "400", subsets: ["latin"] });
const righteous = Righteous({ variable: "--font-righteous", weight: "400", subsets: ["latin"] });

export const metadata: Metadata = {
  title: { default: site.nome, template: `%s · ${site.nome}` },
  description: site.descricao,
};

const menu = [
  { href: "/loja", label: "Loja" },
  { href: "/encomendas", label: "Encomendas" },
  { href: "/sobre", label: "Sobre" },
];

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="pt-BR" className={`${monoton.variable} ${righteous.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col font-titulo">
        <header className="mx-auto w-full max-w-6xl px-4 py-5 flex flex-wrap items-center justify-between gap-3">
          <Link href="/" className="text-2xl">{site.nome}</Link>
          <nav className="flex flex-wrap gap-5 text-[15px]">
            {menu.map((m) => (
              <Link key={m.href} href={m.href} className="hover:text-coral">{m.label}</Link>
            ))}
            <span aria-label="Carrinho">Carrinho (0)</span>
          </nav>
        </header>
        <main className="mx-auto w-full max-w-6xl px-4 flex-1">{children}</main>
        <footer className="mt-16 bg-marrom text-creme">
          <div className="mx-auto max-w-6xl px-4 py-8 flex flex-wrap justify-between gap-4 text-sm">
            <span className="font-letreiro text-2xl text-ambar">{site.nome}</span>
            <span className="self-center">{site.descricao}</span>
          </div>
        </footer>
      </body>
    </html>
  );
}
