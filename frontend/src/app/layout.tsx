import "./globals.css";
import { AppLayout } from "@/components/layout";
import { Inter } from "next/font/google";

const inter = Inter({ subsets: ["latin"], display: "swap" });

export const metadata = {
  title: "AI Runtime Monitor",
  description: "LLM Event Collector — Dashboard analytics",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="fr" className={inter.className}>
      <body>
        <AppLayout>{children}</AppLayout>
      </body>
    </html>
  );
}
