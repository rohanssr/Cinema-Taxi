import "@/styles/globals.css";
import { ThemeProvider } from "@/components/ThemeProvider";
import { ToastProvider } from "@/components/ToastProvider";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { AuthModal } from "@/components/AuthModal";
import { Suspense } from "react";
import { Plus_Jakarta_Sans, Instrument_Serif } from "next/font/google";

const plusJakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700", "800"],
  variable: "--font-sans",
  display: "swap",
});

const instrumentSerif = Instrument_Serif({
  subsets: ["latin"],
  weight: "400",
  style: ["normal", "italic"],
  variable: "--font-serif",
  display: "swap",
});

export const metadata = {
  title: "Cinema Taxi — Hail Your Next Watch",
  description: "AI-native media discovery, semantic mood search, and episode discussions across Movies, TV Series, and Anime.",
  icons: {
    icon: "/icon.svg",
    shortcut: "/icon.svg",
    apple: "/icon.svg",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${plusJakarta.variable} ${instrumentSerif.variable}`} suppressHydrationWarning>
      <body className="font-sans min-h-screen flex flex-col bg-matinee dark:bg-midnight text-slate-900 dark:text-slate-100 transition-colors antialiased selection:bg-taxi selection:text-slate-950">
        <ThemeProvider attribute="class" defaultTheme="dark" enableSystem={false}>
          <ToastProvider>
            <Suspense fallback={<div className="h-14" />}>
              <Navbar />
            </Suspense>
            <main className="flex-1">{children}</main>
            <Footer />
            <AuthModal />
          </ToastProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
