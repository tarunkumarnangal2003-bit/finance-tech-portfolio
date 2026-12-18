import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import SiteHeader from "@/components/SiteHeader";
import { site } from "@/site.config";

export const metadata: Metadata = {
  title: { default: `${site.name} — Capital markets operations & financial technology`, template: `%s · ${site.name}` },
  description:
    "Portfolio of tested capital-markets operations and financial-technology projects: trade reconciliation, settlement, data quality and financial analysis.",
};

// Applies the saved theme before first paint so the page never flashes the wrong colours.
const themeScript = `try{if(localStorage.getItem("theme")==="light")document.documentElement.dataset.theme="light"}catch(e){}`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en-CA" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body>
        <a href="#main" className="skip-link">Skip to content</a>
        <SiteHeader />
        <main id="main">{children}</main>
        <footer className="site-footer">
          <div className="container">
            <span>© {new Date().getFullYear()} {site.name} · {site.location}</span>
            <span>
              Projects use simulated or public data and are labelled accordingly. Nothing here is investment advice.
            </span>
          </div>
        </footer>
      </body>
    </html>
  );
}
